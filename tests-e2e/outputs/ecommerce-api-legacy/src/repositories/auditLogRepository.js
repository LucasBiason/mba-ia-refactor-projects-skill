class AuditLogRepository {
  constructor(database) {
    this.database = database;
  }

  async record(action) {
    await this.database.run(
      "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
      [action],
    );
  }
}

module.exports = { AuditLogRepository };
