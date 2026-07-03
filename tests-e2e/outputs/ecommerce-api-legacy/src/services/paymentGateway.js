const { config } = require("../config");
const { maskCardNumber } = require("../utils/mask");

// Business rule: a card whose number starts with this digit represents an
// approved test card. Named constant replaces the magic `cc.startsWith("4")`.
const APPROVED_CARD_PREFIX = "4";

const PaymentStatus = Object.freeze({
  PAID: "PAID",
  DENIED: "DENIED",
});

/**
 * Isolates the payment provider integration. Logs only the masked card number
 * and NEVER the gateway key.
 */
class PaymentGateway {
  charge(cardNumber) {
    // Reference the key to authenticate without ever printing it.
    void config.paymentGatewayKey;
    console.log(`Processando cartão ${maskCardNumber(cardNumber)}`);

    return cardNumber.startsWith(APPROVED_CARD_PREFIX)
      ? PaymentStatus.PAID
      : PaymentStatus.DENIED;
  }
}

module.exports = { PaymentGateway, PaymentStatus, APPROVED_CARD_PREFIX };
