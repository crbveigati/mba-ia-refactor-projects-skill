const { AppError } = require('../middlewares/errorHandler');

function createUserController({ db, models }) {
    return {
        async deleteUser(req, res) {
            const id = Number(req.params.id);
            if (!Number.isInteger(id)) throw new AppError(400, 'Bad Request');
            const user = await models.users.findById(id);
            if (!user) throw new AppError(404, 'Usuário não encontrado');
            // Remove usuário, matrículas e pagamentos juntos (antes ficavam órfãos).
            await db.transaction(async () => {
                await models.payments.deleteByUser(id);
                await models.enrollments.deleteByUser(id);
                await models.users.deleteById(id);
            });
            res.send('Usuário deletado, junto com suas matrículas e pagamentos.');
        },
    };
}

module.exports = { createUserController };
