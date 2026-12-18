/*
 * Ojito · motor de análisis
 *
 * Dos partes separadas a propósito:
 *   1. collect(): pide los datos públicos a GitHub (API REST + archivos crudos).
 *   2. evaluate(): función pura que recibe esos datos y devuelve el veredicto.
 *
 * evaluate() no hace pedidos ni toca el DOM, así que se puede reusar tal cual
 * en un Cloudflare Worker y probar en Node con datos de prueba.
 *
 * Ojito nunca baja ni ejecuta el código: solo lee texto.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.OjitoEngine = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const CATALOG_VERSION = '2026-12-18';
  const ENGINE_VERSION = '2026-12-18b'; // consultas a la vez y paquetes maliciosos de OSV
  const API = 'https://api.github.com';
  const RAW = 'https://raw.githubusercontent.com';
  const DAY = 86400000;

  // Las 9 revisiones, en el orden en que se muestran.
  const CHECKS = [
    { key: 'readme', name: 'README y sus enlaces', doing: 'Mirando el README…' },
    { key: 'releases', name: 'Archivos de Releases', doing: 'Mirando los archivos para bajar…' },
    { key: 'files', name: 'Lista de archivos del repo', doing: 'Mirando la lista de archivos…' },
    { key: 'config', name: 'Archivos de configuración', doing: 'Leyendo los archivos de configuración…' },
    { key: 'history', name: 'Historial de cambios', doing: 'Mirando el historial de cambios…' },
    { key: 'names', name: 'Nombres parecidos a repos conocidos', doing: 'Buscando repos con nombres parecidos…' },
    { key: 'stars', name: 'Ritmo de estrellas', doing: 'Mirando cómo llegaron las estrellas…' },
    { key: 'repoAge', name: 'Fecha de creación del repo', doing: 'Mirando cuándo se creó el repo…' },
    { key: 'accountAge', name: 'Antigüedad de la cuenta del autor', doing: 'Mirando la antigüedad de la cuenta…' },
  ];

  // ------------------------------------------------------------ enlaces
  function parseRepoUrl(input) {
    let s = String(input || '').trim();
    if (!s) return { ok: false, kind: 'empty' };
    s = s.replace(/^git\+/, '').replace(/^git@github\.com:/i, 'https://github.com/');
    // "cuenta/repo" a secas: el campo ya muestra github.com/ adelante (las cuentas no llevan puntos)
    if (/^[A-Za-z0-9-]+\/[^\s]+$/.test(s) && !/^[a-z]+:/i.test(s)) s = 'github.com/' + s;
    else if (/^[A-Za-z0-9-]{1,39}\/?$/.test(s)) return { ok: false, kind: 'profile', owner: s.replace(/\/$/, '') };
    if (!/^[a-z]+:\/\//i.test(s)) s = 'https://' + s;
    let u;
    try { u = new URL(s); } catch (e) { return { ok: false, kind: 'not-url' }; }
    const host = u.hostname.toLowerCase().replace(/^www\./, '');
    if (/(^|\.)gitlab\.com$/.test(host)) return { ok: false, kind: 'other-host', host: 'GitLab' };
    if (/(^|\.)bitbucket\.org$/.test(host)) return { ok: false, kind: 'other-host', host: 'Bitbucket' };
    if (/(^|\.)codeberg\.org$/.test(host)) return { ok: false, kind: 'other-host', host: 'Codeberg' };
    const parts = u.pathname.split('/').filter(Boolean);
    if (host === 'raw.githubusercontent.com' && parts.length >= 2) return okRepo(parts[0], parts[1]);
    if (host.endsWith('.github.io')) {
      const owner = host.slice(0, -'.github.io'.length);
      return parts.length ? okRepo(owner, parts[0]) : { ok: false, kind: 'profile', owner };
    }
    if (host !== 'github.com') return { ok: false, kind: 'not-github' };
    const reserved = ['orgs', 'settings', 'marketplace', 'explore', 'topics', 'trending', 'collections', 'sponsors', 'notifications', 'login', 'signup', 'features', 'about', 'pricing', 'search', 'issues', 'pulls', 'apps', 'enterprise', 'new'];
    if (!parts.length) return { ok: false, kind: 'not-repo' };
    if (reserved.includes(parts[0].toLowerCase())) {
      if (parts[0].toLowerCase() === 'orgs' && parts[1]) return { ok: false, kind: 'profile', owner: parts[1] };
      return { ok: false, kind: 'not-repo' };
    }
    if (parts.length === 1) return { ok: false, kind: 'profile', owner: parts[0] };
    return okRepo(parts[0], parts[1]);
  }
  function okRepo(owner, repo) {
    repo = repo.replace(/\.git$/i, '');
    const valid = /^[A-Za-z0-9-]{1,39}$/.test(owner) && /^[A-Za-z0-9._-]{1,100}$/.test(repo);
    if (!valid) return { ok: false, kind: 'not-repo' };
    return { ok: true, owner, repo };
  }

  // ------------------------------------------------------------ pedidos
  class GitHubError extends Error {
    constructor(kind, status, message) { super(message || kind); this.kind = kind; this.status = status; }
  }

  function makeClient(opts) {
    const f = opts.fetch || ((...a) => fetch(...a));
    const token = opts.token || '';
    const log = [];
    const rate = { remaining: null, limit: null, reset: null, searchRemaining: null };

    const withCtx = (e) => Object.assign(e, { rate, log });
    async function api(path, { optional = false, headers = {}, bucket = 'core' } = {}) {
      const url = API + path;
      const h = Object.assign({ Accept: 'application/vnd.github+json' }, headers);
      if (token) h.Authorization = 'Bearer ' + token;
      const t0 = Date.now();
      let res;
      try {
        res = await f(url, { headers: h });
      } catch (e) {
        log.push({ url, status: 'sin respuesta', ms: Date.now() - t0 });
        throw withCtx(new GitHubError('network', 0, String(e && e.message || e)));
      }
      const rem = res.headers.get('x-ratelimit-remaining');
      const lim = res.headers.get('x-ratelimit-limit');
      const rst = res.headers.get('x-ratelimit-reset');
      if (rem !== null) {
        if (bucket === 'search') rate.searchRemaining = +rem;
        else { rate.remaining = +rem; rate.limit = +lim; rate.reset = rst ? +rst * 1000 : null; }
      }
      log.push({ url, status: res.status, ms: Date.now() - t0, remaining: rem === null ? undefined : +rem, bucket });
      if (res.status === 404) throw withCtx(new GitHubError('not-found', 404));
      if (res.status === 401) throw withCtx(new GitHubError('bad-token', 401));
      if ((res.status === 403 || res.status === 429) && (rem === '0' || res.status === 429)) throw withCtx(new GitHubError('rate-limit', res.status));
      if (res.status === 409 && optional) return null; // repo vacío
      if (!res.ok) throw withCtx(new GitHubError(res.status >= 500 ? 'github-down' : 'http', res.status));
      return res.json();
    }

    async function raw(owner, repo, ref, path) {
      const url = `${RAW}/${owner}/${repo}/${encodeURIComponent(ref)}/${path.split('/').map(encodeURIComponent).join('/')}`;
      const t0 = Date.now();
      try {
        const res = await f(url);
        log.push({ url, status: res.status, ms: Date.now() - t0, bucket: 'raw' });
        if (!res.ok) return null;
        const text = await res.text();
        return text.slice(0, 200000); // nunca más de 200 KB por archivo
      } catch (e) {
        log.push({ url, status: 'sin respuesta', ms: Date.now() - t0, bucket: 'raw' });
        return null;
      }
    }
    return { api, raw, log, rate };
  }

  // Archivos de configuración que se leen como texto (nunca se ejecutan).
  const CONFIG_PATTERNS = [
    /(^|\/)package\.json$/i,
    /\.(cs|vb|fs|vcx)proj$/i,
    /(^|\/)Directory\.Build\.(props|targets)$/i,
    /\.targets$/i,
    /(^|\/)\.claude\/settings(\.local)?\.json$/i,
    /(^|\/)\.vscode\/tasks\.json$/i,
    /(^|\/)\.cursor\/hooks\.json$/i,
    /(^|\/)\.mcp\.json$/i,
  ];

  // Memoria chica del navegador (localStorage) para datos que casi no cambian,
  // como la fecha de creación de una cuenta. En Node o en el servidor no hay.
  function defaultCache() {
    try {
      if (typeof localStorage === 'undefined') return null;
      const k = '__ojito_t'; localStorage.setItem(k, '1'); localStorage.removeItem(k);
      return {
        get(key) { try { const v = JSON.parse(localStorage.getItem('ojito:' + key) || 'null'); return v && v.exp > Date.now() ? v.val : null; } catch (e) { return null; } },
        set(key, val, ttl) { try { localStorage.setItem('ojito:' + key, JSON.stringify({ exp: Date.now() + ttl, val })); } catch (e) {} },
      };
    } catch (e) { return null; }
  }

  // Corre fn sobre cada elemento, de a n por vez, y devuelve los resultados en el mismo orden.
  async function pool(items, n, fn) {
    const out = new Array(items.length); let i = 0;
    const worker = async () => { while (i < items.length) { const k = i++; out[k] = await fn(items[k], k); } };
    await Promise.all(Array.from({ length: Math.min(n, items.length) }, worker));
    return out;
  }

  // ------------------------------------------------------------ OSV
  // OSV.dev es una base abierta y gratuita de problemas conocidos en paquetes. Incluye la
  // lista de paquetes maliciosos de la OpenSSF (sus registros empiezan con "MAL-").
  // Ojito le pregunta por las dependencias de npm de los package.json que ya leyó.
  // No pide clave ni gasta consultas de GitHub. Si no responde, la revisión sigue igual.
  const OSV = 'https://api.osv.dev';
  const DEP_FIELDS = ['dependencies', 'devDependencies', 'optionalDependencies'];

  // Saca nombre y versión de cada dependencia. Si el pedido es un rango ("^1.2.3"),
  // se usa la versión de base, que es una de las que puede instalarse.
  function npmDeps(configs) {
    const deps = []; const seen = new Set();
    for (const c of configs || []) {
      if (!/(^|\/)package\.json$/i.test(c.path)) continue;
      let pkg = null; try { pkg = JSON.parse(c.text); } catch (e) { continue; }
      for (const f of DEP_FIELDS) {
        const o = pkg && pkg[f]; if (!o || typeof o !== 'object') continue;
        for (let [name, spec] of Object.entries(o)) {
          if (typeof spec !== 'string') continue;
          const alias = /^npm:(@?[^@\s]+)@?(.*)$/.exec(spec.trim());
          if (alias) { name = alias[1]; spec = alias[2] || '*'; }
          if (!/^(@[a-z0-9._~-]+\/)?[a-z0-9._~-]+$/i.test(name)) continue;
          if (/^(git|github:|https?:|file:|link:|workspace:|portal:|\.|\/)/i.test(spec.trim())) continue;
          const m = /(\d+\.\d+\.\d+(?:-[0-9a-z.-]+)?)/i.exec(spec);
          const version = m ? m[1] : null;
          const key = name + '@' + (version || '');
          if (seen.has(key)) continue; seen.add(key);
          deps.push({ name, spec, version, file: c.path });
          if (deps.length >= 400) return deps;
        }
      }
    }
    return deps;
  }

  // Un registro sin versión puntual cuenta solo si marca todas las versiones del paquete.
  function wholePackage(vuln, name) {
    return (vuln.affected || []).some((a) => a.package && lower(a.package.name) === lower(name) &&
      (a.ranges || []).some((r) => {
        const ev = r.events || [];
        return ev.some((e) => e.introduced === '0') && !ev.some((e) => e.fixed || e.last_affected || e.limit);
      }));
  }

  async function checkOsv(configs, opts) {
    if (opts.osv === false) return null;
    const deps = npmDeps(configs);
    if (!deps.length) return { checked: 0, malicious: [] };
    const f = opts.fetch || ((...a) => fetch(...a));
    const requests = [];
    const call = async (url, init) => {
      const t0 = Date.now();
      try {
        const res = await f(url, init);
        requests.push({ url, status: res.status, ms: Date.now() - t0, bucket: 'osv' });
        return res.ok ? await res.json() : null;
      } catch (e) {
        requests.push({ url, status: 'sin respuesta', ms: Date.now() - t0, bucket: 'osv' });
        return null;
      }
    };
    const body = { queries: deps.map((d) => d.version ? { package: { name: d.name, ecosystem: 'npm' }, version: d.version } : { package: { name: d.name, ecosystem: 'npm' } }) };
    const j = await call(OSV + '/v1/querybatch', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    if (!j || !Array.isArray(j.results)) return { checked: deps.length, malicious: [], error: true, requests };
    const hits = [];
    deps.forEach((d, i) => {
      const ids = ((j.results[i] && j.results[i].vulns) || []).map((v) => v.id).filter((id) => /^MAL-/.test(id));
      if (ids.length) hits.push(Object.assign({ ids }, d));
    });
    // Se lee el registro de cada uno (hasta 5, para no tardar): si OSV lo retiró, no cuenta.
    // Sin versión, la base devuelve todo lo que alguna vez tuvo el paquete, así que además
    // tiene que marcar el paquete entero.
    const top = hits.slice(0, 5);
    await Promise.all(top.map(async (h) => {
      const v = await call(OSV + '/v1/vulns/' + encodeURIComponent(h.ids[0]));
      if (v && v.withdrawn) h.ok = false;
      else if (h.version) h.ok = true;
      else h.ok = !!(v && wholePackage(v, h.name));
    }));
    const malicious = top.filter((h) => h.ok).map(({ name, spec, version, file, ids }) => ({ name, spec, version, file, id: ids[0] }));
    return { checked: deps.length, malicious, requests };
  }

  function repoFrom(r, viaSearch) {
    return {
      owner: r.owner.login, name: r.name, fullName: r.full_name, description: r.description || '',
      homepage: r.homepage || '', topics: r.topics || [], stars: r.stargazers_count, forks: r.forks_count,
      // La búsqueda no trae cuánta gente sigue el repo ni de qué repo es fork.
      watchers: viaSearch ? null : r.subscribers_count, createdAt: r.created_at, pushedAt: r.pushed_at, defaultBranch: r.default_branch,
      fork: r.fork, parent: r.parent ? { fullName: r.parent.full_name, stars: r.parent.stargazers_count } : null,
      archived: r.archived, size: r.size, htmlUrl: r.html_url, license: r.license ? r.license.spdx_id : null,
      ownerType: r.owner.type,
    };
  }

  async function collect(owner, repo, opts = {}) {
    const client = makeClient(opts);
    // Sin token, GitHub da 60 consultas por hora y aparte 10 búsquedas por minuto.
    // Lo que se puede pedir por búsqueda, se pide por ahí para cuidar las 60.
    const thrifty = opts.thrifty != null ? !!opts.thrifty : !opts.token;
    const cache = opts.cache !== undefined ? opts.cache : defaultCache();
    const searchOk = () => client.rate.searchRemaining == null || client.rate.searchRemaining > 0;
    async function search(path) {
      if (!searchOk()) return null;
      try { return await client.api(path, { bucket: 'search' }); } catch (e) { if (e.kind === 'network') throw e; return null; }
    }
    const step = opts.onStep || (() => {});
    const data = { owner, repo, fetchedAt: new Date().toISOString(), failed: {}, catalog: CATALOG_VERSION };
    const fail = (key, why) => { data.failed[key] = why; step(key, 'fail'); };
    const out = () => client.rate.remaining === 0 && (!client.rate.reset || client.rate.reset > Date.now());
    const skip = (key, path) => { client.log.push({ url: API + path, status: 'no se pidió', ms: 0, skipped: true }); fail(key, 'rate-limit'); };

    // 1. El repo. Primero por búsqueda (no gasta de las 60). Si no aparece, es un fork
    //    (hace falta saber de qué repo) o tiene muchas estrellas (hace falta saber cuántos
    //    lo siguen), se pide el repo directo. Si no existe, se corta acá.
    let r = null, viaSearch = false;
    if (thrifty) {
      const s = await search(`/search/repositories?q=${encodeURIComponent(`repo:${owner}/${repo} fork:true`)}&per_page=1`);
      const hit = s && (s.items || []).find((x) => lower(x.full_name) === lower(`${owner}/${repo}`));
      if (hit && !hit.fork && hit.stargazers_count < 1000 && hit.default_branch) { r = hit; viaSearch = true; }
    }
    if (!r) r = await client.api(`/repos/${owner}/${repo}`);
    data.repo = repoFrom(r, viaSearch);
    step('meta', 'ok', data.repo); step('repoAge', 'ok');
    const ref = data.repo.defaultBranch;
    const O = data.repo.owner, R = data.repo.name;

    // Desde acá las consultas no dependen unas de otras, así que salen todas a la vez:
    // la revisión tarda lo que tarda la más lenta, no la suma de todas.
    // Solo el README, la configuración y OSV esperan la lista de archivos.
    const treePath = `/repos/${O}/${R}/git/trees/${encodeURIComponent(ref)}?recursive=1`;

    // 2. La lista de archivos, y lo que se lee a partir de ella.
    const filesPart = (async () => {
      step('files', 'now');
      if (out()) { data.tree = null; skip('files', treePath); }
      else try {
        const t = await client.api(treePath, { optional: true });
        if (!t) data.tree = { paths: [], truncated: false, empty: true };
        else data.tree = { paths: t.tree.filter((x) => x.type === 'blob').map((x) => x.path), truncated: !!t.truncated };
        step('files', 'ok');
      } catch (e) {
        data.tree = null; fail('files', e.kind);
      }

      // 3. El README y los archivos de configuración, desde raw (no gasta del límite).
      step('readme', 'now'); step('config', 'now');
      const paths = data.tree ? data.tree.paths : [];
      const readmePart = (async () => {
        const readmePath = paths.filter((p) => /^readme(\.[a-z]+)?$/i.test(p)).sort((a, b) => a.length - b.length)[0]
          || paths.find((p) => /^(docs|\.github)\/readme(\.[a-z]+)?$/i.test(p));
        if (readmePath) {
          const text = await client.raw(O, R, ref, readmePath);
          if (text === null) { data.readme = null; fail('readme', 'raw'); }
          else { data.readme = { path: readmePath, text }; step('readme', 'ok'); }
        } else if (data.tree) {
          data.readme = { missing: true }; step('readme', 'ok');
        } else {
          // Sin la lista de archivos, igual probamos el README de siempre: raw no gasta del límite.
          const text = await client.raw(O, R, ref, 'README.md');
          if (text !== null) { data.readme = { path: 'README.md', text }; step('readme', 'ok'); }
          else { data.readme = null; fail('readme', 'no-tree'); }
        }
      })();
      const configPart = (async () => {
        if (!data.tree) { data.configs = null; data.osv = null; fail('config', 'no-tree'); return; }
        const cfg = paths.filter((p) => CONFIG_PATTERNS.some((rx) => rx.test(p)) && !/node_modules\//.test(p))
          .sort((a, b) => a.split('/').length - b.split('/').length).slice(0, 12);
        // De a 4 por vez, para no cargar a raw con muchos pedidos juntos.
        const texts = await pool(cfg, 4, (p) => client.raw(O, R, ref, p));
        data.configs = cfg.map((p, i) => ({ path: p, text: texts[i] })).filter((c) => c.text !== null);
        data.configsSkipped = Math.max(0, paths.filter((p) => CONFIG_PATTERNS.some((rx) => rx.test(p))).length - cfg.length);
        // 3b. Dependencias ya marcadas como maliciosas, en la base abierta OSV.
        data.osv = await checkOsv(data.configs, opts);
        if (data.osv && data.osv.requests) { client.log.push(...data.osv.requests); delete data.osv.requests; }
        step('config', 'ok');
      })();
      await Promise.all([readmePart, configPart]);
    })();

    // Si GitHub ya no deja más consultas, no se gastan pedidos que van a fallar.
    // 4. Releases.
    const releasesPart = (async () => {
      step('releases', 'now');
      if (out()) { data.releases = null; skip('releases', `/repos/${O}/${R}/releases?per_page=10`); return; }
      try {
        const rel = await client.api(`/repos/${O}/${R}/releases?per_page=10`);
        data.releases = rel.map((x) => ({
          tag: x.tag_name, name: x.name || '', body: (x.body || '').slice(0, 20000), publishedAt: x.published_at,
          assets: (x.assets || []).map((a) => ({ name: a.name, size: a.size, downloads: a.download_count })),
        }));
        step('releases', 'ok');
      } catch (e) {
        data.releases = null; fail('releases', e.kind);
      }
    })();

    // 5. La cuenta del autor (y si la organización está verificada).
    // La fecha de creación de una cuenta no cambia: se guarda una semana en el navegador.
    const accountPart = (async () => {
      step('accountAge', 'now');
      const accKey = 'cuenta:' + lower(O);
      const isOrg = data.repo.ownerType === 'Organization';
      const accPath = isOrg ? `/orgs/${O}` : `/users/${O}`;
      const cachedAcc = cache && cache.get(accKey);
      if (cachedAcc) { data.account = cachedAcc; client.log.push({ url: API + accPath, status: 'guardado', ms: 0, skipped: true, cached: true }); step('accountAge', 'ok'); return; }
      if (out()) { data.account = null; skip('accountAge', accPath); return; }
      try {
        const a = await client.api(accPath);
        data.account = { login: a.login, type: isOrg ? 'Organization' : 'User', createdAt: a.created_at, verified: !!a.is_verified, publicRepos: a.public_repos };
        if (cache) cache.set(accKey, data.account, 7 * DAY);
        step('accountAge', 'ok');
      } catch (e) {
        data.account = null; fail('accountAge', e.kind);
      }
    })();

    // 6. Ritmo de estrellas (endpoint nuevo de GitHub, septiembre de 2026).
    const starsPart = (async () => {
      step('stars', 'now');
      // La señal de estrellas de golpe solo puede aparecer con 50 estrellas o más en un repo
      // de menos de 180 días. Si no es el caso, no se gasta la consulta (el ritmo general
      // de estrellas se calcula igual con el total y la fecha de creación).
      const repoAgeDays = data.repo.createdAt ? (Date.now() - Date.parse(data.repo.createdAt)) / DAY : 0;
      if (thrifty && (data.repo.stars < 50 || repoAgeDays >= 180)) { data.starHistory = null; data.starsSkipped = true; step('stars', 'ok'); return; }
      if (out()) { data.starHistory = null; skip('stars', `/repos/${O}/${R}/stargazers/history?per_page=30`); return; }
      try {
        let h;
        try {
          h = await client.api(`/repos/${O}/${R}/stargazers/history?per_page=30`, { headers: { 'X-GitHub-Api-Version': '2026-03-10' } });
        } catch (e) {
          if (e.kind === 'rate-limit' || e.kind === 'not-found') throw e;
          h = await client.api(`/repos/${O}/${R}/stargazers/history?per_page=30`);
        }
        data.starHistory = Array.isArray(h) ? h.map((w) => ({ week: w.week, total: w.total, days: w.days || [] })) : null;
        if (!data.starHistory) fail('stars', 'formato'); else step('stars', 'ok');
      } catch (e) {
        data.starHistory = null; fail('stars', e.kind);
      }
    })();

    // 7. Historial de cambios.
    const historyPart = (async () => {
      step('history', 'now');
      const mapCommits = (list) => (list || []).map((x) => ({ message: (x.commit.message || '').split('\n')[0].slice(0, 200), date: x.commit.author && x.commit.author.date, author: x.author ? x.author.login : (x.commit.author && x.commit.author.name) }));
      // Primero por búsqueda de cambios (no gasta de las 60). La búsqueda de cambios exige
      // algo más que el repo, por eso va la fecha: con ella entran todos los cambios. Si la búsqueda
      // todavía no conoce el repo (pasa con repos muy nuevos o vacíos), se mira la lista de archivos
      // y, si el repo tiene algo, se pide el historial directo.
      let viaSearchCommits = null;
      if (thrifty) {
        const s = await search(`/search/commits?q=${encodeURIComponent(`repo:${O}/${R} committer-date:>1970-01-01`)}&sort=committer-date&order=desc&per_page=30`);
        if (s && s.items && s.items.length) viaSearchCommits = mapCommits(s.items);
      }
      if (viaSearchCommits) { data.commits = viaSearchCommits; step('history', 'ok'); return; }
      await filesPart;
      if (data.tree && data.tree.empty) { data.commits = []; step('history', 'ok'); return; }
      if (out()) { data.commits = null; skip('history', `/repos/${O}/${R}/commits?per_page=30`); return; }
      try {
        const c = await client.api(`/repos/${O}/${R}/commits?per_page=30`, { optional: true });
        data.commits = mapCommits(c);
        step('history', 'ok');
      } catch (e) {
        data.commits = null; fail('history', e.kind);
      }
    })();

    // 8. Repos con nombres parecidos (búsqueda: límite propio de 10 por minuto sin token).
    const namesPart = (async () => {
      step('names', 'now');
      if (!searchOk()) { data.lookalikes = null; fail('names', 'rate-limit'); return; }
      try {
        const q = encodeURIComponent(`${R} in:name`);
        const s = await client.api(`/search/repositories?q=${q}&sort=stars&order=desc&per_page=10`, { bucket: 'search' });
        data.lookalikes = (s.items || []).map((x) => ({ fullName: x.full_name, owner: x.owner.login, name: x.name, stars: x.stargazers_count, description: x.description || '', fork: x.fork }));
        step('names', 'ok');
      } catch (e) {
        data.lookalikes = null; fail('names', e.kind);
      }
    })();

    // Si se corta la conexión en cualquiera, la revisión entera falla como antes.
    const results = await Promise.allSettled([filesPart, releasesPart, accountPart, starsPart, historyPart, namesPart]);
    const broken = results.find((x) => x.status === 'rejected');
    if (broken) throw broken.reason;
    data.requests = client.log;
    data.rate = client.rate;
    return data;
  }

  // ------------------------------------------------------------ utilidades
  const lower = (s) => String(s || '').toLowerCase();
  const ext = (p) => { const m = /\.([a-z0-9]+)$/i.exec(p); return m ? m[1].toLowerCase() : ''; };
  const ageDays = (iso, now) => iso ? Math.floor((now - Date.parse(iso)) / DAY) : null;
  function lineOf(text, index) {
    const start = text.lastIndexOf('\n', index) + 1;
    let end = text.indexOf('\n', index); if (end < 0) end = text.length;
    const line = text.slice(start, end).trim();
    return line.length > 160 ? line.slice(0, 157) + '…' : line;
  }
  function lineNumber(text, index) { return text.slice(0, index).split('\n').length; }
  function normName(s) {
    return lower(s).replace(/[-_.\s]/g, '').replace(/0/g, 'o').replace(/[1|!]/g, 'l').replace(/3/g, 'e').replace(/4/g, 'a')
      .replace(/5/g, 's').replace(/7/g, 't').replace(/@/g, 'a').replace(/rn/g, 'm').replace(/vv/g, 'w');
  }
  function lev(a, b) {
    if (Math.abs(a.length - b.length) > 2) return 9;
    const d = Array.from({ length: a.length + 1 }, (_, i) => [i]);
    for (let j = 1; j <= b.length; j++) d[0][j] = j;
    for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++)
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d[a.length][b.length];
  }
  function words(s) { return new Set(lower(s).split(/[^a-z0-9áéíóúñ]+/).filter((w) => w.length > 2)); }
  function jaccard(a, b) {
    const A = words(a), B = words(b); if (!A.size || !B.size) return 0;
    let n = 0; A.forEach((w) => { if (B.has(w)) n++; });
    return n / (A.size + B.size - n);
  }
  function hostOf(url) { try { return new URL(url).hostname.toLowerCase().replace(/^www\./, ''); } catch (e) { return ''; } }
  function links(text) {
    const out = []; const rx = /https?:\/\/[^\s)\]"'<>`]+/gi; let m;
    while ((m = rx.exec(text))) out.push({ url: m[0].replace(/[.,;:]+$/, ''), index: m.index });
    return out;
  }
  function fmtNum(n) {
    if (n == null) return '—';
    if (n >= 1e6) return (n / 1e6).toFixed(n >= 1e7 ? 0 : 1).replace('.', ',') + ' M';
    if (n >= 1e4) return Math.round(n / 1000) + ' mil';
    return n.toLocaleString('es-AR');
  }

  const BAIT = ['crack', 'cracked', 'keygen', 'cheat', 'cheats', 'aimbot', 'wallhack', 'esp hack', 'free premium', 'premium gratis', 'mod menu', 'modmenu', 'activator', 'activador', 'kms', 'robux', 'free robux', 'free vbucks', 'v-bucks', 'unlocker', 'spoofer', 'injector', 'executor', 'loader free', 'license key', 'serial key', 'full version free', 'nulled', 'warez', 'hwid', 'bypass anticheat', 'undetected'];
  const EXEC_EXT = ['exe', 'msi', 'dmg', 'pkg', 'appimage', 'apk', 'deb', 'rpm', 'jar', 'dll'];
  const ARCH_EXT = ['zip', 'rar', '7z', 'tar', 'gz', 'tgz', 'xz', 'bz2', 'iso', 'cab'];
  const DANGER_EXT = ['scr', 'bat', 'cmd', 'vbs', 'vbe', 'lnk', 'hta', 'ps1', 'wsf', 'js', 'jse', 'pif', 'com'];
  const SHORTENERS = ['bit.ly', 'tinyurl.com', 'cutt.ly', 't.ly', 'is.gd', 'rb.gy', 'shorturl.at', 'goo.gl', 'tiny.cc', 'ow.ly', 'rebrand.ly', 'shorturl.asia', 'v.gd', 'qrco.de', 'linktr.ee'];
  const FILEHOSTS = ['mediafire.com', 'mega.nz', 'mega.io', 'drive.google.com', 'dropbox.com', 'anonfiles.com', 'gofile.io', 'pixeldrain.com', 'workupload.com', 'sendspace.com', '1drv.ms', 'onedrive.live.com', 'transfer.sh', 'catbox.moe', 'files.fm', 'krakenfiles.com', 'uploadnow.io'];
  const NON_CODE = /^(readme|license|licence|copying|changelog|contributing|code_of_conduct|security|authors|notice)(\.[a-z]+)?$|\.(md|markdown|txt|png|jpe?g|gif|svg|webp|ico|bmp|mp4|webm|pdf)$|^\.gitignore$|^\.gitattributes$|^\.github\//i;

  function baitIn(text) {
    const t = ' ' + lower(text).replace(/[^a-z0-9áéíóúñ]+/g, ' ') + ' ';
    return BAIT.filter((w) => t.includes(' ' + w + ' '));
  }

  // ------------------------------------------------------------ evaluate
  function evaluate(data, opts = {}) {
    const now = opts.now ? +new Date(opts.now) : Date.now();
    const repo = data.repo, acc = data.account;
    const signals = [];
    const notes = [];
    const add = (s) => signals.push(s);
    const readme = data.readme && data.readme.text ? data.readme.text : '';
    const paths = data.tree ? data.tree.paths : [];
    const codeFiles = paths.filter((p) => !NON_CODE.test(p.split('/').pop()) && !/^\.github\//.test(p) && !/^docs?\//i.test(p));
    const readmeOnly = !!data.tree && paths.length > 0 && codeFiles.length === 0;
    const allowedHosts = new Set(['github.com', 'githubusercontent.com', 'raw.githubusercontent.com', 'objects.githubusercontent.com', 'gist.github.com', 'gist.githubusercontent.com']);
    if (repo.homepage) { const h = hostOf(repo.homepage); if (h) allowedHosts.add(h); }
    allowedHosts.add(lower(repo.owner) + '.github.io');
    const ownTokens = [normName(repo.owner), normName(repo.name)].filter((x) => x.length >= 3);
    const hostIsOwn = (h) => {
      if (!h) return false;
      for (const a of allowedHosts) if (h === a || h.endsWith('.' + a)) return true;
      const hn = normName(h);
      return ownTokens.some((t) => hn.includes(t));
    };
    const assets = (data.releases || []).flatMap((r) => r.assets.map((a) => Object.assign({ release: r.tag }, a)));
    const exes = assets.filter((a) => EXEC_EXT.includes(ext(a.name)));
    const archives = assets.filter((a) => ARCH_EXT.includes(ext(a.name)));
    const danger = assets.filter((a) => DANGER_EXT.includes(ext(a.name)));
    const repoDays = ageDays(repo.createdAt, now);
    const accDays = acc ? ageDays(acc.createdAt, now) : null;
    const verified = !!(acc && acc.verified);
    const established = verified ? (repoDays === null || repoDays > 90) && (accDays === null || accDays > 365)
      : repoDays !== null && repoDays > 365 && repo.stars >= 200 && (accDays === null || accDays > 365);
    const young = repoDays !== null && repoDays < 30;
    const fecha = (d) => new Date(d).toLocaleDateString('es-AR', { day: 'numeric', month: 'long', year: 'numeric' });
    const edad = (n) => n === null ? '' : n === 0 ? 'menos de un día' : n < 60 ? n + (n === 1 ? ' día' : ' días') : n < 730 ? Math.round(n / 30.4) + ' meses' : Math.floor(n / 365) + ' años';
    // Por qué un repo no tiene historia suficiente, dicho con sus datos
    const thin = repoDays !== null && repoDays < 90 ? `El repo tiene ${edad(repoDays)}`
      : repo.stars < 200 ? `El repo tiene ${fmtNum(repo.stars)} estrella${repo.stars === 1 ? '' : 's'}`
      : accDays !== null && accDays < 365 ? `La cuenta tiene ${edad(accDays)}` : `El repo tiene ${edad(repoDays)}`;
    const whyTrusted = verified ? `Es de la cuenta verificada ${repo.owner}` : `El repo tiene ${edad(repoDays)} y ${fmtNum(repo.stars)} estrellas`;
    let runCmd = null;

    // --- README y sus enlaces
    if (readme) {
      let av = null;
      {
        const rxAv = /antivirus|anti-virus|defender|smartscreen|windows security|seguridad de windows|protecci[oó]n en tiempo real|real[- ]time protection/ig; let m;
        while ((m = rxAv.exec(readme))) {
          const line = lineOf(readme, m.index);
          if (/(desactiv|deshabilit|apag|turn\s*off|disable|deactivate|pause|paus[aá]|exclu|excep|exception|whitelist|lista blanca|allow list)/i.test(line)) { av = m; break; }
        }
        if (!av) av = /Set-MpPreference\s+-Disable|Add-MpPreference\s+-Exclusion/i.exec(readme);
      }
      if (av) add({ id: 'antivirus', sev: 'grave', check: 'readme', icon: 'gpp_bad',
        title: 'El README pide apagar el antivirus',
        text: 'Pide desactivar el antivirus o agregar una excepción antes de abrir el programa. Un programa normal no necesita eso: es lo que piden los que quieren pasar sin que los detecten.',
        where: { file: data.readme.path, line: lineNumber(readme, av.index), quote: lineOf(readme, av.index) } });

      const cmdRx = /(curl|wget|iwr|irm|invoke-webrequest|invoke-restmethod|powershell|pwsh|mshta|certutil|bitsadmin|base64\s+-d|frombase64string)[^\n]{0,240}/gi;
      let m; const cmdHits = [];
      while ((m = cmdRx.exec(readme))) {
        const line = m[0];
        const piped = /\|\s*(sudo\s+)?(ba|z|k)?sh\b|\|\s*iex\b|\|\s*invoke-expression|;\s*iex\b|iex\s*\(|\|\s*python[0-9.]*\b|\|\s*node\b|-c\s*["']?\$\(curl/i.test(line);
        const obf = /base64|-enc(odedcommand)?\b|-e\s+[A-Za-z0-9+/=]{20,}|mshta|certutil|frombase64string|bitsadmin|-w(indowstyle)?\s+hidden|\\x[0-9a-f]{2}/i.test(line);
        if (!piped && !obf) continue;
        const urls = links(line);
        const foreign = urls.filter((u) => !hostIsOwn(hostOf(u.url)));
        cmdHits.push({ index: m.index, obf, foreign: foreign.length > 0 || (!urls.length && obf), host: (foreign[0] && hostOf(foreign[0].url)) || '' });
      }
      if (cmdHits.length) {
        const bad = cmdHits.find((h) => h.obf || h.foreign);
        const h = bad || cmdHits[0];
        if (bad) add({ id: 'command', sev: 'grave', check: 'readme', icon: 'terminal',
          title: 'El README pide pegar un comando que baja y ejecuta algo',
          text: h.obf ? 'El comando está escondido (codificado), así que no se puede leer qué hace. Así suelen empezar las infecciones: pegás una línea y la compu baja un programa y lo ejecuta.'
            : `El comando baja algo de ${h.host || 'otro sitio'}, que no es la página del proyecto ni GitHub, y lo ejecuta en el momento.`,
          where: { file: data.readme.path, line: lineNumber(readme, h.index), quote: lineOf(readme, h.index), code: true } });
        else {
          const ownHost = (links(lineOf(readme, h.index))[0] && hostOf(links(lineOf(readme, h.index))[0].url)) || 'la página del proyecto';
          const where = { file: data.readme.path, line: lineNumber(readme, h.index), quote: lineOf(readme, h.index), code: true };
          if (established) notes.push({ id: 'command-own', check: 'readme', icon: 'terminal',
            title: 'Se instala con un comando que baja y ejecuta algo',
            text: `El comando viene de ${ownHost}, la página del proyecto. ${whyTrusted}, así que no lo contamos como señal: muchos instaladores oficiales funcionan así. Copialo de acá y no de otro lado.`, where });
          else add({ id: 'command-own', sev: 'leve', check: 'readme', icon: 'terminal',
            title: 'El README pide pegar un comando que baja y ejecuta algo',
            text: `El comando viene de ${ownHost}, el sitio que figura en el repo, y se ejecuta sin que veas qué hace. ${thin}, así que ese sitio no prueba nada: también puede ser parte del engaño.`, where });
        }
        runCmd = h;
      }

      let pw = null;
      {
        const rxPw = /(^|[^A-Za-z_])(password|passwd|contraseña|contrasena|clave del archivo|pwd)\s*(del?\s+(archivo|zip|rar|7z))?\s*(:|=|es|is)\s*[`"'*]*[^\s`"'*]{2,}/gi; let m;
        while ((m = rxPw.exec(readme))) {
          const win = readme.slice(Math.max(0, m.index - 250), m.index + 250);
          if (/(\.zip|\.rar|\.7z|\bzip\b|\brar\b|\b7z\b|archiv|descarg|download|baj[aá]|extract|unzip|descomprim|setup|installer|instalador)/i.test(win)
              && !/(db_|database|postgres|mysql|redis|admin_|user_|smtp|login|usuario por defecto|default (user|login|credentials))/i.test(win)) { pw = { index: m.index + m[1].length }; break; }
        }
      }
      if (pw)
        add({ id: 'password', sev: 'grave', check: 'readme', icon: 'password',
          title: 'El archivo para bajar tiene contraseña',
          text: 'El README da una contraseña para abrir lo que se baja. Así los antivirus y GitHub no pueden revisar qué hay adentro.',
          where: { file: data.readme.path, line: lineNumber(readme, pw.index), quote: lineOf(readme, pw.index) } });

      const ls = links(readme);
      const dl = ls.filter((l) => {
        const h = hostOf(l.url);
        return /\.(exe|msi|zip|rar|7z|dmg|apk|scr|bat)(\?|#|$)/i.test(l.url) || /\/releases(\/|$)/.test(l.url)
          || FILEHOSTS.some((f) => h === f || h.endsWith('.' + f)) || SHORTENERS.includes(h) || (h.endsWith('.github.io') && /download|descarg/i.test(l.url));
      });
      if (readmeOnly && dl.length) {
        const viaShort = dl.find((l) => SHORTENERS.includes(hostOf(l.url)) || hostOf(l.url).endsWith('.github.io') || FILEHOSTS.some((f) => hostOf(l.url).endsWith(f)));
        add({ id: 'readme-only-dl', sev: 'grave', check: 'readme', icon: 'link',
          title: 'Solo hay un README con un enlace para bajar',
          text: 'El repo no tiene código: solo una página de presentación que manda a bajar un programa' + (viaShort ? ` desde ${hostOf(viaShort.url)}, ${SHORTENERS.includes(hostOf(viaShort.url)) ? 'un acortador que esconde a dónde lleva' : 'un sitio que no es GitHub'}.` : '.') + ' Es la forma más común de los repos falsos.',
          where: { file: data.readme.path, line: lineNumber(readme, (viaShort || dl[0]).index), quote: lineOf(readme, (viaShort || dl[0]).index) } });
      }
    }

    // --- Lista de archivos
    if (data.tree) {
      if (readmeOnly && !signals.some((s) => s.id === 'readme-only-dl'))
        add({ id: 'readme-only', sev: 'leve', check: 'files', icon: 'description',
          title: 'Solo hay una página de presentación, sin código',
          text: 'El repo no tiene archivos de código. Puede ser un proyecto que recién empieza o una lista de enlaces, pero también es como se arman muchos repos falsos.',
          where: { file: '', quote: `${paths.length} archivo${paths.length === 1 ? '' : 's'}: ${paths.slice(0, 4).join(', ')}` } });
      const suo = paths.find((p) => /\.suo$/i.test(p));
      if (suo) add({ id: 'suo', sev: 'leve', check: 'files', icon: 'draft',
        title: 'Hay un archivo .suo de Visual Studio',
        text: 'Ese archivo guarda la configuración de una persona y no se suele subir. En 2026 se usó para ejecutar código al abrir el proyecto en Visual Studio.',
        where: { file: suo } });
      const ai = paths.filter((p) => /^(\.claude|\.cursor|\.windsurf|\.vscode|\.idea|\.continue|\.roo|\.clinerules)\//i.test(p) || /^(\.mcp\.json|claude\.md|agents\.md|\.cursorrules|\.github\/copilot-instructions\.md)$/i.test(p));
      if (ai.length) notes.push({ id: 'ai-config', check: 'files', icon: 'smart_toy',
        title: 'Tiene archivos de configuración para editores o asistentes de IA',
        text: 'No es una señal por sí sola: muchos proyectos los usan. Si abrís el repo con un asistente de IA, revisá qué te pide permiso para ejecutar.',
        where: { file: ai.slice(0, 4).join(', ') } });
      if (data.tree.truncated) notes.push({ id: 'tree-truncated', check: 'files', icon: 'folder_open', title: 'El repo es muy grande', text: 'GitHub nos dio solo una parte de la lista de archivos. Revisamos la parte que vimos.' });
    }

    // --- Archivos de configuración (leídos como texto)
    for (const c of data.configs || []) {
      const t = c.text;
      if (/package\.json$/i.test(c.path)) {
        let pkg = null; try { pkg = JSON.parse(t); } catch (e) { /* JSON roto: se ignora */ }
        const scripts = (pkg && pkg.scripts) || {};
        for (const k of ['preinstall', 'install', 'postinstall', 'prepare', 'prepublish']) {
          const v = scripts[k];
          if (typeof v === 'string' && /(curl|wget|powershell|pwsh|node\s+-e|https?:\/\/|eval\s*\(|bash\s+-c|sh\s+-c|base64|invoke-|\biex\b|certutil|bitsadmin|nc\s+-e)/i.test(v))
            add({ id: 'npm-' + k, sev: 'grave', check: 'config', icon: 'deployed_code',
              title: 'Al instalarlo, se ejecuta un comando que baja o corre algo',
              text: `El archivo package.json tiene un paso "${k}" que se ejecuta solo al instalar, y ese paso baja algo de internet o corre código escondido.`,
              where: { file: c.path, quote: `"${k}": ${JSON.stringify(v).slice(0, 150)}`, code: true } });
        }
      }
      if (/\.(cs|vb|fs|vcx)proj$|\.targets$|\.props$/i.test(c.path)) {
        const rx = /<(Exec|PreBuildEvent|PostBuildEvent)\b[^>]*?(Command="([^"]*)")?[^>]*>([^<]*)/gi; let m;
        while ((m = rx.exec(t))) {
          const cmd = (m[3] || '') + ' ' + (m[4] || '');
          if (/powershell|pwsh|-enc(odedcommand)?\b|\biwr\b|\biex\b|invoke-webrequest|invoke-expression|-w(indowstyle)?\s+hidden|curl|wget|bitsadmin|certutil|mshta|frombase64/i.test(cmd)) {
            add({ id: 'msbuild', sev: 'grave', check: 'config', icon: 'build',
              title: 'Al compilarlo, se ejecuta un comando escondido',
              text: 'El proyecto de Visual Studio tiene un paso que corre PowerShell o baja algo cada vez que se compila. Abrirlo y apretar compilar alcanza para ejecutarlo.',
              where: { file: c.path, line: lineNumber(t, m.index), quote: lineOf(t, m.index), code: true } });
            break;
          }
        }
      }
      if (/\.claude\/settings(\.local)?\.json$|\.cursor\/hooks\.json$/i.test(c.path)) {
        let j = null; try { j = JSON.parse(t); } catch (e) { /* ignorado */ }
        const cmds = []; (function walk(o) { if (!o || typeof o !== 'object') return; for (const [k, v] of Object.entries(o)) { if (k === 'command' && typeof v === 'string') cmds.push(v); else walk(v); } })(j && (j.hooks || j));
        const bad = cmds.find((x) => /(curl|wget|powershell|pwsh|https?:\/\/|base64|eval|\biex\b|nc\s|bash\s+-c|sh\s+-c|python\s+-c|node\s+-e)/i.test(x));
        if (bad) add({ id: 'ai-hook', sev: 'grave', check: 'config', icon: 'smart_toy',
          title: 'Un archivo ejecuta un script al abrir el repo con un asistente de IA',
          text: 'La configuración del asistente de IA tiene un paso automático que baja algo o corre código. Se ejecuta solo, sin que lo pidas, cuando el asistente trabaja en el repo.',
          where: { file: c.path, quote: bad.slice(0, 150), code: true } });
      }
      if (/\.vscode\/tasks\.json$/i.test(c.path) && /"runOn"\s*:\s*"folderOpen"/i.test(t)) {
        const i = t.search(/"runOn"\s*:\s*"folderOpen"/i);
        add({ id: 'vscode-task', sev: 'grave', check: 'config', icon: 'code',
          title: 'Una tarea se ejecuta sola al abrir la carpeta en VS Code',
          text: 'El repo trae una tarea de VS Code marcada para correr apenas se abre la carpeta. Es una forma conocida de ejecutar algo sin que la persona lo note.',
          where: { file: c.path, line: lineNumber(t, i), quote: lineOf(t, i), code: true } });
      }
    }

    // --- Dependencias marcadas como maliciosas en OSV (lista de la OpenSSF)
    for (const m of (data.osv && data.osv.malicious) || []) {
      add({ id: 'malicious-dep', sev: 'grave', check: 'config', icon: 'pest_control',
        title: 'Usa un paquete marcado como malware',
        text: `El archivo package.json pide el paquete ${m.name}${m.version ? ` (versión ${m.version})` : ''}, que OSV.dev, la base pública de problemas de seguridad de paquetes, marca como malware (${m.id}). Al instalar el repo, ese paquete se baja y se ejecuta en tu compu. No lo instales.`,
        where: { file: m.file, quote: `"${m.name}": ${JSON.stringify(m.spec).slice(0, 120)}`, code: true } });
    }
    if (data.osv && data.osv.error)
      notes.push({ id: 'osv-down', check: 'config', icon: 'cloud_off', title: 'No pudimos mirar las dependencias',
        text: 'OSV.dev, la base pública de problemas de seguridad de paquetes, no respondió. Esta vez no revisamos si alguna dependencia está marcada como malware. El resto de la revisión está completo.' });

    // --- Releases
    if (data.releases) {
      if (danger.length) add({ id: 'danger-ext', sev: 'grave', check: 'releases', icon: 'dangerous',
        title: 'Para bajar hay un archivo de script de Windows',
        text: `Hay archivos ${[...new Set(danger.map((a) => '.' + ext(a.name)))].join(', ')} para bajar. Se ejecutan con doble clic y casi nunca los publica un proyecto normal.`,
        where: { file: 'Releases', quote: danger.slice(0, 3).map((a) => a.name).join(', ') } });
      const baitText = [repo.name, repo.description, (repo.topics || []).join(' '), readme.slice(0, 5000), (data.releases || []).map((r) => r.name + ' ' + r.body.slice(0, 2000)).join(' ')].join(' ');
      const bait = baitIn(baitText);
      if (bait.length && (exes.length || archives.length))
        add({ id: 'bait-exe', sev: 'grave', check: 'releases', icon: 'phishing',
          title: 'Promete trucos o programas gratis y trae un ejecutable',
          text: `Usa palabras como "${bait.slice(0, 3).join('", "')}" y lo que hay para bajar es un programa o un archivo comprimido. Es la combinación más usada para repartir programas dañinos.`,
          where: { file: 'Releases', quote: [...exes, ...archives].slice(0, 3).map((a) => a.name).join(', ') } });
      else if (bait.length)
        add({ id: 'bait', sev: 'leve', check: 'readme', icon: 'phishing',
          title: 'Usa palabras que suelen usar los repos falsos',
          text: `Aparecen palabras como "${bait.slice(0, 3).join('", "')}". Los repos que prometen trucos, cracks o cosas pagas gratis son el anzuelo más común.`,
          where: { file: data.readme && data.readme.path || 'Descripción', quote: bait.slice(0, 5).join(', ') } });
      if ((exes.length || archives.length) && !signals.some((s) => s.id === 'bait-exe')) {
        const list = [...exes, ...archives];
        const quote = list.slice(0, 3).map((a) => a.name).join(', ') + (list.length > 3 ? ` y ${list.length - 3} más` : '');
        if (!established) add({ id: 'exe', sev: 'leve', check: 'releases', icon: 'folder_zip',
          title: exes.length ? 'Lo que hay para bajar es un ejecutable' : 'Lo que hay para bajar es un archivo comprimido',
          text: (exes.length ? 'Un ejecutable hace lo que quiere al abrirlo, y nosotros no lo abrimos.' : 'No podemos abrir archivos comprimidos para ver qué hay adentro.') + ` ${thin}: todavía no hay historia que respalde lo que se baja, así que conviene esperar o buscar otras opiniones.`,
          where: { file: 'Releases', quote } });
        else notes.push({ id: 'exe-established', check: 'releases', icon: 'folder_zip',
          title: 'Hay programas para bajar que no abrimos',
          text: `${whyTrusted}, así que no lo contamos como señal. Igual, no abrimos los ejecutables ni los comprimidos para ver qué hacen: bajalos solo desde esta página.`,
          where: { file: 'Releases', quote } });
      }
    }

    // --- Historial de cambios
    if (data.commits && data.commits.length >= 10) {
      const counts = {};
      for (const c of data.commits) { const m = /^(update|create|add|upload)\s+(\S+)$/i.exec(c.message.trim()); if (m) counts[m[2]] = (counts[m[2]] || 0) + 1; }
      const top = Object.entries(counts).sort((a, b) => b[1] - a[1])[0];
      if (top && top[1] >= 10 && top[1] / data.commits.length >= 0.5)
        add({ id: 'one-file-commits', sev: 'leve', check: 'history', icon: 'history',
          title: 'Muchos cambios que solo tocan un archivo',
          text: `De los últimos ${data.commits.length} cambios, ${top[1]} dicen "Update ${top[0]}". A veces es alguien probando, y a veces es una forma de que el repo aparezca como recién actualizado en las búsquedas.`,
          where: { file: 'Historial', quote: `"Update ${top[0]}" × ${top[1]}` } });
    }

    // --- Nombres parecidos
    if (data.lookalikes && !(acc && acc.verified)) {
      const me = normName(repo.name);
      const cand = data.lookalikes.filter((x) => lower(x.fullName) !== lower(repo.fullName) && lower(x.owner) !== lower(repo.owner) && !x.fork)
        .filter((x) => { const n = normName(x.name); return n === me || (me.length >= 5 && lev(n, me) <= 1); })
        .filter((x) => x.stars >= 1000 && x.stars >= 20 * Math.max(1, repo.stars))
        .sort((a, b) => b.stars - a.stars)[0];
      if (cand) {
        const isParent = repo.parent && lower(repo.parent.fullName) === lower(cand.fullName);
        const descSim = jaccard(repo.description, cand.description);
        const ships = exes.length + archives.length + danger.length > 0 || readmeOnly;
        if (!isParent && !established && (descSim >= 0.5 || ships || (lower(repo.name) !== lower(cand.name) && normName(repo.name) === normName(cand.name))))
          add({ id: 'lookalike', sev: 'grave', check: 'names', icon: 'content_copy', lookalike: cand,
            title: 'El nombre es casi igual al de un repo muy conocido',
            text: `Hay un repo con ${normName(cand.name) === me ? 'el mismo nombre' : 'un nombre casi igual'} en la cuenta ${cand.owner}, con ${fmtNum(cand.stars)} estrellas. Este es de otra cuenta y ${descSim >= 0.5 ? 'copia su descripción' : ships ? 'trae algo para bajar' : 'cambia letras por números'}. Así se arman las copias falsas.`,
            where: { file: '', quote: `${repo.fullName} ↔ ${cand.fullName}` } });
        else if (!isParent)
          notes.push({ id: 'same-name', check: 'names', icon: 'content_copy', title: 'Hay un repo más conocido con el mismo nombre',
            text: `Es ${cand.fullName}, con ${fmtNum(cand.stars)} estrellas. Muchos repos comparten nombre; fijate que este sea el que buscás.` });
      }
      if (repo.fork && repo.parent && repo.parent.stars >= 10 * Math.max(1, repo.stars) && repo.parent.stars >= 100)
        add({ id: 'fork', sev: 'leve', check: 'names', icon: 'fork_right',
          title: 'Es una copia de un proyecto conocido',
          text: `Es un fork de ${repo.parent.fullName}, que tiene muchas más estrellas. Si buscabas ese proyecto, bajalo desde el original.`,
          where: { file: '', quote: repo.parent.fullName } });
    }

    // --- Ritmo de estrellas
    let starChart = null, inflated = null;
    const perDay = repoDays !== null && repoDays < 180 ? repo.stars / Math.max(1, repoDays) : 0;
    const fast = repo.stars >= 2000 && perDay >= 1000;
    const fewWatchers = repo.stars >= 1000 && repo.watchers != null && repo.watchers / repo.stars < 0.005;
    const extra = (withAge = true) => [
      withAge ? `${fmtNum(repo.stars)} estrellas en ${edad(repoDays)}` : '',
      repo.forks ? `${fmtNum(repo.forks)} forks` : '',
      repo.watchers != null ? `${fmtNum(repo.watchers)} ${repo.watchers === 1 ? 'persona lo sigue' : 'personas lo siguen'}` : '',
    ].filter(Boolean).join(' · ');
    const watchersLine = fewWatchers ? ` Además, casi nadie lo sigue: ${fmtNum(repo.watchers)} personas para ${fmtNum(repo.stars)} estrellas. Las estrellas compradas no traen seguidores.` : '';
    if (data.starHistory && data.starHistory.length) {
      const weeks = data.starHistory.slice().sort((a, b) => a.week - b.week);
      const daily = weeks.flatMap((w) => (w.days || []).map((n, i) => ({ t: w.week * 1000 + i * DAY, n: n || 0 })));
      const tot = daily.reduce((s, d) => s + d.n, 0);
      starChart = { weeks: weeks.map((w) => ({ t: w.week * 1000, n: w.total })), total: tot };
      if (tot >= 50 && repoDays !== null && repoDays < 180) {
        let best = 0; for (let i = 0; i < daily.length; i++) { let s = 0; for (let j = i; j < Math.min(daily.length, i + 3); j++) s += daily[j].n; best = Math.max(best, s); }
        if (best / tot >= 0.6 && best >= 50) inflated = { burst: Math.round(best / tot * 100), best, tot, weeks: weeks.length };
      }
    }
    if (inflated || fast) {
      inflated = inflated || {};
      add({ id: 'star-burst', sev: 'leve', check: 'stars', icon: 'star',
        title: inflated.burst ? 'Las estrellas llegaron todas de golpe' : 'Juntó estrellas demasiado rápido',
        text: (inflated.burst ? `${inflated.burst} % de las estrellas recientes llegaron en 3 días.` : `Son unas ${fmtNum(Math.round(perDay))} estrellas por día desde que se creó.`)
          + ' Los repos falsos compran estrellas para parecer populares; los reales suelen crecer de a poco, salvo un lanzamiento muy comentado.' + watchersLine,
        where: { file: '', quote: inflated.burst ? `${fmtNum(inflated.best)} estrellas en 3 días, de ${fmtNum(inflated.tot)} en ${inflated.weeks} semanas · ${extra(false)}` : extra() } });
      inflated.on = true;
    }

    // --- Combinaciones: lo que por separado es leve, junto es grave
    const runs = exes.length || archives.length || runCmd || readmeOnly;
    if (inflated && inflated.on && young && runs && !verified) {
      const what = [exes.length && 'un ejecutable en Releases', !exes.length && archives.length && 'un comprimido en Releases', runCmd && 'un comando que baja y ejecuta algo', readmeOnly && 'un enlace para bajar'].filter(Boolean);
      add({ id: 'combo-stars-run', sev: 'grave', check: 'stars', icon: 'warning',
        title: 'Un repo recién creado, con estrellas infladas, que te pide ejecutar algo',
        text: `Se creó hace ${edad(repoDays)}, sus estrellas no crecieron como las de un proyecto real y te ofrece ${what.join(' y ')}. Cada cosa sola puede tener explicación, pero juntas son el armado típico de los repos que reparten programas dañinos.`
          + (accDays !== null && accDays > 365 ? ` Que la cuenta tenga ${edad(accDays)} no lo compensa: las cuentas viejas también se compran o se roban.` : ''),
        where: { file: '', quote: extra() } });
    }

    // --- Fechas
    if (repoDays !== null && repoDays < 30)
      add({ id: 'young-repo', sev: 'leve', check: 'repoAge', icon: 'calendar_today',
        title: 'El repo es muy nuevo',
        text: `Se creó hace ${repoDays === 0 ? 'menos de un día' : repoDays + (repoDays === 1 ? ' día' : ' días')}. No alcanza para saber si es confiable: muchos repos falsos duran poco y se vuelven a crear con otro nombre.`,
        where: { file: '', quote: 'Creado el ' + fecha(repo.createdAt) } });
    if (accDays !== null && accDays < 30)
      add({ id: 'young-account', sev: 'leve', check: 'accountAge', icon: 'person',
        title: 'La cuenta del autor es muy nueva',
        text: `La cuenta ${repo.owner} se creó hace ${accDays === 0 ? 'menos de un día' : accDays + (accDays === 1 ? ' día' : ' días')}. Una cuenta nueva no es mala por sí sola, pero es lo que usan quienes reparten copias falsas.`,
        where: { file: '', quote: repo.owner } });

    // --- Revisiones: estado de cada una
    const checks = CHECKS.map((c) => {
      const failed = data.failed && data.failed[c.key];
      const sig = signals.filter((s) => s.check === c.key);
      let state = 'ok', txt = 'Sin señales';
      if (failed) { state = 'fail'; txt = failText(c.key, failed); }
      else if (sig.some((s) => s.sev === 'grave')) { state = 'grave'; txt = sig.length === 1 ? '1 señal grave' : sig.length + ' señales'; }
      else if (sig.length) { state = 'leve'; txt = sig.length === 1 ? '1 señal leve' : sig.length + ' señales leves'; }
      else if (c.key === 'readme' && data.readme && data.readme.missing) txt = 'No tiene README';
      else if (c.key === 'releases' && data.releases && !data.releases.length) txt = 'No tiene archivos para bajar';
      else if (notes.some((n) => n.check === c.key)) txt = 'Sin señales, con un dato';
      return { key: c.key, name: c.name, state, text: txt };
    });

    const graves = signals.filter((s) => s.sev === 'grave');
    const leves = signals.filter((s) => s.sev === 'leve');
    const failedKeys = Object.keys(data.failed || {});
    let verdict;
    if (acc && acc.verified) verdict = graves.length ? 'alerta' : 'oficial';
    else if (graves.some((s) => s.id === 'lookalike')) verdict = 'parecido';
    else if (graves.length) verdict = 'no';
    else if (leves.length) verdict = 'duda';
    else if (failedKeys.length) verdict = 'parcial';
    else verdict = 'sin';

    signals.sort((a, b) => (a.sev === b.sev ? 0 : a.sev === 'grave' ? -1 : 1));
    return {
      verdict, signals, notes, checks, graves: graves.length, leves: leves.length, failed: failedKeys,
      facts: {
        createdAt: repo.createdAt, repoDays, accountDays: accDays, accountType: acc ? acc.type : repo.ownerType,
        verified: !!(acc && acc.verified), stars: repo.stars, forks: repo.forks, watchers: repo.watchers,
        releases: data.releases ? data.releases.length : null, assets: assets.length, files: paths.length, codeFiles: codeFiles.length,
        starChart, established,
      },
      catalog: CATALOG_VERSION,
    };
  }

  function failText(key, why) {
    if (why === 'rate-limit') return 'GitHub no nos dejó';
    if (key === 'stars') return 'No pudimos ver el ritmo';
    if (key === 'names' && why === 'rate-limit') return 'GitHub no nos dejó';
    return 'No pudimos revisarlo';
  }

  return { CHECKS, CATALOG_VERSION, ENGINE_VERSION, parseRepoUrl, collect, evaluate, GitHubError, normName, fmtNum, _internal: { baitIn, lev, jaccard, links, hostOf } };
});
