const reportModel = require("../models/reportModel");

async function financialReport(req, res, next) {
  try {
    const report = await reportModel.financialReport();
    return res.json(report);
  } catch (err) {
    return next(err);
  }
}

module.exports = { financialReport };
