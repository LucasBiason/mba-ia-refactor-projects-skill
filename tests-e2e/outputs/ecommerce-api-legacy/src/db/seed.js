const bcrypt = require("bcryptjs");
const { config } = require("../config");

/**
 * Popula o banco com dados iniciais de forma idempotente.
 * A senha do usuário seed é gerada com bcrypt (nunca em texto puro).
 */
async function seedDatabase(database) {
  const seedPassword = await bcrypt.hash("123", config.bcryptSaltRounds);

  await database.run("INSERT INTO users (name, email, pass) VALUES (?, ?, ?)", [
    "Leonan",
    "leonan@fullcycle.com.br",
    seedPassword,
  ]);

  await database.run(
    "INSERT INTO courses (title, price, active) VALUES (?, ?, ?), (?, ?, ?)",
    ["Clean Architecture", 997.0, 1, "Docker", 497.0, 1],
  );

  await database.run(
    "INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)",
    [1, 1],
  );

  await database.run(
    "INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)",
    [1, 997.0, "PAID"],
  );
}

module.exports = { seedDatabase };
