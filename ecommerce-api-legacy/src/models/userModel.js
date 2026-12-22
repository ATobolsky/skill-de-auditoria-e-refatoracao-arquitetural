const { get, run, all } = require("./database");
const { hashPassword } = require("../services/cryptoService");

async function findByEmail(email) {
  return get("SELECT id, name, email, pass FROM users WHERE email = ?", [email]);
}

async function findById(id) {
  return get("SELECT id, name, email FROM users WHERE id = ?", [id]);
}

async function create(name, email, password) {
  const result = await run(
    "INSERT INTO users (name, email, pass) VALUES (?, ?, ?)",
    [name, email, hashPassword(password)]
  );
  return result.lastID;
}

async function deleteWithRelations(userId) {
  await run("BEGIN");
  try {
    await run(
      "DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)",
      [userId]
    );
    await run("DELETE FROM enrollments WHERE user_id = ?", [userId]);
    const result = await run("DELETE FROM users WHERE id = ?", [userId]);
    await run("COMMIT");
    return result.changes;
  } catch (err) {
    await run("ROLLBACK");
    throw err;
  }
}

async function listAll() {
  return all("SELECT id, name, email FROM users");
}

module.exports = { findByEmail, findById, create, deleteWithRelations, listAll };
