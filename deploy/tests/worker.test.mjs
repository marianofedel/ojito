// Pruebas del Worker sin Cloudflare: la base D1 se imita con SQLite de Node
// y GitHub con respuestas armadas. Uso: node tests/worker.test.mjs
import { DatabaseSync } from 'node:sqlite';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import worker, { retention } from '../src/worker.js';

const here = new URL('.', import.meta.url);
const schema = readFileSync(new URL('../migrations/0001_inicial.sql', here), 'utf8');

// --- D1 de mentira sobre SQLite
function makeD1() {
  const db = new DatabaseSync(':memory:');
  db.exec(schema);
  const stmt = (sql, args = []) => ({
    bind: (...a) => stmt(sql, a),
    first: async () => db.prepare(sql).get(...args) ?? null,
    all: async () => ({ results: db.prepare(sql).all(...args) }),
    run: async () => { db.prepare(sql).run(...args); return { success: true }; },
  });
  return { prepare: (sql) => stmt(sql), batch: async (list) => { for (const s of list) await s.run(); }, _db: db };
}

// --- GitHub de mentira
let calls = [];
const now = Date.now();
const iso = (daysAgo) => new Date(now - daysAgo * 86400000).toISOString();
function gh(url, init = {}) {
  const u = String(url);
  calls.push({ url: u, headers: Object.fromEntries(new Headers(init.headers || {})) });
  const h = { 'content-type': 'application/json', 'x-ratelimit-remaining': '4990', 'x-ratelimit-limit': '5000', 'x-ratelimit-reset': String(Math.floor(now / 1000) + 3600) };
  const ok = (body) => new Response(JSON.stringify(body), { status: 200, headers: h });
  if (u.startsWith('https://challenges.cloudflare.com/')) return new Response(JSON.stringify({ success: true }), { headers: { 'content-type': 'application/json' } });
  if (u.startsWith('https://raw.githubusercontent.com/')) return new Response('# Demo\nUn repo de prueba.\n', { status: 200 });
  if (u.endsWith('/repos/acme/demo')) return ok({ owner: { login: 'acme', type: 'User' }, name: 'demo', full_name: 'acme/demo', description: 'demo', stargazers_count: 3, forks_count: 0, subscribers_count: 1, created_at: iso(900), pushed_at: iso(3), default_branch: 'main', fork: false, archived: false, size: 10, html_url: 'https://github.com/acme/demo', license: null, topics: [] });
  if (u.endsWith('/users/acme')) return ok({ login: 'acme', created_at: iso(2000), public_repos: 4, avatar_url: 'https://x/foto.png' });
  if (u.includes('/git/trees/')) return ok({ tree: [{ type: 'blob', path: 'README.md' }, { type: 'blob', path: 'index.js' }], truncated: false });
  if (u.includes('/releases')) return ok([]);
  if (u.includes('/commits')) return ok([{ commit: { message: 'primer cambio', author: { name: 'A', date: iso(3) } }, author: { login: 'acme' } }]);
  if (u.includes('/stargazers/history')) return ok([]);
  if (u.includes('/search/repositories')) return ok({ items: [] });
  if (u.includes('/repos/nadie/nada')) return new Response('{}', { status: 404, headers: h });
  return new Response('{}', { status: 404, headers: h });
}
globalThis.fetch = gh;

const env = { DB: makeD1(), GITHUB_TOKEN: 'token-de-prueba', TURNSTILE_SECRET: 'secreto', CACHE_HORAS: '24', MIN_RESTANTES: '60', ASSETS: { fetch: async () => new Response('<h1>sitio</h1>', { headers: { 'content-type': 'text/html' } }) } };
function ctxNew() { const p = []; return { waitUntil: (x) => p.push(x), done: () => Promise.all(p) }; }
const post = (path, body, headers = {}) => new Request('https://ojito.test' + path, { method: 'POST', headers: { 'content-type': 'application/json', ...headers }, body: JSON.stringify(body) });
async function lines(res) { return (await res.text()).trim().split('\n').map((l) => JSON.parse(l)); }

let n = 0;
async function test(name, fn) { await fn(); n++; console.log('ok  ' + name); }

await test('análisis nuevo: manda los pasos y el resultado, y lo guarda', async () => {
  calls = [];
  const ctx = ctxNew();
  const res = await worker.fetch(post('/api/analizar', { repo: 'https://github.com/acme/demo', turnstile: 't' }, { 'cf-connecting-ip': '203.0.113.9' }), env, ctx);
  const out = await lines(res); await ctx.done();
  assert.equal(res.headers.get('content-type'), 'application/x-ndjson; charset=utf-8');
  assert.ok(out.some((m) => m.t === 'paso' && m.k === 'meta'));
  const fin = out.at(-1);
  assert.equal(fin.t, 'fin'); assert.equal(fin.guardado, false);
  assert.ok(fin.result.verdict);
  assert.deepEqual(fin.data.requests, []);
  const row = env.DB._db.prepare('SELECT * FROM resultados').get();
  assert.equal(row.repo, 'acme/demo');
  assert.ok(!JSON.stringify(row).includes('203.0.113.9'), 'la IP no se guarda');
  assert.ok(!row.vista.includes('foto.png'), 'la foto de perfil no se guarda');
  assert.ok(!row.vista.includes('"paths"'), 'la lista de archivos no se guarda');
});

await test('las consultas a la API llevan el token y User-Agent; las de raw y Turnstile no llevan el token', async () => {
  const api = calls.filter((c) => c.url.startsWith('https://api.github.com/'));
  assert.ok(api.length >= 6);
  for (const c of api) { assert.equal(c.headers.authorization, 'Bearer token-de-prueba'); assert.equal(c.headers['user-agent'], 'Ojito'); }
  for (const c of calls.filter((c) => !c.url.startsWith('https://api.github.com/'))) assert.ok(!c.headers.authorization);
  const total = calls.filter((c) => !c.url.startsWith('https://challenges.')).length;
  assert.ok(total <= 49, `entra en el límite de 50 llamadas del plan gratis (${total})`);
  console.log(`    ${total} llamadas a GitHub en este análisis`);
});

await test('el segundo pedido en menos de 24 h sale de la base y no consulta GitHub', async () => {
  calls = [];
  const ctx = ctxNew();
  const out = await lines(await worker.fetch(post('/api/analizar', { repo: 'github.com/acme/demo', turnstile: 't' }), env, ctx));
  assert.equal(out[0].t, 'fin', JSON.stringify(out)); assert.equal(out[0].guardado, true);
  assert.equal(out[0].view.tree.count, 2);
  assert.equal(calls.filter((c) => c.url.includes('github')).length, 0);
});

await test('sin Turnstile válido no se analiza', async () => {
  const e2 = { ...env, TURNSTILE_SECRET: 'secreto' };
  const res = await worker.fetch(post('/api/analizar', { repo: 'github.com/acme/demo' }), e2, ctxNew());
  assert.equal(res.status, 403);
});

await test('repo que no existe: error not-found y nada guardado', async () => {
  const ctx = ctxNew();
  const out = await lines(await worker.fetch(post('/api/analizar', { repo: 'github.com/nadie/nada', turnstile: 't' }), env, ctx)); await ctx.done();
  assert.deepEqual(out.at(-1), { t: 'error', kind: 'not-found' });
  assert.equal(env.DB._db.prepare("SELECT COUNT(*) n FROM resultados WHERE repo = 'nadie/nada'").get().n, 0);
});

await test('enlace que no es de GitHub: error de campo', async () => {
  const res = await worker.fetch(post('/api/analizar', { repo: 'https://gitlab.com/a/b', turnstile: 't' }), env, ctxNew());
  assert.equal(res.status, 400);
  assert.equal((await res.json()).host, 'GitLab');
});

await test('con pocas consultas en el token responde lo guardado o 429', async () => {
  env.DB._db.prepare("INSERT OR REPLACE INTO estado VALUES ('restantes','5'),('renueva',?)").run(String(Date.now() + 600000));
  const res = await worker.fetch(post('/api/analizar', { repo: 'github.com/otro/repo', turnstile: 't' }), env, ctxNew());
  assert.equal(res.status, 429);
  env.DB._db.prepare("DELETE FROM estado").run();
});

await test('Ya analizados lista y busca, y no muestra los ocultos', async () => {
  let r = await (await worker.fetch(new Request('https://ojito.test/api/analizados'), env, ctxNew())).json();
  assert.equal(r.items.length, 1);
  r = await (await worker.fetch(new Request('https://ojito.test/api/analizados?q=github.com/acme/demo'), env, ctxNew())).json();
  assert.equal(r.items[0].nombre, 'acme/demo');
  env.DB._db.prepare("UPDATE resultados SET oculto = 1").run();
  r = await (await worker.fetch(new Request('https://ojito.test/api/analizados'), env, ctxNew())).json();
  assert.equal(r.items.length, 0);
  const one = await worker.fetch(new Request('https://ojito.test/api/resultado/acme/demo'), env, ctxNew());
  assert.equal(one.status, 404);
  env.DB._db.prepare("UPDATE resultados SET oculto = 0").run();
});

await test('pedido de revisión: el mail es optativo; con mail pide la casilla de consentimiento', async () => {
  let res = await worker.fetch(post('/api/revision', { repo: 'github.com/acme/demo', mensaje: 'Es mío', email: 'a@b.co', turnstile: 't' }), env, ctxNew());
  assert.equal(res.status, 400);
  res = await worker.fetch(post('/api/revision', { repo: 'github.com/acme/demo', mensaje: 'Es mío', email: 'no-es-mail', consiente: true, turnstile: 't' }), env, ctxNew());
  assert.equal(res.status, 400);
  res = await worker.fetch(post('/api/revision', { repo: 'github.com/acme/demo', mensaje: 'Es mío', email: 'a@b.co', consiente: true, turnstile: 't' }), env, ctxNew());
  assert.equal(res.status, 201);
  res = await worker.fetch(post('/api/revision', { repo: 'github.com/acme/demo', mensaje: 'Sin mail', turnstile: 't' }), env, ctxNew());
  assert.equal(res.status, 201);
  const sin = env.DB._db.prepare("SELECT email, consiente_transferencia FROM pedidos_revision WHERE mensaje = 'Sin mail'").get();
  assert.equal(sin.email, null); assert.equal(sin.consiente_transferencia, 0);
  env.DB._db.prepare("DELETE FROM pedidos_revision WHERE mensaje = 'Sin mail'").run();
});

await test('plazos: el mail se borra a los 30 días y el texto a los 12 meses', async () => {
  const db = env.DB._db;
  db.prepare("INSERT INTO pedidos_revision (repo, mensaje, email, consiente_transferencia, creado_en) VALUES ('x/y','viejo','v@b.co',1,?)").run(iso(40));
  db.prepare("INSERT INTO pedidos_revision (repo, mensaje, email, consiente_transferencia, creado_en) VALUES ('x/z','muy viejo','w@b.co',1,?)").run(iso(400));
  await retention(env, new Date());
  const rows = db.prepare('SELECT repo, mensaje, email FROM pedidos_revision ORDER BY id').all();
  assert.equal(rows[0].email, 'a@b.co');
  assert.equal(rows[1].email, null); assert.equal(rows[1].mensaje, 'viejo');
  assert.equal(rows[2].email, null); assert.equal(rows[2].mensaje, null);
});

await test('las páginas llevan las cabeceras de seguridad', async () => {
  const res = await worker.fetch(new Request('https://ojito.test/'), env, ctxNew());
  assert.equal(res.headers.get('x-frame-options'), 'DENY');
  assert.ok(res.headers.get('content-security-policy').includes("frame-ancestors 'none'"));
});

await test('un pedido demasiado grande se rechaza', async () => {
  const res = await worker.fetch(post('/api/analizar', { repo: 'a/b', relleno: 'x'.repeat(10000) }), env, ctxNew());
  assert.equal(res.status, 400);
});

/* ------------------------------------------------------------ Usar mi GitHub */
const STATE = 'abcdefghijklmnop0123456789_-xyz';
const CHALLENGE = 'E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM';
const VERIFIER = 'dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk';
const ghEnv = { ...env, GITHUB_APP_CLIENT_ID: 'Iv23liPRUEBA', GITHUB_APP_CLIENT_SECRET: 'secreto-app' };
const get = (path) => new Request('https://ojito.test' + path);

await test('entrar: lleva a GitHub con client_id, PKCE S256 y la vuelta a la página de inicio', async () => {
  const res = await worker.fetch(get(`/api/github/entrar?state=${STATE}&challenge=${CHALLENGE}`), ghEnv, ctxNew());
  assert.equal(res.status, 302);
  const to = new URL(res.headers.get('location'));
  assert.equal(to.origin + to.pathname, 'https://github.com/login/oauth/authorize');
  assert.equal(to.searchParams.get('client_id'), 'Iv23liPRUEBA');
  assert.equal(to.searchParams.get('redirect_uri'), 'https://ojito.test/');
  assert.equal(to.searchParams.get('state'), STATE);
  assert.equal(to.searchParams.get('code_challenge'), CHALLENGE);
  assert.equal(to.searchParams.get('code_challenge_method'), 'S256');
  assert.equal(to.searchParams.get('scope'), null);
  assert.ok(!res.headers.get('location').includes('secreto'));
  assert.equal(res.headers.get('referrer-policy'), 'no-referrer');
});

await test('entrar: sin la app creada vuelve a la página con un error; datos raros dan 400', async () => {
  const res = await worker.fetch(get(`/api/github/entrar?state=${STATE}&challenge=${CHALLENGE}`), env, ctxNew());
  assert.equal(res.status, 302);
  const to = new URL(res.headers.get('location'));
  assert.equal(to.origin + to.pathname, 'https://ojito.test/');
  assert.equal(to.searchParams.get('error'), 'no_disponible');
  for (const q of [`state=corto&challenge=${CHALLENGE}`, `state=${STATE}&challenge=abc`, `state=${STATE}<script>&challenge=${CHALLENGE}`]) {
    assert.equal((await worker.fetch(get('/api/github/entrar?' + q), ghEnv, ctxNew())).status, 400);
  }
});

await test('token: canjea el código con el secreto y devuelve solo el acceso, sin el de refresco', async () => {
  let sent = null;
  globalThis.fetch = async (url, init = {}) => {
    if (String(url) === 'https://github.com/login/oauth/access_token') {
      sent = JSON.parse(init.body);
      return new Response(JSON.stringify({ access_token: 'ghu_abcdefghijklmnopqrstuvwxyz0123', expires_in: 28800, refresh_token: 'ghr_no-se-entrega', refresh_token_expires_in: 15897600, scope: '', token_type: 'bearer' }), { headers: { 'content-type': 'application/json' } });
    }
    return gh(url, init);
  };
  const res = await worker.fetch(post('/api/github/token', { code: '0123456789abcdef0123', verifier: VERIFIER }, { origin: 'https://ojito.test' }), ghEnv, ctxNew());
  globalThis.fetch = gh;
  assert.equal(res.status, 200);
  const out = await res.json();
  assert.deepEqual(out, { token: 'ghu_abcdefghijklmnopqrstuvwxyz0123', expiresIn: 28800 });
  assert.equal(sent.client_secret, 'secreto-app');
  assert.equal(sent.code_verifier, VERIFIER);
  assert.equal(sent.redirect_uri, 'https://ojito.test/');
  assert.equal(res.headers.get('cache-control'), 'no-store');
  // Nada de esto queda en la base.
  const db = env.DB._db;
  for (const t of ['resultados', 'pedidos_revision', 'estado']) {
    const rows = JSON.stringify(db.prepare(`SELECT * FROM ${t}`).all());
    assert.ok(!rows.includes('ghu_') && !rows.includes('ghr_'));
  }
});

await test('token: nunca dura más de 8 horas; código vencido, datos raros u otro sitio no pasan', async () => {
  globalThis.fetch = async (url, init = {}) => {
    const b = JSON.parse(init.body);
    if (b.code === 'vencido00000') return new Response(JSON.stringify({ error: 'bad_verification_code' }), { headers: { 'content-type': 'application/json' } });
    return new Response(JSON.stringify({ access_token: 'ghu_sinvencimiento000000' }), { headers: { 'content-type': 'application/json' } });
  };
  const ok = await worker.fetch(post('/api/github/token', { code: 'sinvence0000', verifier: VERIFIER }), ghEnv, ctxNew());
  assert.equal((await ok.json()).expiresIn, 28800);
  assert.equal((await worker.fetch(post('/api/github/token', { code: 'vencido00000', verifier: VERIFIER }), ghEnv, ctxNew())).status, 400);
  assert.equal((await worker.fetch(post('/api/github/token', { code: 'x', verifier: VERIFIER }), ghEnv, ctxNew())).status, 400);
  assert.equal((await worker.fetch(post('/api/github/token', { code: '0123456789abcdef0123', verifier: 'corto' }), ghEnv, ctxNew())).status, 400);
  assert.equal((await worker.fetch(post('/api/github/token', { code: '0123456789abcdef0123', verifier: VERIFIER }, { origin: 'https://otro.sitio' }), ghEnv, ctxNew())).status, 403);
  assert.equal((await worker.fetch(post('/api/github/token', { code: '0123456789abcdef0123', verifier: VERIFIER }), env, ctxNew())).status, 503);
  globalThis.fetch = gh;
});

await test('salir: le pide a GitHub que anule el acceso con la app, y no acepta cualquier cosa', async () => {
  let call = null;
  globalThis.fetch = async (url, init = {}) => { call = { url: String(url), init }; return new Response(null, { status: 204 }); };
  const res = await worker.fetch(post('/api/github/salir', { token: 'ghu_abcdefghijklmnopqrstuvwxyz0123' }), ghEnv, ctxNew());
  globalThis.fetch = gh;
  assert.equal(res.status, 204);
  assert.equal(call.url, 'https://api.github.com/applications/Iv23liPRUEBA/token');
  assert.equal(call.init.method, 'DELETE');
  assert.equal(new Headers(call.init.headers).get('authorization'), 'Basic ' + btoa('Iv23liPRUEBA:secreto-app'));
  assert.deepEqual(JSON.parse(call.init.body), { access_token: 'ghu_abcdefghijklmnopqrstuvwxyz0123' });
  assert.equal((await worker.fetch(post('/api/github/salir', { token: 'cualquier cosa' }), ghEnv, ctxNew())).status, 400);
});

console.log(`\n${n} pruebas pasaron`);
