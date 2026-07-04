const { HttpError } = require("../utils/httpError");

/**
 * Central error handler. Known HttpError -> its status/message. Anything else
 * -> 500 without leaking internals to the client.
 */
// eslint-disable-next-line no-unused-vars
function errorHandler(err, req, res, next) {
  if (err instanceof HttpError) {
    return res.status(err.statusCode).json({ error: err.message });
  }

  console.error("[ERROR]", err.message);
  res.status(500).json({ error: "Erro interno do servidor" });
}

module.exports = { errorHandler };
