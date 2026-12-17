function createEnrollmentModel(db) {
    return {
        create: async (userId, courseId) => {
            const { lastID } = await db.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]);
            return lastID;
        },
        deleteByUser: (userId) => db.run('DELETE FROM enrollments WHERE user_id = ?', [userId]),
    };
}

module.exports = { createEnrollmentModel };
