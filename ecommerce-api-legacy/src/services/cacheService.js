// Cache em memória encapsulado (substitui o globalCache mutável exportado em utils.js).
function createCacheService() {
    const store = new Map();
    return {
        set: (key, value) => store.set(key, value),
        get: (key) => store.get(key),
    };
}

module.exports = { createCacheService };
