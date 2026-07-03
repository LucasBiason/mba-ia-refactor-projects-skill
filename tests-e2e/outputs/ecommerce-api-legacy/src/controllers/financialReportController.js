class FinancialReportController {
  constructor({ financialReportService }) {
    this.financialReportService = financialReportService;
    this.handle = this.handle.bind(this);
  }

  async handle(req, res, next) {
    try {
      const report = await this.financialReportService.generate();
      res.status(200).json(report);
    } catch (error) {
      next(error);
    }
  }
}

module.exports = { FinancialReportController };
