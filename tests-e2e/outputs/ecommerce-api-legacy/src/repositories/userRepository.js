class UserRepository {
  constructor(database) {
    this.database = database;
  }

  findByEmail(email) {
    return this.database.get("SELECT * FROM users WHERE email = ?", [email]);
  }

  findById(id) {
    return this.database.get("SELECT * FROM users WHERE id = ?", [id]);
  }

  async create({ name, email, passwordHash }) {
    const result = await this.database.run(
      "INSERT INTO users (name, email, pass) VALUES (?, ?, ?)",
      [name, email, passwordHash],
    );
    return result.lastID;
  }

  async deleteById(id) {
    const result = await this.database.run("DELETE FROM users WHERE id = ?", [
      id,
    ]);
    return result.changes;
  }
}

module.exports = { UserRepository };
