const express = require('express');
const { asyncHandler } = require('../middlewares/errorHandler');
const { requireAdmin } = require('../middlewares/adminAuth');

function createRoutes({ controllers, adminToken }) {
    const router = express.Router();
    const admin = requireAdmin(adminToken);

    router.post('/checkout', asyncHandler(controllers.checkout.checkout));
    router.get('/admin/financial-report', admin, asyncHandler(controllers.report.financialReport));
    router.delete('/users/:id', admin, asyncHandler(controllers.user.deleteUser));

    return router;
}

module.exports = { createRoutes };
