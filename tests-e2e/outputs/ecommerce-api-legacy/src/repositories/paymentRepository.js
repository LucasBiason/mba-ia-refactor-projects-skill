class PaymentRepository {
  constructor(database) {
    this.database = database;
  }

  async create({ enrollmentId, amount, status }) {
    const result = await this.database.run(
      "INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)",
      [enrollmentId, amount, status],
    );
    return result.lastID;
  }

  /**
   * Single-query financial report. Replaces the previous per-course +
   * per-enrollment + per-user + per-payment N+1 fan-out with one JOIN.
   * A LEFT JOIN keeps courses/enrollments that have no payment yet.
   */
  getReportRows() {
    return this.database.all(
      `SELECT
                c.id           AS course_id,
                c.title        AS course_title,
                u.name         AS student_name,
                p.amount       AS payment_amount,
                p.status       AS payment_status
             FROM courses c
             LEFT JOIN enrollments e ON e.course_id = c.id
             LEFT JOIN users u       ON u.id = e.user_id
             LEFT JOIN payments p    ON p.enrollment_id = e.id
             ORDER BY c.id`,
      [],
    );
  }
}

module.exports = { PaymentRepository };
