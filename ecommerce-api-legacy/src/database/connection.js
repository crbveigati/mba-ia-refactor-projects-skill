const sqlite3 = require('sqlite3');

// Envolve o driver de callbacks em uma API com Promises + transação serializada.
function openDatabase(filename) {
    const raw = new sqlite3.Database(filename);

    const run = (sql, params = []) => new Promise((resolve, reject) => {
        raw.run(sql, params, function onRun(err) {
            if (err) return reject(err);
            resolve({ lastID: this.lastID, changes: this.changes });
        });
    });
    const get = (sql, params = []) => new Promise((resolve, reject) => {
        raw.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
    });
    const all = (sql, params = []) => new Promise((resolve, reject) => {
        raw.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
    });
    const exec = (sql) => new Promise((resolve, reject) => {
        raw.exec(sql, (err) => (err ? reject(err) : resolve()));
    });
    const close = () => new Promise((resolve, reject) => {
        raw.close((err) => (err ? reject(err) : resolve()));
    });

    // Uma conexão só: as transações entram numa fila para não se intercalarem.
    let queue = Promise.resolve();
    function transaction(work) {
        const next = queue.then(async () => {
            await run('BEGIN');
            try {
                const result = await work();
                await run('COMMIT');
                return result;
            } catch (err) {
                await run('ROLLBACK');
                throw err;
            }
        });
        queue = next.catch(() => {});
        return next;
    }

    return { run, get, all, exec, close, transaction };
}

module.exports = { openDatabase };
