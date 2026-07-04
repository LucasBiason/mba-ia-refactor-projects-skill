const sqlite3 = require("sqlite3").verbose();

/**
 * Thin promise-based wrapper around a sqlite3 connection so the rest of the
 * codebase can use async/await instead of nested callbacks (kills callback hell).
 */
class Database {
  constructor(filename) {
    this.connection = new sqlite3.Database(filename);
  }

  run(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.connection.run(sql, params, function (err) {
        if (err) return reject(err);
        // `this` is the sqlite3 statement context (lastID, changes).
        resolve({ lastID: this.lastID, changes: this.changes });
      });
    });
  }

  get(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.connection.get(sql, params, (err, row) => {
        if (err) return reject(err);
        resolve(row);
      });
    });
  }

  all(sql, params = []) {
    return new Promise((resolve, reject) => {
      this.connection.all(sql, params, (err, rows) => {
        if (err) return reject(err);
        resolve(rows);
      });
    });
  }

  close() {
    return new Promise((resolve, reject) => {
      this.connection.close((err) => (err ? reject(err) : resolve()));
    });
  }
}

module.exports = { Database };
