const courseModel = require("../models/courseModel");
const userModel = require("../models/userModel");
const enrollmentModel = require("../models/enrollmentModel");
const paymentModel = require("../models/paymentModel");
const auditModel = require("../models/auditModel");
const { processPayment } = require("../services/paymentService");
const { logAndCache } = require("../services/cacheService");

async function checkout(req, res, next) {
  try {
    const name = req.body.usr;
    const email = req.body.eml;
    const password = req.body.pwd;
    const courseId = req.body.c_id;
    const cardNumber = req.body.card;

    if (!name || !email || !courseId || !cardNumber) {
      return res.status(400).send("Bad Request");
    }

    const existing = await userModel.findByEmail(email);
    if (!existing && !password) {
      return res.status(400).send("Bad Request");
    }

    const course = await courseModel.findActiveById(courseId);
    if (!course) {
      return res.status(404).send("Curso não encontrado");
    }

    let userId;
    if (!existing) {
      userId = await userModel.create(name, email, password);
    } else {
      userId = existing.id;
    }

    const status = processPayment(cardNumber);
    if (status === "DENIED") {
      return res.status(400).send("Pagamento recusado");
    }

    const enrollmentId = await enrollmentModel.create(userId, courseId);
    await paymentModel.create(enrollmentId, course.price, status);
    await auditModel.log(`Checkout curso ${courseId} por ${userId}`);
    logAndCache(`last_checkout_${userId}`, course.title);

    return res.status(200).json({ msg: "Sucesso", enrollment_id: enrollmentId });
  } catch (err) {
    return next(err);
  }
}

module.exports = { checkout };
