const config = {
  dbUser: process.env.DB_USER || "",
  dbPass: process.env.DB_PASS || "",
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || "",
  smtpUser: process.env.SMTP_USER || "",
  port: Number(process.env.PORT) || 3000,
  databaseFile: process.env.DATABASE_FILE || ":memory:",
  approvedCardPrefix: "4",
};

module.exports = { config };
