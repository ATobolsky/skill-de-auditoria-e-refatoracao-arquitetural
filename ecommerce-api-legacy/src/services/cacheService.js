const cache = new Map();

function logAndCache(key, data) {
  console.log(`[LOG] Salvando no cache: ${key}`);
  cache.set(key, data);
}

module.exports = { logAndCache, cache };
