const { config } = require("../config");

function processPayment(cardNumber) {
  const last4 = String(cardNumber).slice(-4);
  console.log(`Processando cartão ****${last4}`);
  const approved = String(cardNumber).startsWith(config.approvedCardPrefix);
  return approved ? "PAID" : "DENIED";
}

module.exports = { processPayment };
