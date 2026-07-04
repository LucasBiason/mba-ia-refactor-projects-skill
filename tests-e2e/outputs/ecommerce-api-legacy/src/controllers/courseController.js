class CourseController {
  constructor({ courseService }) {
    this.courseService = courseService;
    this.list = this.list.bind(this);
  }

  async list(req, res, next) {
    try {
      const courses = await this.courseService.listCourses();
      res.status(200).json(courses);
    } catch (error) {
      next(error);
    }
  }
}

module.exports = { CourseController };
