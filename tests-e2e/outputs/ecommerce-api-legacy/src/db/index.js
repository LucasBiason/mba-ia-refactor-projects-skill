const { config } = require("../config");
const { Database } = require("./database");
const { SCHEMA_STATEMENTS } = require("./schema");
const { seedDatabase } = require("./seed");

/**
 * Creates the database connection, applies the schema and loads seed data.
 * Enforces foreign keys so ON DELETE CASCADE actually runs (SQLite requires it
 * to be enabled per-connection), keeping enrollments/payments consistent.
 */
async function initDatabase() {
  const database = new Database(config.databaseFile);

  await database.run("PRAGMA foreign_keys = ON");

  for (const statement of SCHEMA_STATEMENTS) {
    await database.run(statement);
  }

  await seedDatabase(database);

  return database;
}

module.exports = { initDatabase };
