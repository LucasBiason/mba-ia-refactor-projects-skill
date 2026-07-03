/**
 * Masks a card number keeping only the last 4 digits, so full PANs never reach
 * logs or responses. Example: "4111222233334444" -> "************4444".
 */
function maskCardNumber(cardNumber) {
  if (!cardNumber || cardNumber.length < 4) return "****";
  const lastFour = cardNumber.slice(-4);
  return "*".repeat(cardNumber.length - 4) + lastFour;
}

module.exports = { maskCardNumber };
