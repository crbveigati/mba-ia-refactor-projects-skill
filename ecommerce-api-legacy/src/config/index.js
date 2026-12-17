// Configuração lida do ambiente. Nenhum segredo é versionado (ver .env.example).
const config = Object.freeze({
    port: Number(process.env.PORT || 3000),
    databaseFile: process.env.DATABASE_FILE || ':memory:',
    // Sem ADMIN_TOKEN, as rotas administrativas respondem 403.
    adminToken: process.env.ADMIN_TOKEN || '',
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
});

module.exports = config;
