function createReportController({ models }) {
    return {
        async financialReport(req, res) {
            res.json(await models.reports.financialByCourse());
        },
    };
}

module.exports = { createReportController };
