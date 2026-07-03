/**
 * Domain/HTTP error carrying an explicit status code so controllers stay thin
 * and the central error handler can translate it into a response.
 */
class HttpError extends Error {
  constructor(statusCode, message) {
    super(message);
    this.name = "HttpError";
    this.statusCode = statusCode;
  }
}

module.exports = { HttpError };
