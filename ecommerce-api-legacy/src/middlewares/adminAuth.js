const crypto = require('node:crypto');
const { AppError } = require('./errorHandler');

function requireAdmin(adminToken) {
    return (req, res, next) => {
        const received = Buffer.from(String(req.get('X-Admin-Token') || ''));
        const expected = Buffer.from(adminToken);
        const ok = adminToken && received.length === expected.length && crypto.timingSafeEqual(received, expected);
        if (!ok) return next(new AppError(403, 'Acesso negado'));
        return next();
    };
}

module.exports = { requireAdmin };
