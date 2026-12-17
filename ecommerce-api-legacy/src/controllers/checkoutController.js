const crypto = require('node:crypto');
const { AppError } = require('../middlewares/errorHandler');
const { PAYMENT_STATUS } = require('../models/paymentModel');

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function createCheckoutController({ db, models, paymentService, passwordHasher, cache }) {
    function parse(body = {}) {
        const { usr: name, eml: email, pwd: password, c_id: courseId, card } = body;
        if (!name || !email || !courseId || !card) throw new AppError(400, 'Bad Request');
        if (typeof email !== 'string' || !EMAIL_PATTERN.test(email)) throw new AppError(400, 'Bad Request');
        if (typeof card !== 'string' || !/^\d{12,19}$/.test(card)) throw new AppError(400, 'Bad Request');
        if (!Number.isInteger(Number(courseId))) throw new AppError(400, 'Bad Request');
        return { name, email, password, courseId: Number(courseId), card };
    }

    return {
        async checkout(req, res) {
            const input = parse(req.body);
            const course = await models.courses.findActiveById(input.courseId);
            if (!course) throw new AppError(404, 'Curso não encontrado');

            const status = paymentService.charge(input.card, course.price);
            if (status === PAYMENT_STATUS.DENIED) throw new AppError(400, 'Pagamento recusado');

            const { userId, enrollmentId } = await db.transaction(async () => {
                const existing = await models.users.findByEmail(input.email);
                const uid = existing ? existing.id : await models.users.create({
                    name: input.name,
                    email: input.email,
                    // Sem senha informada, gera uma aleatória (antes: "123456" fixo).
                    passwordHash: passwordHasher.hashPassword(input.password || crypto.randomUUID()),
                });
                const eid = await models.enrollments.create(uid, input.courseId);
                await models.payments.create(eid, course.price, status);
                await models.auditLogs.record(`Checkout curso ${input.courseId} por ${uid}`);
                return { userId: uid, enrollmentId: eid };
            });

            cache.set(`last_checkout_${userId}`, course.title);
            res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
        },
    };
}

module.exports = { createCheckoutController };
