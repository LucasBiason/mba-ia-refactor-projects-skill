const bcrypt = require("bcryptjs");
const { config } = require("../config");
const { HttpError } = require("../utils/httpError");

const DEFAULT_PASSWORD = "123456";

class UserService {
  constructor({ userRepository }) {
    this.userRepository = userRepository;
  }

  hashPassword(plainPassword) {
    return bcrypt.hash(
      plainPassword || DEFAULT_PASSWORD,
      config.bcryptSaltRounds,
    );
  }

  /**
   * Returns the id of an existing user (matched by email) or creates a new one
   * with a bcrypt-hashed password.
   */
  async findOrCreate({ name, email, password }) {
    const existing = await this.userRepository.findByEmail(email);
    if (existing) return existing.id;

    const passwordHash = await this.hashPassword(password);
    return this.userRepository.create({ name, email, passwordHash });
  }

  /**
   * Deletes a user. ON DELETE CASCADE (see schema + PRAGMA foreign_keys)
   * removes the dependent enrollments and payments, so no orphan rows remain.
   */
  async deleteUser(userId) {
    const changes = await this.userRepository.deleteById(userId);
    if (changes === 0) {
      throw new HttpError(404, "Usuário não encontrado");
    }
  }
}

module.exports = { UserService };
