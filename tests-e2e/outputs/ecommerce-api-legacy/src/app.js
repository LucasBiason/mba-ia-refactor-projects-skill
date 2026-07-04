require("dotenv").config();

const express = require("express");
const { config } = require("./config");
const { initDatabase } = require("./db");
const { buildContainer } = require("./container");
const { buildRouter } = require("./routes");
const { errorHandler } = require("./middlewares/errorHandler");

/**
 * Composition root: builds the Express app from a database connection.
 * Exported so it can be reused (e.g. tests) without listening on a port.
 */
function createApp(database) {
  const app = express();
  app.use(express.json());

  const controllers = buildContainer(database);
  app.use(buildRouter(controllers));

  app.use(errorHandler);

  return app;
}

async function start() {
  const database = await initDatabase();
  const app = createApp(database);

  app.listen(config.port, () => {
    console.log(`Frankenstein LMS rodando na porta ${config.port}...`);
  });
}

// Executable entry point: `node src/app.js`.
if (require.main === module) {
  start().catch((error) => {
    console.error("Falha ao iniciar a aplicação:", error.message);
    process.exit(1);
  });
}

module.exports = { createApp, start };
