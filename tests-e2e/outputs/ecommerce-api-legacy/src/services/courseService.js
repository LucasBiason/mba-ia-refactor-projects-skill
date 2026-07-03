/**
 * Read model for courses. Backs the GET /api/courses listing endpoint
 * (used for healthcheck and catalog browsing).
 */
class CourseService {
  constructor({ courseRepository }) {
    this.courseRepository = courseRepository;
  }

  listCourses() {
    return this.courseRepository.findAll();
  }
}

module.exports = { CourseService };
