const { config } = require("../config");
const { HttpError } = require("../utils/httpError");

/**
 * Guards administrative routes (e.g. /api/admin/*). Requires an
 * `x-admin-api-key` header matching the configured ADMIN_API_KEY. Previously
 * the financial report was fully public.
 */
function adminAuth(req, res, next) {
  const providedKey = req.get("x-admin-api-key");

  if (!providedKey || providedKey !== config.adminApiKey) {
    return next(new HttpError(401, "Não autorizado"));
  }

  next();
}

module.exports = { adminAuth };
