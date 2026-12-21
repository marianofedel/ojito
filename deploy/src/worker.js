/*
 * Ojito · Worker de Cloudflare (propuesta para el lanzamiento)
 *
 * Usa el mismo motor que el artefacto (app/src/engine.js): collect() pide los
 * datos públicos a GitHub y evaluate() calcula el veredicto. La diferencia es
 * que acá las consultas salen del servidor con el token de la cuenta de Ojito,
 * guardado como secreto, y el resultado queda en la base D1.
 *
 * Lo que este Worker NO hace, a propósito:
 *   - No lee ni guarda la IP, el navegador ni cookies de quien pide.
 *   - No baja ni ejecuta código de los repos: solo lee texto.
 *
 * Rutas:
 *   POST /api/analizar          { repo, turnstile } → líneas NDJSON con el avance y el resultado
 *   GET  /api/resultado/:o/:r   → el último resultado guardado de ese repo
 *   GET  /api/analizados?q=     → lista para la página Ya analizados (máx. 30)
 *   POST /api/revision          { repo, mensaje, email?, consiente, turnstile } → pedido de revisión (consiente solo si hay mail)
 *   todo lo demás               → archivos estáticos de ./public
 */
import Engine from '../../app/src/engine.js';

const JSON_HEADERS = { 'content-type': 'application/json; charset=utf-8' };
const MAX_BODY = 8 * 1024; // ningún pedido a la API necesita más de 8 KB

const SECURITY_HEADERS = {
  'strict-transport-security': 'max-age=31536000; includeSubDomains',
  'x-content-type-options': 'nosniff',
  'x-frame-options': 'DENY',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'permissions-policy': 'camera=(), microphone=(), geolocation=(), interest-cohort=()',
  // Turnstile necesita challenges.cloudflare.com; Web Analytics, static.cloudflareinsights.com.
  'content-security-policy': [
    "default-src 'self'",
    "script-src 'self' 'unsafe-inline' https://challenges.cloudflare.com https://static.cloudflareinsights.com",
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data:",
    "font-src 'self'",
    "connect-src 'self' https://cloudflareinsights.com https://api.github.com https://raw.githubusercontent.com https://api.osv.dev",
    "frame-src https://challenges.cloudflare.com",
    "frame-ancestors 'none'",
    "base-uri 'none'",
    "form-action 'self'",
  ].join('; '),
};

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    let res;
    try {
      if (url.pathname.startsWith('/api/')) res = await api(request, env, ctx, url);
      else res = await env.ASSETS.fetch(request);
    } catch (e) {
      console.error('error interno', e && e.message);
      res = json({ error: 'other' }, 500);
    }
    return withSecurity(res);
  },

  // Borrado automático según los plazos de Privacidad.
  async scheduled(event, env, ctx) {
    await retention(env, new Date());
  },
};

/* ------------------------------------------------------------ rutas */
async function api(request, env, ctx, url) {
  const p = url.pathname;
  if (p === '/api/analizar' && request.method === 'POST') return analizar(request, env, ctx);
  if (p === '/api/revision' && request.method === 'POST') return revision(request, env);
  if (p === '/api/analizados' && request.method === 'GET') return analizados(env, url);
  const m = /^\/api\/resultado\/([^/]+)\/([^/]+)$/.exec(p);
  if (m && request.method === 'GET') {
    const parsed = Engine.parseRepoUrl(`https://github.com/${decodeURIComponent(m[1])}/${decodeURIComponent(m[2])}`);
    if (!parsed.ok) return json({ error: 'not-repo' }, 400);
    const row = await getStored(env, key(parsed.owner, parsed.repo));
    if (!row || row.oculto) return json({ error: 'not-found' }, 404);
    return json(storedPayload(row), 200, { 'cache-control': 'public, max-age=300' });
  }
  return json({ error: 'not-found' }, 404);
}

/* ------------------------------------------------------------ analizar */
async function analizar(request, env, ctx) {
  const body = await readJson(request);
  if (!body) return json({ error: 'bad-request' }, 400);
  const parsed = Engine.parseRepoUrl(body.repo);
  if (!parsed.ok) return json({ error: 'field', kind: parsed.kind, host: parsed.host }, 400);
  if (!(await turnstileOk(env, body.turnstile))) return json({ error: 'turnstile' }, 403);

  const k = key(parsed.owner, parsed.repo);
  const stored = await getStored(env, k);
  const maxAge = (+env.CACHE_HORAS || 24) * 3600 * 1000;
  const fresh = stored && Date.now() - Date.parse(stored.analizado_en) < maxAge;

  // Si se analizó hace poco, se responde lo guardado: no gasta consultas de GitHub.
  if (fresh) return ndjsonOnce({ t: 'fin', guardado: true, ...storedPayload(stored) });

  // Si al token le quedan pocas consultas, se responde lo guardado (aunque sea viejo) o se avisa.
  const budget = await getBudget(env);
  if (budget.low) {
    if (stored) return ndjsonOnce({ t: 'fin', guardado: true, viejo: true, ...storedPayload(stored) });
    return json({ error: 'rate-limit', reset: budget.reset }, 429);
  }

  // Análisis nuevo: se manda el avance paso a paso para que la pantalla Analizando funcione igual.
  const { readable, writable } = new TransformStream();
  const w = writable.getWriter();
  const enc = new TextEncoder();
  const send = (obj) => w.write(enc.encode(JSON.stringify(obj) + '\n'));

  ctx.waitUntil((async () => {
    try {
      const data = await Engine.collect(parsed.owner, parsed.repo, {
        token: env.GITHUB_TOKEN,
        fetch: githubFetch,
        onStep: (k2, st, payload) => { send(k2 === 'meta' ? { t: 'paso', k: 'meta', s: st, repo: payload } : { t: 'paso', k: k2, s: st }); },
      });
      const result = Engine.evaluate(data);
      await saveBudget(env, data.rate);
      await saveResult(env, k, data, result);
      await send({ t: 'fin', guardado: false, data: publicData(data), result });
    } catch (e) {
      if (e && e.kind === 'rate-limit') await saveBudget(env, { remaining: 0, reset: Date.now() + 3600 * 1000 });
      if (e && e.kind === 'bad-token') console.error('el token de GitHub no funciona o venció');
      await send({ t: 'error', kind: (e && e.kind) || 'other' });
    } finally {
      await w.close();
    }
  })());

  return new Response(readable, { headers: { 'content-type': 'application/x-ndjson; charset=utf-8', 'cache-control': 'no-store' } });
}

// GitHub pide un User-Agent en cada consulta que no sale de un navegador.
function githubFetch(input, init = {}) {
  const headers = new Headers(init.headers || {});
  headers.set('User-Agent', 'Ojito');
  return fetch(input, { ...init, headers });
}

// Lo que se devuelve al navegador: sin el registro de consultas ni el estado del token.
function publicData(data) {
  const { requests, rate, ...rest } = data;
  return { ...rest, requests: [], rate: {} };
}

// Lo que se guarda para mostrar la tarjeta del repo más adelante.
// Solo datos públicos del repo y de la cuenta, sin foto de perfil ni lista de autores de cambios.
function viewOf(data) {
  return {
    repo: data.repo,
    account: data.account ? { login: data.account.login, type: data.account.type, createdAt: data.account.createdAt, verified: data.account.verified } : null,
    tree: data.tree ? { count: data.tree.paths.length, truncated: data.tree.truncated, empty: !!data.tree.empty } : null,
    fetchedAt: data.fetchedAt,
  };
}

/* ------------------------------------------------------------ base de datos */
const key = (owner, repo) => `${owner}/${repo}`.toLowerCase();

async function getStored(env, k) {
  return env.DB.prepare('SELECT * FROM resultados WHERE repo = ?').bind(k).first();
}

function storedPayload(row) {
  return {
    view: JSON.parse(row.vista),
    result: JSON.parse(row.resultado),
    analizadoEn: row.analizado_en,
    revisadoEn: row.revisado_en || null,
    notaRevision: row.nota_revision || null,
  };
}

async function saveResult(env, k, data, result) {
  await env.DB.prepare(
    `INSERT INTO resultados (repo, nombre, veredicto, graves, leves, resultado, vista, catalogo, analizado_en)
     VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9)
     ON CONFLICT (repo) DO UPDATE SET nombre = ?2, veredicto = ?3, graves = ?4, leves = ?5, resultado = ?6,
       vista = ?7, catalogo = ?8, analizado_en = ?9, revisado_en = NULL, nota_revision = NULL`
  ).bind(k, data.repo.fullName, result.verdict, result.graves, result.leves, JSON.stringify(result),
    JSON.stringify(viewOf(data)), result.catalog, new Date().toISOString()).run();
}

async function getBudget(env) {
  const rows = await env.DB.prepare("SELECT clave, valor FROM estado WHERE clave IN ('restantes', 'renueva')").all();
  const m = Object.fromEntries((rows.results || []).map((r) => [r.clave, r.valor]));
  const remaining = m.restantes == null ? null : +m.restantes;
  const reset = m.renueva == null ? null : +m.renueva;
  const min = +env.MIN_RESTANTES || 60;
  const low = remaining != null && remaining < min && reset != null && Date.now() < reset;
  return { remaining, reset, low };
}

async function saveBudget(env, rate) {
  if (!rate || rate.remaining == null) return;
  const up = 'INSERT INTO estado (clave, valor) VALUES (?1, ?2) ON CONFLICT (clave) DO UPDATE SET valor = ?2';
  await env.DB.batch([
    env.DB.prepare(up).bind('restantes', String(rate.remaining)),
    env.DB.prepare(up).bind('renueva', String(rate.reset || Date.now() + 3600 * 1000)),
  ]);
}

/* ------------------------------------------------------------ Ya analizados */
async function analizados(env, url) {
  const q = (url.searchParams.get('q') || '').trim().toLowerCase().slice(0, 140);
  let stmt;
  if (q) {
    const p = Engine.parseRepoUrl(q);
    const term = p.ok ? key(p.owner, p.repo) : q.replace(/[%_]/g, '');
    stmt = env.DB.prepare(
      `SELECT nombre, veredicto, graves, leves, analizado_en, revisado_en FROM resultados
       WHERE oculto = 0 AND repo LIKE ?1 ORDER BY analizado_en DESC LIMIT 30`
    ).bind('%' + term + '%');
  } else {
    stmt = env.DB.prepare(
      `SELECT nombre, veredicto, graves, leves, analizado_en, revisado_en FROM resultados
       WHERE oculto = 0 ORDER BY analizado_en DESC LIMIT 30`
    );
  }
  const rows = await stmt.all();
  return json({ items: rows.results || [] }, 200, { 'cache-control': 'public, max-age=60', 'x-robots-tag': 'noindex' });
}

/* ------------------------------------------------------------ pedidos de revisión */
async function revision(request, env) {
  const body = await readJson(request);
  if (!body) return json({ error: 'bad-request' }, 400);
  const parsed = Engine.parseRepoUrl(body.repo);
  if (!parsed.ok) return json({ error: 'not-repo' }, 400);
  if (!(await turnstileOk(env, body.turnstile))) return json({ error: 'turnstile' }, 403);
  const mensaje = String(body.mensaje || '').trim().slice(0, 2000);
  const email = String(body.email || '').trim().slice(0, 254);
  if (!mensaje) return json({ error: 'field', kind: 'mensaje' }, 400);
  // El mail es optativo (Privacidad). Si lo dejan, hace falta la casilla de transferencia a EE.UU.
  if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return json({ error: 'field', kind: 'email' }, 400);
  if (email && body.consiente !== true) return json({ error: 'field', kind: 'consiente' }, 400);
  await env.DB.prepare(
    'INSERT INTO pedidos_revision (repo, mensaje, email, consiente_transferencia, creado_en) VALUES (?, ?, ?, ?, ?)'
  ).bind(key(parsed.owner, parsed.repo), mensaje, email || null, email ? 1 : 0, new Date().toISOString()).run();
  return json({ ok: true }, 201);
}

/* ------------------------------------------------------------ plazos de borrado */
export async function retention(env, now) {
  const d30 = new Date(now - 30 * 86400000).toISOString();
  const d365 = new Date(now - 365 * 86400000).toISOString();
  await env.DB.batch([
    // Mail: se borra al responder o a los 30 días.
    env.DB.prepare('UPDATE pedidos_revision SET email = NULL WHERE email IS NOT NULL AND (respondido_en IS NOT NULL OR creado_en < ?)').bind(d30),
    // Texto: se borra a los 12 meses (queda solo que hubo un pedido y su fecha).
    env.DB.prepare('UPDATE pedidos_revision SET mensaje = NULL WHERE mensaje IS NOT NULL AND creado_en < ?').bind(d365),
  ]);
}

/* ------------------------------------------------------------ Turnstile, sin IP */
async function turnstileOk(env, token) {
  // En la compu, con .dev.vars, se puede usar la clave de prueba de Cloudflare que siempre pasa.
  if (!env.TURNSTILE_SECRET) return env.ENTORNO === 'local';
  if (!token || typeof token !== 'string' || token.length > 2048) return false;
  const form = new FormData();
  form.append('secret', env.TURNSTILE_SECRET);
  form.append('response', token);
  // A propósito no se manda "remoteip": Ojito no maneja la IP de nadie.
  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body: form });
    const out = await r.json();
    return !!out.success;
  } catch (e) {
    return false;
  }
}

/* ------------------------------------------------------------ utilidades */
async function readJson(request) {
  const len = +(request.headers.get('content-length') || 0);
  if (len > MAX_BODY) return null;
  try {
    const text = await request.text();
    if (text.length > MAX_BODY) return null;
    const v = JSON.parse(text);
    return v && typeof v === 'object' ? v : null;
  } catch (e) {
    return null;
  }
}

function json(obj, status = 200, extra = {}) {
  return new Response(JSON.stringify(obj), { status, headers: { ...JSON_HEADERS, 'cache-control': 'no-store', ...extra } });
}

function ndjsonOnce(obj) {
  return new Response(JSON.stringify(obj) + '\n', { headers: { 'content-type': 'application/x-ndjson; charset=utf-8', 'cache-control': 'no-store' } });
}

function withSecurity(res) {
  const r = new Response(res.body, res);
  for (const [k, v] of Object.entries(SECURITY_HEADERS)) if (!r.headers.has(k)) r.headers.set(k, v);
  return r;
}
