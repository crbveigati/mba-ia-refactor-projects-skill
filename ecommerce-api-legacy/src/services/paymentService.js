const { PAYMENT_STATUS } = require('../models/paymentModel');

// Gateway simulado: cartões iniciados em "4" são aprovados (regra do projeto original).
const APPROVED_CARD_PREFIX = '4';

function createPaymentService({ gatewayKey, logger = console }) {
    return {
        charge(cardNumber, amount) {
            const status = cardNumber.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
            // Nunca logar número do cartão nem a chave do gateway.
            logger.info(`[payment] cartão final ${cardNumber.slice(-4)} valor ${amount} -> ${status}${gatewayKey ? '' : ' (gateway simulado)'}`);
            return status;
        },
    };
}

module.exports = { createPaymentService };
