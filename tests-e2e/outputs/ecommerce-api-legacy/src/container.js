const { UserRepository } = require("./repositories/userRepository");
const { CourseRepository } = require("./repositories/courseRepository");
const { EnrollmentRepository } = require("./repositories/enrollmentRepository");
const { PaymentRepository } = require("./repositories/paymentRepository");
const { AuditLogRepository } = require("./repositories/auditLogRepository");

const { PaymentGateway } = require("./services/paymentGateway");
const { UserService } = require("./services/userService");
const { CheckoutService } = require("./services/checkoutService");
const { FinancialReportService } = require("./services/financialReportService");
const { CourseService } = require("./services/courseService");

const { CheckoutController } = require("./controllers/checkoutController");
const {
  FinancialReportController,
} = require("./controllers/financialReportController");
const { UserController } = require("./controllers/userController");
const { CourseController } = require("./controllers/courseController");

/**
 * Manual dependency-injection container. Given a live database connection,
 * builds repositories -> services -> controllers and returns the controllers
 * used by the router.
 */
function buildContainer(database) {
  const userRepository = new UserRepository(database);
  const courseRepository = new CourseRepository(database);
  const enrollmentRepository = new EnrollmentRepository(database);
  const paymentRepository = new PaymentRepository(database);
  const auditLogRepository = new AuditLogRepository(database);

  const paymentGateway = new PaymentGateway();
  const userService = new UserService({ userRepository });
  const courseService = new CourseService({ courseRepository });
  const checkoutService = new CheckoutService({
    userService,
    courseRepository,
    enrollmentRepository,
    paymentRepository,
    auditLogRepository,
    paymentGateway,
  });
  const financialReportService = new FinancialReportService({
    paymentRepository,
  });

  return {
    checkoutController: new CheckoutController({ checkoutService }),
    financialReportController: new FinancialReportController({
      financialReportService,
    }),
    userController: new UserController({ userService }),
    courseController: new CourseController({ courseService }),
  };
}

module.exports = { buildContainer };
