class CheckoutController {
  constructor({ checkoutService }) {
    this.checkoutService = checkoutService;
    this.handle = this.handle.bind(this);
  }

  async handle(req, res, next) {
    try {
      const result = await this.checkoutService.checkout({
        name: req.body.usr,
        email: req.body.eml,
        password: req.body.pwd,
        courseId: req.body.c_id,
        cardNumber: req.body.card,
      });
      res.status(200).json(result);
    } catch (error) {
      next(error);
    }
  }
}

module.exports = { CheckoutController };
