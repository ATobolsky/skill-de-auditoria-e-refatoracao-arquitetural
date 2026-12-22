function errorHandler(err, req, res, next) {
  console.error(err);
  if (res.headersSent) {
    return next(err);
  }
  return res.status(err.status || 500).json({ error: "Erro interno" });
}

module.exports = { errorHandler };
