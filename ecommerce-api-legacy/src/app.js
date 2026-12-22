const express = require("express");
const { config } = require("./config");
const { initDb } = require("./models/database");
const { registerRoutes } = require("./views/routes");
const { errorHandler } = require("./middlewares/errorHandler");

async function bootstrap() {
  const app = express();
  app.use(express.json());

  await initDb();
  registerRoutes(app);
  app.use(errorHandler);

  app.listen(config.port, () => {
    console.log(`LMS API rodando na porta ${config.port}...`);
  });

  return app;
}

bootstrap().catch((err) => {
  console.error("Falha ao iniciar a aplicação", err);
  process.exit(1);
});
