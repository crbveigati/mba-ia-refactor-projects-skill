function createUserModel(db) {
    return {
        findByEmail: (email) => db.get('SELECT id, name, email FROM users WHERE email = ?', [email]),
        findById: (id) => db.get('SELECT id, name, email FROM users WHERE id = ?', [id]),
        create: async ({ name, email, passwordHash }) => {
            const { lastID } = await db.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash]);
            return lastID;
        },
        deleteById: (id) => db.run('DELETE FROM users WHERE id = ?', [id]),
    };
}

module.exports = { createUserModel };
