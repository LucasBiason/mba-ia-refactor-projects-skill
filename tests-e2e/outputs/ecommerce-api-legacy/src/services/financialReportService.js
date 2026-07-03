const { PaymentStatus } = require("./paymentGateway");

/**
 * Builds the administrative financial report from a single JOIN query
 * (paymentRepository.getReportRows), replacing the former N+1 callback fan-out.
 * Aggregates rows in memory into the same shape the API returned before.
 */
class FinancialReportService {
  constructor({ paymentRepository }) {
    this.paymentRepository = paymentRepository;
  }

  async generate() {
    const rows = await this.paymentRepository.getReportRows();

    const reportByCourse = new Map();

    for (const row of rows) {
      if (!reportByCourse.has(row.course_id)) {
        reportByCourse.set(row.course_id, {
          course: row.course_title,
          revenue: 0,
          students: [],
        });
      }

      // Courses without enrollments still show up (LEFT JOIN => null student).
      if (row.student_name === null && row.payment_amount === null) {
        continue;
      }

      const courseData = reportByCourse.get(row.course_id);

      if (row.payment_status === PaymentStatus.PAID) {
        courseData.revenue += row.payment_amount;
      }

      courseData.students.push({
        student: row.student_name || "Unknown",
        paid: row.payment_amount || 0,
      });
    }

    return Array.from(reportByCourse.values());
  }
}

module.exports = { FinancialReportService };
