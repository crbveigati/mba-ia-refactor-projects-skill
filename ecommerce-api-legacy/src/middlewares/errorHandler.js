class AppError extends Error {
    constructor(status, message) {
        super(message);
        this.status = status;
    }
}

// Mantém o formato original da API: mensagens de erro em texto puro.
function errorHandler(err, req, res, next) {
    if (err instanceof AppError) return res.status(err.status).send(err.message);
    if (err.type === 'entity.parse.failed') return res.status(400).send('Bad Request');
    console.error('[error]', err);
    return res.status(500).send('Erro interno');
}

const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);

module.exports = { AppError, errorHandler, asyncHandler };
