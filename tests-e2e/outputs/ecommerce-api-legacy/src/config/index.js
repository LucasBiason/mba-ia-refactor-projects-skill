const config = {
  port: process.env.PORT || 3000,
  databaseFile: process.env.DATABASE_FILE || ":memory:",
  db: {
    user: process.env.DB_USER,
    pass: process.env.DB_PASS,
  },
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY,
  smtpUser: process.env.SMTP_USER,
  adminApiKey: process.env.ADMIN_API_KEY || "change-me-admin-key",
  bcryptSaltRounds: Number(process.env.BCRYPT_SALT_ROUNDS) || 10,
};

module.exports = { config };
