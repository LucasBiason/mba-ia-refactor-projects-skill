class CourseRepository {
  constructor(database) {
    this.database = database;
  }

  findAll() {
    return this.database.all("SELECT * FROM courses", []);
  }

  findActiveById(id) {
    return this.database.get(
      "SELECT * FROM courses WHERE id = ? AND active = 1",
      [id],
    );
  }
}

module.exports = { CourseRepository };
