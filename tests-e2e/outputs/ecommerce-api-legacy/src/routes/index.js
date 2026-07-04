const express = require("express");
const { adminAuth } = require("../middlewares/auth");

/**
 * Wires HTTP routes to controller handlers. Preserves the original paths,
 * methods and port. Admin routes are protected by adminAuth.
 */
function buildRouter({
  checkoutController,
  financialReportController,
  userController,
  courseController,
}) {
  const router = express.Router();

  router.get("/api/courses", courseController.list);
  router.post("/api/checkout", checkoutController.handle);
  router.get(
    "/api/admin/financial-report",
    adminAuth,
    financialReportController.handle,
  );
  router.delete("/api/users/:id", userController.remove);

  return router;
}

module.exports = { buildRouter };
