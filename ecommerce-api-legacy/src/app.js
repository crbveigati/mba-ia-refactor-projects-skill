// Composition root: cria dependências, injeta nas camadas e sobe o servidor.
const express = require('express');
const config = require('./config');
const { openDatabase } = require('./database/connection');
const { migrateAndSeed } = require('./database/schema');
const { createUserModel } = require('./models/userModel');
const { createCourseModel } = require('./models/courseModel');
const { createEnrollmentModel } = require('./models/enrollmentModel');
const { createPaymentModel } = require('./models/paymentModel');
const { createAuditLogModel } = require('./models/auditLogModel');
const { createReportModel } = require('./models/reportModel');
const passwordHasher = require('./services/passwordHasher');
const { createPaymentService } = require('./services/paymentService');
const { createCacheService } = require('./services/cacheService');
const { createCheckoutController } = require('./controllers/checkoutController');
const { createReportController } = require('./controllers/reportController');
const { createUserController } = require('./controllers/userController');
const { createRoutes } = require('./routes');
const { errorHandler } = require('./middlewares/errorHandler');

async function createApp(cfg = config) {
    const db = openDatabase(cfg.databaseFile);
    await migrateAndSeed(db);

    const models = {
        users: createUserModel(db),
        courses: createCourseModel(db),
        enrollments: createEnrollmentModel(db),
        payments: createPaymentModel(db),
        auditLogs: createAuditLogModel(db),
        reports: createReportModel(db),
    };
    const deps = {
        db,
        models,
        passwordHasher,
        paymentService: createPaymentService({ gatewayKey: cfg.paymentGatewayKey }),
        cache: createCacheService(),
    };
    const controllers = {
        checkout: createCheckoutController(deps),
        report: createReportController(deps),
        user: createUserController(deps),
    };

    const app = express();
    app.use(express.json());
    app.use('/api', createRoutes({ controllers, adminToken: cfg.adminToken }));
    app.use(errorHandler);
    return { app, db };
}

if (require.main === module) {
    createApp()
        .then(({ app }) => {
            app.listen(config.port, () => console.log(`LMS API rodando na porta ${config.port}...`));
        })
        .catch((err) => {
            console.error('Falha ao iniciar a aplicação', err);
            process.exit(1);
        });
}

module.exports = { createApp };
