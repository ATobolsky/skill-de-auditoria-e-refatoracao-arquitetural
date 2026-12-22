const userModel = require("../models/userModel");

async function remove(req, res, next) {
  try {
    await userModel.deleteWithRelations(req.params.id);
    return res.send(
      "Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco."
    );
  } catch (err) {
    return next(err);
  }
}

module.exports = { remove };
