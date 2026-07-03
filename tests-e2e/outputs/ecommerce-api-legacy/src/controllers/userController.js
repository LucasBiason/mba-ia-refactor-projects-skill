class UserController {
  constructor({ userService }) {
    this.userService = userService;
    this.remove = this.remove.bind(this);
  }

  async remove(req, res, next) {
    try {
      await this.userService.deleteUser(req.params.id);
      res.status(200).json({
        msg: "Usuário deletado. Matrículas e pagamentos relacionados também foram removidos.",
      });
    } catch (error) {
      next(error);
    }
  }
}

module.exports = { UserController };
