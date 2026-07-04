const { HttpError } = require("../utils/httpError");
const { PaymentStatus } = require("./paymentGateway");

/**
 * Orchestrates the checkout flow, previously buried in nested callbacks:
 * validate course -> find/create user -> charge card -> enroll -> register
 * payment -> audit. Now linear async/await with explicit error boundaries.
 */
class CheckoutService {
  constructor({
    userService,
    courseRepository,
    enrollmentRepository,
    paymentRepository,
    auditLogRepository,
    paymentGateway,
  }) {
    this.userService = userService;
    this.courseRepository = courseRepository;
    this.enrollmentRepository = enrollmentRepository;
    this.paymentRepository = paymentRepository;
    this.auditLogRepository = auditLogRepository;
    this.paymentGateway = paymentGateway;
  }

  async checkout({ name, email, password, courseId, cardNumber }) {
    if (!name || !email || !courseId || !cardNumber) {
      throw new HttpError(400, "Bad Request");
    }

    const course = await this.courseRepository.findActiveById(courseId);
    if (!course) {
      throw new HttpError(404, "Curso não encontrado");
    }

    const userId = await this.userService.findOrCreate({
      name,
      email,
      password,
    });

    const paymentStatus = this.paymentGateway.charge(cardNumber);
    if (paymentStatus === PaymentStatus.DENIED) {
      throw new HttpError(400, "Pagamento recusado");
    }

    const enrollmentId = await this.enrollmentRepository.create({
      userId,
      courseId,
    });

    await this.paymentRepository.create({
      enrollmentId,
      amount: course.price,
      status: paymentStatus,
    });

    await this.auditLogRepository.record(
      `Checkout curso ${courseId} por ${userId}`,
    );

    return { msg: "Sucesso", enrollment_id: enrollmentId };
  }
}

module.exports = { CheckoutService };
