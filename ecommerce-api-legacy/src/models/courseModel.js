const { get, all } = require("./database");

async function findActiveById(courseId) {
  return get("SELECT * FROM courses WHERE id = ? AND active = 1", [courseId]);
}

async function listAll() {
  return all("SELECT * FROM courses");
}

module.exports = { findActiveById, listAll };
