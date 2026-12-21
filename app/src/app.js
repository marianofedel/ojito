/* Ojito · interfaz. Usa OjitoEngine (engine.js) y los datos que arma build.py:
 * OJ.marks, OJ.ring, OJ.eye, OJ.demos, OJ.legal. Todo lo que viene de un repo
 * se escribe como texto con esc(): nunca se mete HTML del repo en la página. */
{
const E = window.OjitoEngine;
const OJ = window.OJ;
const $ = (s, r = document) => r.querySelector(s);
const app = $('#app');
const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const ms = (n, extra = '') => `<span class="ms" aria-hidden="true"${extra}>${n}</span>`;
const fmt = E.fmtNum;
// Consultas a la API (de las 60 por hora) por análisis. Lo común son 3: lista de archivos,
// Releases y cuenta del autor; el resto sale de la búsqueda, que tiene su propio cupo.
// Un repo muy nuevo, un fork o uno con muchas estrellas puede gastar hasta 6.
const PER = 3;
const PER_MAX = 6;
/* Revisiones completas hechas desde este navegador: se guardan 24 horas para no
   volver a gastar consultas si se revisa el mismo repo. */
const KEEP = 24 * 3600 * 1000;
const keepKey = (full) => 'ojito:rev:' + full.toLowerCase();
function keepGet(full) {
  try {
    const v = JSON.parse(localStorage.getItem(keepKey(full)) || 'null');
    if (!v || !v.at || Date.now() - v.at > KEEP || v.catalog !== E.CATALOG_VERSION) return null;
    return v;
  } catch (e) { return null; }
}
function keepSet(full, data, r) {
  if (!data || !r || (r.failed && r.failed.length)) return;
  const tree = data.tree && data.tree.paths && data.tree.paths.length > 1500 ? { count: data.tree.paths.length } : data.tree;
  const v = { at: Date.now(), catalog: E.CATALOG_VERSION, r, data: { repo: data.repo, account: data.account, tree, osv: data.osv ? { checked: data.osv.checked, malicious: data.osv.malicious } : null, fetchedAt: data.fetchedAt, requests: data.requests || [], rate: {} } };
  const put = () => localStorage.setItem(keepKey(full), JSON.stringify(v));
  try { put(); } catch (e) {
    // Sin lugar: se borran las revisiones guardadas más viejas y se prueba de nuevo.
    try {
      const old = Object.keys(localStorage).filter((k) => k.startsWith('ojito:rev:'))
        .map((k) => { let at = 0; try { at = JSON.parse(localStorage.getItem(k)).at || 0; } catch (x) {} return [k, at]; })
        .sort((a, b) => a[1] - b[1]);
      old.slice(0, Math.max(1, Math.ceil(old.length / 2))).forEach(([k]) => localStorage.removeItem(k));
      put();
    } catch (x) {}
  }
}
const EMBED = (() => { try { return window.top !== window; } catch (e) { return true; } })();
// Pizarrón (21 dic): tiza sobre verde, mismos nombres que design-system/tokens.css
const COLORS = { red: '#FFB4A8', ink: '#F3F1E7', muted: '#CCD8CF', ochre: '#F6C27A', hi: '#F5D96B' };
const fecha = (iso) => iso ? new Date(iso).toLocaleDateString('es-AR', { day: 'numeric', month: 'long', year: 'numeric' }) : '';
const edad = (days) => days == null ? '' : days < 1 ? 'menos de un día' : days < 60 ? `${days} ${days === 1 ? 'día' : 'días'}` : days < 730 ? `${Math.round(days / 30.4)} meses` : `${Math.floor(days / 365)} años`;
let lastRate = null, lastErr = null, running = 0;
let localRate = null; // modo mixto: consultas que le quedan a esta conexión, aparte de las del servidor
// Versión publicada: el análisis lo hace el servidor de Ojito con su propia cuenta de GitHub.
const MODE = window.OJ_MODE || {};
const SERVER = !!MODE.server && !!window.OjitoAPI;

/* ------------------------------------------------------------ Turnstile (solo en la versión publicada) */
let tsId = null, tsWait = [];
function tsInit() {
  if (!SERVER || tsId !== null || !window.turnstile || !MODE.turnstileKey) return;
  const box = document.getElementById('ts');
  if (!box) return;
  tsId = window.turnstile.render(box, {
    sitekey: MODE.turnstileKey, appearance: 'interaction-only', language: 'es',
    callback: (t) => { const w = tsWait; tsWait = []; w.forEach((f) => f(t)); },
  });
}
window.ojitoTurnstileListo = tsInit;
function turnstileToken() {
  return new Promise((resolve) => {
    tsInit();
    if (tsId === null) return resolve('');
    const t = window.turnstile.getResponse(tsId);
    if (t) return resolve(t);
    tsWait.push(resolve);
    setTimeout(() => { const i = tsWait.indexOf(resolve); if (i >= 0) { tsWait.splice(i, 1); resolve(''); } }, 30000);
  });
}
function turnstileUsed() { try { if (tsId !== null) window.turnstile.reset(tsId); } catch (e) {} }

/* ------------------------------------------------------------ Usar mi GitHub
 * GitHub App sin permisos (deploy/src/worker.js, rutas /api/github/*): el acceso de la
 * persona solo lee lo público, con su propio cupo de GitHub. Queda solo en esta pestaña
 * (sessionStorage) y dura como máximo 8 horas. La aceptación se recuerda en el navegador
 * junto con la versión de Términos y Privacidad: si cambian, se pide de nuevo.
 * En el prototipo y en ojito.html no hay servidor: "Ir a GitHub" simula la cuenta puesta. */
const GH_SES = 'ojito:gh', GH_IDA = 'ojito:gh-ida', GH_ACEPTO = 'ojito:gh-acepto';
const GH_MAX = 8 * 3600 * 1000;
const GH_DEMO = !SERVER;
const GH_LOGO = '<svg class="sinfx ghlogo" width="18" height="18" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>';
// Versión de los textos legales: cambia sola cuando cambian Términos o Privacidad.
const LEGAL_V = (() => { const s = ((OJ.legal.terminos || {}).html || '') + ((OJ.legal.privacidad || {}).html || ''); let h = 5381; for (let i = 0; i < s.length; i++) h = ((h * 33) ^ s.charCodeAt(i)) >>> 0; return h.toString(36) + '.' + s.length.toString(36); })();
const ss = {
  get: (k) => { try { return JSON.parse(sessionStorage.getItem(k) || 'null'); } catch (e) { return null; } },
  set: (k, v) => { try { sessionStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
  del: (k) => { try { sessionStorage.removeItem(k); } catch (e) {} },
};
const num = (n) => Number(n).toLocaleString('es-AR');
let ghAviso = null;   // aviso para la próxima pantalla (no en Analizando)
let ghIntent = '';    // el repo que se estaba por revisar cuando se fue a GitHub
let ghOut = false;    // la cuenta de la persona también llegó al límite en este análisis
let ghTimer = null, limitFull = '', ghLegalBack = false;
function ghAcepto() { try { return localStorage.getItem(GH_ACEPTO) === LEGAL_V; } catch (e) { return false; } }
// La cuenta puesta, si sigue vigente. Si pasaron las 8 horas, se borra y se avisa.
function ghSes() {
  const s = ss.get(GH_SES);
  if (!s || !s.exp) return null;
  if (s.exp <= Date.now()) { ss.del(GH_SES); ghAviso = { k: 'vencio' }; ghHeader(); return null; }
  return s;
}
function ghEnd(k) { ss.del(GH_SES); clearTimeout(ghTimer); if (k) ghAviso = { k }; ghHeader(); }
function ghSaveRate(rate) {
  const s = ss.get(GH_SES); if (!s || !rate || rate.remaining == null) return;
  s.rate = { remaining: rate.remaining, limit: rate.limit, reset: rate.reset }; ss.set(GH_SES, s);
}
// "Te quedan 4.997 consultas hasta las 16:12, unas 1.600 revisiones."
function ghLine(s, short) {
  const r = s && s.rate;
  const pre = short ? 'Te quedan' : 'Con tu cuenta de GitHub te quedan';
  if (!r || r.remaining == null || (r.reset && r.reset < Date.now())) return short ? 'Ojito usa 3 consultas de tu cuenta por revisión.' : 'Revisamos con tu cuenta de GitHub. Ojito usa 3 consultas por revisión.';
  const hasta = r.reset && r.reset > Date.now() ? ` hasta las ${hora(r.reset)}` : '';
  let n = Math.floor(r.remaining / PER);
  if (n === 0) return `A tu cuenta de GitHub ya no le alcanzan las consultas${hasta || ' por esta hora'}.`;
  const unas = n >= 200 ? `unas ${num(Math.floor(n / 100) * 100)} revisiones` : n === 1 ? 'una revisión' : `${n} revisiones`;
  return `${pre} ${num(r.remaining)} ${r.remaining === 1 ? 'consulta' : 'consultas'}${hasta}, ${unas}.`;
}
async function ghRate() {
  const s = ghSes(); if (!s || s.demo || EMBED) return;
  try {
    const res = await fetch('https://api.github.com/rate_limit', { headers: { Accept: 'application/vnd.github+json', Authorization: 'Bearer ' + s.token } });
    if (res.status === 401) { ghEnd('anulado'); return; }
    if (!res.ok) return;
    const c = ((await res.json()).resources || {}).core;
    if (c && typeof c.remaining === 'number') ghSaveRate({ remaining: c.remaining, limit: c.limit, reset: c.reset * 1000 });
    const el = $('#rl'); if (el && el.parentNode.classList.contains('ghrl')) el.textContent = ghLine(ghSes());
  } catch (e) { /* sin conexión: queda el texto general */ }
}
// Cuando se cumplen las 8 horas se borra solo, aunque la pestaña siga abierta.
function ghArm() {
  clearTimeout(ghTimer);
  const s = ss.get(GH_SES); if (!s || !s.exp) return;
  ghTimer = setTimeout(() => { if (ss.get(GH_SES) && !ghSes() && document.body.dataset.pantalla === 'inicio') viewHome(); }, Math.min(Math.max(0, s.exp - Date.now()) + 500, 2 ** 31 - 1));
}
// Encabezado: "Entrar con GitHub" (en celular, "Entrar"); con la cuenta, "Con tu GitHub" y Salir
// (en celular, "Tu GitHub" con un menú que tiene Salir).
function ghHeader() {
  const box = $('#ghh'); if (!box) return;
  const s = ss.get(GH_SES) && ss.get(GH_SES).exp > Date.now();
  box.innerHTML = s
    ? `<span class="ghon" title="Revisás con tu cuenta de GitHub">${GH_LOGO}<span class="lbl">Con tu GitHub</span></span><button class="ghsalir" type="button" data-gh-salir>Salir</button>
       <div class="ghmenu"><button class="ghb ghtu" type="button" id="ghtu" aria-haspopup="true" aria-expanded="false" aria-controls="ghm">${GH_LOGO}<span>Tu GitHub</span>${ms('expand_more')}</button>
       <div class="ghm" id="ghm" hidden><p class="small muted">Revisás con tu cuenta de GitHub.</p><button type="button" data-gh-salir>${ms('logout')}Salir</button></div></div>`
    : `<button class="ghb" type="button" data-gh>${GH_LOGO}<span class="lg">Entrar con GitHub</span><span class="sm">Entrar</span></button>`;
}
function ghStart(repo) {
  ghIntent = repo || (document.body.dataset.pantalla === 'error' ? limitFull : '') || '';
  if (ghAcepto()) return ghGo();
  if (!location.hash) lastView = app.innerHTML;
  location.hash = 'usar-mi-github';
}
const b64url = (u8) => btoa(String.fromCharCode(...u8)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
async function ghGo() {
  if (GH_DEMO) {
    ss.set(GH_SES, { demo: true, exp: Date.now() + GH_MAX, rate: { remaining: 4997, limit: 5000, reset: Date.now() + 3600 * 1000 } });
    ghHeader(); ghArm(); ghAviso = { k: 'listo', demo: true }; running++;
    if (location.hash) { lastView = null; history.pushState(null, '', location.pathname + location.search); }
    return viewHome();
  }
  // PKCE: GitHub solo entrega el acceso a quien tenga el verificador, que nunca sale de esta pestaña.
  const state = b64url(crypto.getRandomValues(new Uint8Array(24)));
  const verifier = b64url(crypto.getRandomValues(new Uint8Array(48)));
  const challenge = b64url(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(verifier))));
  ss.set(GH_IDA, { state, verifier, repo: ghIntent, at: Date.now() });
  location.assign(`/api/github/entrar?state=${state}&challenge=${challenge}`);
}
// Vuelta de GitHub: la dirección trae ?code&state (o ?error&state). Se limpia enseguida.
function ghFromUrl() {
  const q = new URLSearchParams(location.search);
  if (!q.has('state') || !(q.has('code') || q.has('error'))) return false;
  try { history.replaceState(null, '', location.pathname + location.hash); } catch (e) {}
  ghVuelta(q);
  return true;
}
async function ghVuelta(q) {
  const ida = ss.get(GH_IDA); ss.del(GH_IDA);
  const repo = (ida && ida.repo) || '';
  if (!ida || q.get('state') !== ida.state || Date.now() - ida.at > 15 * 60 * 1000) { ghAviso = { k: 'fallo' }; return viewHome(); }
  if (q.get('error') === 'access_denied') { ghAviso = { k: 'no', repo }; return viewHome(); }
  if (!q.get('code')) { ghAviso = { k: 'fallo', repo }; return viewHome(); }
  setBoard(1, 'entrando');
  show(`<div class="wrap"><p class="lead" role="status">Entrando con tu cuenta de GitHub…</p></div>`, 'Entrando con tu GitHub');
  let out = null;
  try {
    const res = await fetch('/api/github/token', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ code: q.get('code'), verifier: ida.verifier }) });
    if (res.ok) out = await res.json();
  } catch (e) {}
  if (!out || typeof out.token !== 'string') { ghAviso = { k: 'fallo', repo }; return viewHome(); }
  ss.set(GH_SES, { token: out.token, exp: Date.now() + Math.min((+out.expiresIn || 28800) * 1000, GH_MAX), rate: null });
  ghHeader(); ghArm();
  await ghRate();
  ghAviso = { k: 'listo' };
  if (repo) return analyze(repo);
  viewHome();
}
function ghSalir() {
  const s = ss.get(GH_SES);
  ghEnd('salir');
  // Le pedimos a GitHub que anule el acceso. Si no responde, igual vence solo a las 8 horas.
  if (s && s.token && SERVER) fetch('/api/github/salir', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ token: s.token }), keepalive: true }).catch(() => {});
  running++;
  if (location.hash) { lastView = null; history.pushState(null, '', SERVER ? '/' : location.pathname + location.search); }
  viewHome();
}
function ghAvisoHtml(a) {
  const s = ss.get(GH_SES);
  const ip = localRate || lastRate;
  const ipHora = ip && ip.remaining != null && ip.remaining < PER && ip.reset > Date.now() ? hora(ip.reset) : '';
  const btn = (attrs, label, sec, icon) => `<button class="btn sm${sec ? ' sec' : ''}" type="button" ${attrs}>${icon ? ms(icon) : ''}${label}</button>`;
  const box = (icon, h, p, btns) => `<div class="wrap ghaviso"><div class="box" role="status">${ms(icon)}<div style="flex:1"><h3>${esc(h)}</h3><p>${esc(p)}</p>${btns ? `<div class="chips" style="margin-top:12px">${btns}</div>` : ''}</div></div></div>`;
  const rep = esc(a.repo || '');
  switch (a.k) {
    case 'listo': return box('check_circle', 'Listo, ahora revisamos con tu cuenta de GitHub', ghLine(s, true) + (a.demo ? ' Es el prototipo: no fuimos a GitHub, así se ve con tu cuenta puesta.' : ''));
    case 'no': return box('block', 'No usamos tu cuenta', `En GitHub elegiste no darle acceso a Ojito. No pasa nada: podés probar de nuevo${ipHora ? ` o volver después de las ${ipHora}` : ''}.`, btn(`data-gh="${rep}"`, 'Volver a intentar', false, 'refresh') + btn('data-home', 'Revisar otro repo', true));
    case 'vencio': return box('timer_off', 'Tu acceso a GitHub venció', 'Pasaron 8 horas desde que entraste con tu cuenta. Para seguir, volvé a usarla: si ya aceptaste, es un solo paso.', btn('data-gh', 'Usar mi cuenta de GitHub', false, 'login'));
    case 'anulado': return box('timer_off', 'Tu acceso a GitHub ya no funciona', 'GitHub dejó de aceptarlo, por ejemplo porque le quitaste el acceso a Ojito desde tu cuenta. Esta revisión la hicimos sin tu cuenta. Para seguir con ella, volvé a usarla.', btn('data-gh', 'Usar mi cuenta de GitHub', false, 'login'));
    case 'salir': return box('logout', 'Saliste de tu cuenta de GitHub', 'Ojito ya no la usa en esta pestaña. Para quitarle el acceso del todo, andá a la configuración de tu cuenta de GitHub, en Aplicaciones.');
    case 'limite': return box('hourglass_empty', 'Tu cuenta también llegó al límite', `Por esta hora ya no quedan consultas en tu cuenta de GitHub. ${renew(s && s.rate && s.rate.reset) || 'Podés volver a probar en menos de una hora.'}`, SERVER ? `<a class="btn sm" href="${esc(a.repo ? '#ya-analizados?q=' + encodeURIComponent(a.repo) : '#ya-analizados')}">${ms('history')}Buscar en Ya analizados</a>` : '');
    case 'fallo': return box('error', 'No pudimos terminar la entrada', 'GitHub no nos devolvió el acceso. Puede ser un corte de un momento. Probá de nuevo en unos minutos.', btn(`data-gh="${rep}"`, 'Volver a intentar', false, 'refresh'));
  }
  return '';
}
// Recuadro de la pantalla de límite, cuando no hay cuenta puesta.
function ghOffer(full) {
  return `<section class="ghofer" aria-labelledby="gho-t"><div class="ghofer-hd">${ms('bolt')}<div><h2 id="gho-t">¿Tenés cuenta de GitHub?</h2><p>Entrá con tu cuenta y seguí ahora. Las revisiones salen de tu propio cupo de GitHub, que alcanza para unas 1.600 por hora. Es gratis.</p></div></div>
    <div class="chips"><button class="btn" type="button" data-gh="${esc(full || '')}">${ms('login')}Usar mi cuenta de GitHub</button><button class="btn ghost" type="button" data-gh-ver="${esc(full || '')}">Ver qué se usa</button></div>
    <p class="small muted">Antes de ir a GitHub te contamos qué usamos de tu cuenta y te pedimos que aceptes los términos.</p></section>`;
}
// Pantalla "Antes de usar tu GitHub".
function viewGhAntes() {
  setBoard(5, 'github-antes');
  const ya = ghAcepto();
  const li = (icon, h, p) => `<li>${ms(icon)}<div><p class="t">${esc(h)}</p><p class="muted">${esc(p)}</p></div></li>`;
  show(`<div class="wrap"><article class="ghantes">
    <div class="ghhd"><a class="back" href="#" data-back>${ms('arrow_back')}Volver</a><h1>Antes de usar tu GitHub</h1><p class="lead">Te contamos qué usamos de tu cuenta y qué no. Se lee en un minuto.</p></div>
    <div class="ghcols"><section class="ghsec ghusa"><h2>Qué usamos</h2><ul>
      ${li('speed', 'Tu cupo de consultas a GitHub', 'GitHub le da a cada cuenta hasta 5.000 consultas por hora. Ojito usa 3 por revisión.')}
      ${li('public', 'Solo para leer lo público', 'Los mismos repos, archivos y Releases que ve cualquiera sin entrar.')}</ul></section>
    <section class="ghsec ghno"><h2>Qué no hacemos</h2><ul>
      ${li('lock', 'No entramos a tus repos privados', 'Ojito no le pide a GitHub ningún permiso, así que no puede verlos ni publicar nada en tu nombre.')}
      ${li('timer', 'No guardamos tu acceso', 'Queda solo en esta pestaña. Se borra al cerrarla, cuando tocás Salir o a las 8 horas.')}
      ${li('history_toggle_off', 'Lo que revises así no va a Ya analizados', 'Como pasa cuando revisamos desde tu navegador.')}</ul></section>
    <div class="box ghinfo">${ms('info')}<div><h3>GitHub te va a mostrar su propia pantalla</h3><p>Ahí dice que Ojito podrá "actuar en tu nombre". Es el texto que GitHub muestra para todas las apps. Como Ojito no pide permisos, solo puede leer lo que ya es público.</p></div></div></div>
    ${ya ? `<div class="box">${ms('task_alt')}<div><h3>Ya aceptaste antes</h3><p>Si ya aceptaste los términos en esta compu y no cambiaron, no te los volvemos a pedir: vas directo a GitHub.</p></div></div>` : ''}
    <form class="ghok" id="gha" novalidate>
      <label class="casilla sinfx"><input type="checkbox" id="ghc"${ya ? ' checked' : ''}><span>Leí y acepto los <a href="#terminos">Términos</a> y la <a href="#privacidad">Política de privacidad</a> de Ojito.</span></label>
      <div class="chips"><button class="btn" type="submit" id="ghgo"${ya ? '' : ' disabled'}>${ms('open_in_new')}Ir a GitHub</button><button class="btn sec" type="button" data-back>Volver</button></div>
      <p class="small muted">Después podés salir desde el encabezado. Para quitarle el acceso a Ojito del todo, está en la configuración de tu cuenta de GitHub, en Aplicaciones.</p>
    </form>
  </article></div>`, 'Antes de usar tu GitHub');
}

/* ------------------------------------------------------------ dibujos */
function mark(kind, label) {
  let t = 0.2, out = '';
  OJ.marks[kind].forEach(([tag, attrs], i) => {
    if (tag === 'path') {
      const dur = i === 0 ? 0.8 : 0.32;
      out += `<path ${attrs.replace('style="', `class="draw" style="animation-delay:${t.toFixed(2)}s;animation-duration:${dur}s;`)}></path>`;
      t += dur + 0.12;
    } else { out += `<circle ${attrs} class="fade" style="animation-delay:${t.toFixed(2)}s"></circle>`; t += 0.18; }
  });
  return { svg: `<svg class="mark" viewBox="0 0 80 80" role="img" aria-label="${esc(label)}">${out}</svg>`, end: t };
}
function ring(n, color, delay) {
  return `<span class="ring"><svg viewBox="0 0 64 64" aria-hidden="true"><path class="draw" ${OJ.ring.d} fill="none" stroke="${color}" stroke-width="3.5" stroke-linecap="round" style="${OJ.ring.style};animation-delay:${delay.toFixed(2)}s;animation-duration:.7s"></path></svg><span>${n}</span></span>`;
}
const TICK = (c = COLORS.ink, anim = true) => `<svg viewBox="14 14 52 52" aria-hidden="true"><path ${anim ? 'class="draw" ' : ''}d="M25 41L36 52L57 26" fill="none" stroke="${c}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" style="--d:48.98px 156.93px;--h:52.48px;--x:-52.48px;animation-duration:.45s"></path></svg>`;
const DASH = (c = COLORS.muted) => `<svg viewBox="14 14 52 52" aria-hidden="true"><path d="M27 40h26" fill="none" stroke="${c}" stroke-width="7" stroke-linecap="round"></path></svg>`;
const NOWRING = `<svg viewBox="0 0 80 80" aria-hidden="true"><path class="loopring" d="M44 9C24 6 9 20 9 39c0 18 14 32 32 32 19 0 31-15 30-33C70 21 57 10 44 9C41 8.6 38 8.1 35 7.7" fill="none" stroke="${COLORS.ink}" stroke-width="7" stroke-linecap="round" style="--d:205.93px 626.78px;--h:209.18px;--x:-209.18px"></path></svg>`;
const BANG = (c) => `<svg viewBox="14 14 52 52" aria-hidden="true"><path d="M40 22v20" fill="none" stroke="${c}" stroke-width="7" stroke-linecap="round"></path><circle cx="40" cy="56" r="4.5" fill="${c}"></circle></svg>`;

/* ------------------------------------------------------------ textos */
function todoFor(r, data) {
  const has = (id) => r.signals.some((x) => x.id === id) || r.notes.some((x) => x.id === id);
  const owner = data && data.repo ? data.repo.owner : '';
  const ships = r.facts && r.facts.assets > 0;
  const report = ['flag', 'Si querés, reportalo en GitHub: en el perfil de la cuenta está la opción Block or report.'];
  const leves = r.leves === 1 ? 'la señal leve' : 'las señales leves';
  return {
    no: [['block', 'No lo bajes y no lo ejecutes.'], has('combo-stars-run') || has('bait-exe')
      ? ['travel_explore', 'Si buscabas ese programa, buscalo por su nombre y bajalo desde el sitio de quien lo hace, no desde este repo.']
      : ['travel_explore', 'Si buscabas un programa, bajalo desde su página oficial.'], report],
    parecido: [['block', 'No lo bajes y no lo ejecutes.'], ['travel_explore', 'Buscá el repo original y analizalo.'], report],
    duda: [['visibility', `Mirá ${leves} y fijate si ${r.leves === 1 ? 'tiene' : 'tienen'} una explicación razonable.`], ['schedule', 'Si no te convence, esperá unos días y volvé a analizarlo.'], ['forum', 'Si conocés a alguien que use este repo, preguntale.']],
    alerta: [['pause_circle', ships ? 'No bajes ni actualices a la versión de hoy hasta saber qué pasó.' : 'Esperá antes de bajarlo o actualizarlo hasta saber qué pasó.'], ['campaign', 'Mirá si la organización avisó algo en su sitio o sus redes.'],
      has('ai-hook') || has('ai-config') ? ['smart_toy', 'Si lo abriste con un asistente de IA, revisá qué ejecutó.'] : ['healing', 'Si ya lo ejecutaste, mirá la guía de qué hacer.']],
    sin: [['check_circle', 'Podés seguir, con el cuidado de siempre.'], ['download', 'Bajalo desde la página del repo, no desde enlaces de otros lados.'], ['update', 'Si el repo cambia mucho, volvé a analizarlo.']],
    oficial: [['check_circle', ships ? 'Podés bajarlo desde Releases, en esta misma página, o desde el sitio oficial del proyecto.' : 'Podés usarlo: es el repo de la propia organización.'],
      ['badge', `Fijate que la cuenta sea exactamente ${owner || 'esta'}: las copias falsas cambian una letra o agregan una palabra.`],
      has('command-own') ? ['terminal', 'Si lo instalás con el comando del README, copialo de acá y no de un video o un mensaje.']
        : ['link_off', 'Si te pasan un enlace para bajarlo, fijate que lleve a esta cuenta.']],
    parcial: [['refresh', (() => { const rs = data && data.rate && data.rate.remaining === 0 && data.rate.reset; const h = rs ? new Date(rs).toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit', hour12: false }) : '';
      return h ? `Volvé a analizarlo después de las ${h}, cuando GitHub renueve las consultas.` : 'Volvé a analizarlo en unos minutos para completar la revisión.'; })()],
      ['visibility', 'Mientras tanto, mirá cuáles revisiones faltan, abajo.'], ['pause_circle', 'Si podés, esperá a tener la revisión completa antes de bajarlo.']],
  }[r.verdict];
}
const hora = (ms) => ms ? new Date(ms).toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit', hour12: false }) : '';
const fechaCorta = (iso) => { if (!iso) return ''; const d = new Date(iso); return d.toLocaleDateString('es-AR', d.getFullYear() === new Date().getFullYear() ? { day: 'numeric', month: 'long' } : { day: 'numeric', month: 'long', year: 'numeric' }); };
// La hora de renovación se escribe siempre igual (guía de voz, Límites de consultas a GitHub).
const renew = (ms) => ms && ms > Date.now() ? `Podés volver a probar después de las ${hora(ms)}.` : '';
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;
function verdictText(r) {
  const g = r.graves, l = r.leves;
  const lista = [g && plural(g, 'señal grave', 'señales graves'), l && plural(l, 'señal leve', 'señales leves')].filter(Boolean).join(' y ');
  return {
    no: ['No conviene bajarlo', `Encontramos ${lista} en este repo.`],
    parecido: ['No conviene bajarlo: parece una copia', 'El nombre imita a un repo muy conocido y la cuenta es otra.'],
    duda: ['Hay dudas, revisalo antes', `Encontramos ${lista}. ${l === 1 ? 'Mirala' : 'Miralas'} antes de bajarlo.`],
    alerta: ['Oficial, pero con algo raro', 'Los repos oficiales también pueden ser atacados. Revisá la señal antes de bajarlo.'],
    sin: ['Sin señales de riesgo', 'Ojito es una ayuda para decidir, no una garantía.'],
    oficial: ['Es el repo oficial', 'Es de la cuenta verificada de la organización que lo publica, y no encontramos señales graves.'],
    parcial: ['No pudimos revisar todo', (() => { const done = r.checks.filter((c) => c.state !== 'fail').length; return done <= 4
      ? `Solo pudimos hacer ${done} de las 9 revisiones. En esas no hay señales de riesgo, pero son muy pocas para sacar una conclusión.`
      : `Hicimos ${done} de las 9 revisiones y en esas no hay señales de riesgo, pero falta una parte.`; })()],
  }[r.verdict];
}
const ERR = {
  'profile': ['Falta el nombre del repo', 'Este enlace lleva a una cuenta. Abrí el repo que querés revisar y copiá el enlace de esa página.'],
  'not-github': ['No pudimos revisar este enlace', 'Ojito solo revisa repos públicos de GitHub. Pegá uno que empiece con github.com.'],
  'other-host': ['No pudimos revisar este enlace', 'Por ahora solo revisamos repos de GitHub.'],
  'not-found': ['No encontramos este repo', 'Puede que el nombre esté mal escrito, que lo hayan borrado o que sea privado. Ojito solo ve repos públicos.'],
  'rate-limit': SERVER
    ? ['Ojito descansa un rato', 'Por esta hora ya no quedan consultas a GitHub, ni desde tu conexión ni desde Ojito. Podés buscar el repo en Ya analizados o volver después de las {hora}.']
    : ['GitHub nos frenó por un rato', 'GitHub deja hacer pocas revisiones por hora desde cada conexión a internet, y desde la tuya ya no quedan.'],
  'turnstile': ['No pudimos confirmar que sos una persona', 'Es un control para que nadie use Ojito de forma automática. Recargá la página y probá de nuevo.'],
  'github-down': ['GitHub no nos está respondiendo', 'Pasa cuando hay muchas consultas a la vez. Probá de nuevo en unos minutos.'],
  'network': ['Parece que no hay conexión', 'Revisá tu wifi o tus datos y probá de nuevo.'],
  'other': ['Algo falló de nuestro lado', 'No es por el repo ni por vos. Probá de nuevo en un rato; si sigue pasando, avisanos.'],
};
const FIELD_ERR = {
  'empty': 'Escribí la cuenta y el repo, como microsoft/vscode, o pegá el enlace del repo.',
  'not-url': 'Esto no parece un repo de GitHub. Escribí la cuenta y el repo, como microsoft/vscode, o pegá el enlace del repo.',
  'not-github': 'Ojito solo revisa repos públicos de GitHub. Escribí la cuenta y el repo, como microsoft/vscode, o pegá el enlace del repo.',
  'not-repo': 'Falta el nombre del repo. Escribilo después de la cuenta, como microsoft/vscode.',
  'profile': 'Eso es una cuenta. Agregá el nombre del repo después de una barra, como microsoft/vscode.',
};

/* ------------------------------------------------------------ piezas */
const EXAMPLES = ['microsoft/vscode', 'sharkdp/bat', 'anthropics/anthropic-sdk-python'];
function rateLine() {
  if (SERVER) return renew(lastRate && lastRate.reset) || 'Podés volver a probar en menos de una hora.';
  if (!lastRate || lastRate.remaining == null || (lastRate.reset && lastRate.reset < Date.now())) return 'GitHub deja hacer unas 20 revisiones por hora desde cada conexión.';
  const n = Math.floor(lastRate.remaining / PER);
  const ren = renew(lastRate.reset) ? ' ' + renew(lastRate.reset) : '';
  if (lastRate.remaining <= 0) return `Desde tu conexión ya no quedan consultas a GitHub.${ren}`;
  if (n === 0) return lastRate.remaining === 1 ? `Desde tu conexión queda 1 consulta a GitHub: no alcanza para una revisión completa.${ren}` : `Desde tu conexión quedan ${lastRate.remaining} consultas a GitHub: no alcanzan para una revisión completa.${ren}`;
  return `Desde tu conexión quedan ${lastRate.remaining} consultas a GitHub: alcanzan para ${n === 1 ? 'una revisión' : n + ' revisiones'}.`;
}
// Modo mixto (sitio publicado): primero las consultas de tu conexión, después el servidor.
function mixLine() {
  if (!localRate || localRate.remaining == null || (localRate.reset && localRate.reset < Date.now())) return 'Primero usamos las consultas a GitHub de tu conexión. Si se terminan, la revisión la hace el servidor de Ojito.';
  const n = Math.floor(localRate.remaining / PER);
  if (n === 0) return 'A tu conexión ya no le alcanzan las consultas a GitHub, así que la revisión la hace el servidor de Ojito.';
  return `Desde tu conexión ${n === 1 ? 'alcanza para 1 revisión más' : `alcanzan para ${n} revisiones más`}. Después las hace el servidor de Ojito.`;
}
function envBox() {
  if (!EMBED) return '';
  return `<div class="box hi">${ms('info')}<div><h3>Acá adentro de Claude, Ojito funciona con ejemplos</h3><p>Claude no deja que esta página se conecte con GitHub. Para revisar repos de verdad, abrí el archivo <b>ojito.html</b> en Chrome. Mientras tanto, mirá cómo responde con estos ejemplos:</p>${demoChips()}</div></div>`;
}
function demoChips() {
  return `<div class="chips" style="margin-top:12px">${OJ.demos.map((d, i) => `<button class="chip" type="button" data-demo="${i}">${ms(d.kind === 'real' ? 'folder_open' : 'science')}${esc(d.full)}</button>`).join('')}</div>`;
}
function exampleBox() {
  return `<div class="box hi">${ms('lightbulb')}<div><h3>Así se ve un enlace que funciona</h3><p style="overflow-wrap:anywhere"><span style="background:rgba(243,241,231,.16);border-radius:4px;padding:0 4px">github.com</span>/nombre-de-la-cuenta/nombre-del-repo</p><p class="small" style="margin-top:4px">Lo encontrás arriba de todo en la página del repo, en la barra del navegador.</p><button class="btn sm sec" type="button" data-try="${EXAMPLES[1]}" style="margin-top:10px">Probar con un ejemplo</button></div></div>`;
}

// La tarjeta de GitHub queda blanca, pegada al pizarrón con dos cintas.
const TAPE = '<span class="sinfx t1" aria-hidden="true"></span><span class="sinfx t2" aria-hidden="true"></span>';
function ghCard(repo, account, tree) { return `<div class="ghw">${TAPE}${ghPaper(repo, account, tree)}</div>`; }
function ghPaper(repo, account, tree) {
  if (!repo) return `<div class="gh" aria-hidden="true"><div class="ghhead"><div style="flex:1"><div class="skel" style="width:60%"></div></div></div><div class="ghbody"><div class="ghfiles" style="padding:12px 16px"><div class="skel"></div><div class="skel" style="width:80%"></div><div class="skel" style="width:70%"></div></div></div></div>`;
  const verified = account && account.verified;
  let files = '';
  if (tree && !tree.paths && tree.count != null) {
    files = `<div class="ghfiles"><div>${ms('history')} ${tree.count ? `${fmt(tree.count)} archivos` : 'Repo vacío'}</div></div>`;
  } else if (tree && tree.paths) {
    const top = new Map();
    for (const p of tree.paths) { const i = p.indexOf('/'); const k = i < 0 ? p : p.slice(0, i); if (!top.has(k)) top.set(k, i >= 0); else if (i >= 0) top.set(k, true); }
    const items = [...top].sort((a, b) => (b[1] - a[1]) || a[0].localeCompare(b[0]));
    const shown = items.slice(0, 7);
    files = `<div class="ghfiles"><div>${ms('history')} ${tree.paths.length ? `${fmt(tree.paths.length)} archivos` : 'Repo vacío'}</div>` +
      shown.map(([n, dir]) => `<div class="${dir ? 'dir' : ''}">${ms(dir ? 'folder' : 'draft')}${esc(n)}</div>`).join('') +
      (items.length > shown.length ? `<div style="background:none;color:var(--oj-ghMuted)">y ${items.length - shown.length} más</div>` : '') + '</div>';
  } else files = `<div class="ghfiles"><div>${ms('history')} Archivos</div><div style="color:var(--oj-ghMuted)">Todavía los estamos mirando…</div></div>`;
  const topics = (repo.topics || []).slice(0, 6).map((t) => `<span>${esc(t)}</span>`).join('');
  return `<div class="gh" role="group" aria-label="El repo en GitHub">
    <div class="ghhead">
      <div class="ghname">${ms('book', ' style="font-size:20px;color:var(--oj-ghMuted)"')}<span>${esc(repo.owner)}</span><span>/</span><b>${esc(repo.name)}</b></div>
      <span class="ghbadge">Public</span>${verified ? '<span class="ghbadge ver">Verified</span>' : ''}${repo.fork ? '<span class="ghbadge">Fork</span>' : ''}${repo.archived ? '<span class="ghbadge">Archived</span>' : ''}
      <div class="ghbtns"><span class="ghbtn">${ms('visibility')}Watch <span class="n">${fmt(repo.watchers || 0)}</span></span><span class="ghbtn">${ms('fork_right')}Fork <span class="n">${fmt(repo.forks || 0)}</span></span><span class="ghbtn">${ms('star')}Star <span class="n">${fmt(repo.stars || 0)}</span></span></div>
    </div>
    <div class="ghbody">${files}
      <div class="ghabout"><h4>About</h4>${repo.description ? `<p>${esc(repo.description)}</p>` : '<p style="color:var(--oj-ghMuted)">Sin descripción.</p>'}
        ${repo.homepage ? `<p style="overflow-wrap:anywhere">${ms('link', ' style="font-size:16px;vertical-align:-3px"')} ${esc(repo.homepage)}</p>` : ''}
        ${topics ? `<div class="ghtopics">${topics}</div>` : ''}
        <div class="meta"><span>${ms('star')}${fmt(repo.stars || 0)} estrellas</span><span>${ms('calendar_today')}Creado el ${esc(fecha(repo.createdAt))}</span>${account && account.createdAt ? `<span>${ms('person')}Cuenta creada el ${esc(fecha(account.createdAt))}</span>` : ''}</div>
      </div>
    </div></div>`;
}

function checkIcon(state) {
  if (state === 'now') return NOWRING;
  if (state === 'ok') return TICK();
  if (state === 'grave') return BANG(COLORS.red);
  if (state === 'leve') return BANG(COLORS.ochre);
  if (state === 'fail') return DASH();
  return '<span class="dot"></span>';
}
const STATE_TXT = { wait: 'En espera', now: 'Revisando', ok: 'Listo', fail: 'No pudimos' };

/* ------------------------------------------------------------ vistas */
// Cada pantalla usa uno de los seis degradés del pizarrón (design-system/tokens.json, boardPorPantalla).
// Los restos borrados del fondo no van en Inicio.
function setBoard(n, pantalla) { document.body.dataset.board = String(n); document.body.dataset.pantalla = pantalla || ''; }
const BOARD_VEREDICTO = { no: 2, parecido: 2, duda: 4, sin: 5, oficial: 3, alerta: 6, parcial: 4 };
const BOARD_ERROR = { 'not-found': 5, 'rate-limit': 6, 'network': 3, 'github-down': 4, 'profile': 4, 'not-github': 4, 'other-host': 4, 'turnstile': 4 };
function show(html, title) {
  let aviso = '';
  if (ghAviso && document.body.dataset.pantalla !== 'analizando') { aviso = ghAvisoHtml(ghAviso); ghAviso = null; }
  app.innerHTML = aviso + html;
  document.title = title ? `${title} · Ojito` : 'Ojito · Antes de bajar un repo, echale un ojito';
  window.scrollTo(0, 0);
  const h = $('h1', app); if (h) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); }
}

// El campo ya muestra "github.com/": si pegan el enlace entero, se saca esa parte
const stripGh = (v) => String(v || '').trim().replace(/^(git\+)?(https?:\/\/)?(www\.)?github\.com\//i, '');
// Campo del repo: lo usan Inicio y las pantallas de error que dejan corregir el enlace.
function urlField(prefill, err, bad, describedBy, side) {
  return `<div class="field">
            <label for="url">Repo de GitHub</label>
            <div class="pillrow${err || bad ? ' bad' : ''}"><div class="pill">${ms('link')}<span class="pre-t" aria-hidden="true">github.com/</span><input class="bare" id="url" name="url" type="text" inputmode="url" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="cuenta/repo" aria-describedby="${describedBy || 'urlhint'}${err ? ' urlerr' : ''}" value="${esc(stripGh(prefill))}"${err || bad ? ' aria-invalid="true"' : ''}></div><button class="btn" type="submit"><span class="lg">Revisar</span><span class="sm">Revisar el repo</span>${ms('arrow_forward')}</button></div>
            <div class="hintrow"><p class="small muted hint" id="urlhint">Escribí la cuenta y el repo, o pegá el enlace entero.</p>${side || ''}</div>
            ${err ? `<p class="err" id="urlerr" role="alert">${ms('error')}<span>${esc(err)}</span></p>` : ''}
          </div>`;
}
function viewHome(prefill = '', err = null) {
  setBoard(1, 'inicio');
  prefill = stripGh(prefill);
  show(`<div class="wrap stack">
    <section class="hero">
      <h1><span class="l1">Antes de bajar un repo,</span> <span class="acento">echale un ojito.</span></h1>
      <p class="lead">Pegá el enlace y te decimos, en palabras simples, si tiene señales de esconder algo dañino.</p>
      <form class="form" id="f" novalidate>
        ${urlField(prefill, err, false, null, `<button class="exlink" type="button" id="exb" aria-expanded="false" aria-controls="exs"><span class="lg">¿No tenés uno a mano? Probá con un ejemplo</span><span class="sm">¿No tenés uno? Probá con un ejemplo</span>${ms('arrow_forward')}</button>`)}
        <div class="chips" id="exs" hidden>${EXAMPLES.map((x) => `<button class="chip" type="button" data-try="${x}">${esc(x)}</button>`).join('')}</div>
      </form>
      <section class="hinfo" aria-label="Cómo revisa Ojito">
        <p class="ticks small"><span>${ms('check')}Gratis y sin crear cuenta</span><span>${ms('check')}Para repos públicos</span></p>
        ${ghSes() ? `<p class="hstat small ghrl">${ms('account_circle')}<span id="rl">${esc(ghLine(ghSes()))}</span></p>` : `<p class="hstat small">${ms('speed')}<span id="rl">${esc(SERVER ? mixLine() : rateLine())}</span></p>`}
      </section>
      ${EMBED ? `<div style="text-align:left;width:100%">${envBox()}</div>` : ''}
      ${err ? `<div style="text-align:left;width:100%">${exampleBox()}</div>` : ''}
      <p class="small legal"><span>Ojito es una ayuda, no una garantía.</span><span>Antes de usarlo, leé los <a href="#terminos">Términos</a> y la <a href="#privacidad">Privacidad</a>.</span></p>
    </section>
  </div>`);
  if (err) $('#url').focus();
}

function viewAnalyzing(full) {
  setBoard(3, 'analizando');
  show(`<div class="wrap anal">
    <div class="stack" style="gap:24px">
      <div class="now"><div class="eye" aria-hidden="true">${OJ.eye.anim}</div><div style="display:flex;flex-direction:column;gap:8px"><h1 style="font-size:var(--oj-text-h2);line-height:1.15">Le estamos echando un ojito</h1><p class="muted">Revisamos el repo sin bajarlo ni ejecutarlo. Tarda unos segundos; podés quedarte en esta página.</p></div></div>
      <div id="gh">${ghCard(null)}</div>
      <p class="small muted" id="slow" role="status"></p>
    </div>
    <div class="stack" style="gap:16px">
      <section class="card"><h2 style="font-size:20px;margin-bottom:8px">Lo que estamos revisando</h2>
        <ul class="checks" id="cl" aria-live="polite">${E.CHECKS.map((c) => `<li data-k="${c.key}"><span class="ic">${checkIcon('wait')}</span><span class="nm">${esc(c.name)}</span><span class="st">En espera</span></li>`).join('')}</ul></section>
      <div class="box dashed">${ms('checklist')}<div><h3>Qué hacer ahora</h3><p class="muted">El veredicto y qué hacer aparecen acá cuando terminemos.</p></div></div>
      <div class="box hi">${ms('lightbulb')}<div><h3>Mientras esperás</h3><p>No hace falta bajar nada ni darnos acceso a tu cuenta. Miramos lo mismo que cualquiera puede ver en GitHub.</p></div></div>
    </div>
  </div>`, 'Revisando ' + full);
}
function setCheck(key, state) {
  const li = app.querySelector(`#cl li[data-k="${key}"]`); if (!li) return;
  li.querySelector('.ic').innerHTML = checkIcon(state);
  li.querySelector('.st').textContent = STATE_TXT[state] || '';
}

let lastResult = null; // para que "Si ya lo ejecutaste" hable del repo que se acaba de revisar
function viewResult(data, r, ctx) {
  setBoard(BOARD_VEREDICTO[r.verdict] || 2, 'resultado');
  const [title, sub] = verdictText(r);
  const m = mark(r.verdict, 'Resultado: ' + title);
  let t = m.end;
  const counts = [r.graves && `<span class="count">${ring(r.graves, COLORS.red, t)}${r.graves === 1 ? 'grave' : 'graves'}</span>`,
    r.leves && `<span class="count">${ring(r.leves, COLORS.hi, t + 0.3)}${r.leves === 1 ? 'leve' : 'leves'}</span>`].filter(Boolean).join('');
  const strong = ['no', 'parecido', 'alerta'].includes(r.verdict);
  // "¿Ya lo ejecutaste?" va solo si hay riesgo, o si hay dudas sobre algo que se ejecuta.
  const runnable = ['exe', 'command', 'command-own', 'readme-only-dl', 'danger-ext', 'password', 'npm-preinstall', 'npm-install', 'npm-postinstall', 'msbuild', 'vscode-task', 'ai-hook', 'suo', 'malicious-dep'];
  const showRan = strong || (r.verdict === 'duda' && r.signals.some((s) => runnable.includes(s.id)));
  lastResult = showRan ? { full: data.repo.fullName || `${data.repo.owner}/${data.repo.name}`, verdict: r.verdict, signals: r.signals.filter((s) => s.sev === 'grave' || runnable.includes(s.id)) } : null;
  const repoUrl = /^https:\/\/github\.com\/[^/]+\/[^/]+$/.test(data.repo.htmlUrl || '') ? data.repo.htmlUrl : `https://github.com/${encodeURIComponent(data.repo.owner)}/${encodeURIComponent(data.repo.name)}`;
  const sigs = r.signals.map((s) => sigCard(s)).join('');
  const notes = r.notes.map((s) => sigCard(Object.assign({ sev: 'nota' }, s))).join('');
  // Veredicto arriba; abajo, el repo como se ve en GitHub; después, lo encontrado y qué hacer (correcciones del 21 dic).
  show(`<div class="wrap stack">
    ${ctx.demo ? `<div class="box ochre">${ms('science')}<div><h3>Esto es un ejemplo</h3><p>${esc(ctx.demo)}</p></div></div>` : ''}
    <section class="verdict ${r.verdict}">${m.svg}<div class="txt"><h1>${esc(title)}</h1><p class="lead">${esc(sub)}</p></div>${counts ? `<div class="counts">${counts}</div>` : ''}</section>
    ${ctx.saved ? `<div class="box">${ms('history')}<div><h3>Revisado el ${esc(fechaCorta(ctx.saved))}</h3><p>Te mostramos lo que encontramos ese día, así no hace falta volver a consultar GitHub. Pasadas 24 horas, lo revisamos de nuevo.${ctx.old ? ' Tiene más de un día porque por esta hora Ojito ya no tiene consultas a GitHub. Volvé más tarde para ver uno nuevo.' : ''}</p></div></div>` : ''}
    <section class="repo" aria-label="Repo que revisamos">
      <div class="repohd"><p>${ms('fact_check')}Repo que revisamos</p><a href="${esc(repoUrl)}" target="_blank" rel="noopener noreferrer" title="Mirá, pero no bajes ni ejecutes nada desde ahí">Ver en GitHub${ms('open_in_new')}</a></div>
      ${ghCard(data.repo, data.account, data.tree)}
    </section>
    <div class="res2">
      <div>
        <p class="disc">${ms('info')}<span>Ojito es una ayuda para decidir, no una garantía. Revisamos lo que se puede ver desde afuera del repo.</span></p>
        <h2>Qué encontramos</h2>
        ${sigs ? `<div class="stack" style="gap:12px">${sigs}</div>` : `<p class="muted">${r.failed.length
          ? `Solo pudimos hacer ${r.checks.filter((c) => c.state !== 'fail').length} de las 9 revisiones, y en esas no encontramos nada raro. Abajo están las que faltan.`
          : 'En lo que revisamos no encontramos nada raro. Abajo está la lista de las 9 revisiones.'}</p>`}
        ${notes ? `<h2>Para tener en cuenta</h2><p class="muted small" style="margin-top:-8px">No son señales de riesgo, pero conviene saberlo.</p><div class="stack" style="gap:12px">${notes}</div>` : ''}
        <section class="card"><h2 style="font-size:20px;margin:0 0 8px">Las 9 revisiones</h2><ul class="checks">${r.checks.map((c) => `<li><span class="ic">${checkIcon(c.state === 'ok' ? 'ok' : c.state)}</span><span class="nm">${esc(c.name)}</span><span class="st ${c.state}">${esc(c.text)}</span></li>`).join('')}</ul></section>
        ${techBox(data, r, ctx)}
        <p class="revline">${ms('flag')}<span>¿Creés que nos equivocamos? Escribinos a <a href="mailto:ojito@marianofedel.com.ar">ojito@marianofedel.com.ar</a> con el enlace de este resultado. Una persona lo va a mirar.</span></p>
      </div>
      <aside class="resaside">
        <h2 id="todo-h">Qué hacer ahora</h2>
        <section class="todo" aria-labelledby="todo-h"><ol>${todoFor(r, data).map(([i, x]) => `<li>${ms(i)}<span>${esc(x)}</span></li>`).join('')}</ol></section>
        ${showRan ? `<h2 class="h2i" id="ran-h">${ms('healing')}¿Ya lo ejecutaste?</h2><section class="ranbox${strong ? '' : ' soft'}" aria-labelledby="ran-h"><p>${strong ? 'Te decimos qué hacer paso a paso, sin vueltas.' : 'Si algo te quedó raro después de abrirlo, mirá qué hacer.'}</p><a class="btn sm${strong ? ' coral' : ' sec'}" href="#si-ya-lo-ejecutaste">Ver qué hacer</a></section>` : ''}
        <h2>Datos del repo</h2>
        ${dataCard(r, data)}
        ${ctx.demo ? '' : shareBox(data.repo.fullName)}
      </aside>
    </div>
    ${ctx.gh && !ctx.saved ? `<p class="small muted read">${ms('account_circle', ' style="font-size:18px;vertical-align:-4px;margin-right:4px"')}Lo revisamos con tu cuenta de GitHub, así que este resultado no se guarda en Ya analizados.</p>` : ''}
    ${SERVER && ctx.local && !ctx.gh && !ctx.saved ? `<p class="small muted read">${ms('computer', ' style="font-size:18px;vertical-align:-4px;margin-right:4px"')}Lo revisamos desde tu navegador, así que este resultado no se guarda en Ya analizados.</p>` : ''}
    <p class="small muted read">No bajamos ni ejecutamos el código, y no abrimos los programas para ver qué hacen. Por eso, aunque no encontremos señales, no podemos asegurar que un repo sea seguro. Si el repo cambia, el resultado también puede cambiar.</p>
  </div>`, title);
  pegarAside(); setTimeout(pegarAside, 400);
}
// En escritorio, "Qué hacer ahora" y "Datos del repo" quedan fijos al bajar, si entran en la pantalla.
function pegarAside() {
  const a = $('.resaside'); if (!a) return;
  a.classList.remove('pegada');
  if (window.innerWidth >= 900 && a.offsetHeight + 48 <= window.innerHeight) a.classList.add('pegada');
}
window.addEventListener('resize', () => pegarAside());
function sigCard(s) {
  const lab = { grave: ['error', 'Grave'], leve: ['help', 'Leve'], nota: ['info', 'Para saber'] }[s.sev];
  const w = s.where || {};
  const where = (w.quote || w.file) ? `<details class="where"><summary>Ver dónde está${ms('expand_more')}</summary><div class="quote">${w.file ? `<span class="file">${esc(w.file)}${w.line ? `, línea ${esc(w.line)}` : ''}</span>` : ''}${esc(w.quote || '')}</div></details>` : '';
  return `<article class="card sig"><span class="ico ${s.sev}" aria-hidden="true">${ms(s.icon || 'flag')}</span><div class="body"><span class="sev ${s.sev}">${ms(lab[0])}${lab[1]}</span><h3>${esc(s.title)}</h3><p>${esc(s.text)}</p>${where}</div></article>`;
}
function dataCard(r, data) {
  const f = r.facts;
  const org = f.accountType === 'Organization';
  const items = [[fmt(f.stars || 0), 'estrellas'], [edad(f.repoDays), 'tiene el repo'],
    f.accountDays == null ? ['Sin dato', org ? 'edad de la organización' : 'edad de la cuenta'] : [edad(f.accountDays), org ? 'tiene la organización' : 'tiene la cuenta'],
    [f.releases == null ? 'Sin dato' : fmt(f.assets), 'archivos para bajar']];
  let chart = '';
  const c = f.starChart;
  if (c && c.weeks && c.weeks.length > 1) {
    const w = c.weeks.slice().sort((a, b) => a.t - b.t).slice(-26);
    const max = Math.max(1, ...w.map((x) => x.n));
    const hot = r.signals.some((s) => s.id === 'star-burst');
    const top = w.reduce((a, b, i) => (b.n > w[a].n ? i : a), 0);
    chart = `<div style="margin-top:16px"><p class="small" style="font-weight:700">Estrellas por semana</p><div class="chart" role="img" aria-label="Estrellas por semana en las últimas ${w.length} semanas. La semana con más tuvo ${fmt(w[top].n)}.">${w.map((x, i) => `<i style="height:${Math.max(1, x.n / max * 100).toFixed(1)}%"${hot && i === top ? ' class="hot"' : ''}></i>`).join('')}</div><div class="chartlab"><span>${esc(new Date(w[0].t).toLocaleDateString('es-AR', { day: 'numeric', month: 'short' }))}</span><span>${esc(new Date(w[w.length - 1].t).toLocaleDateString('es-AR', { day: 'numeric', month: 'short' }))}</span></div></div>`;
  }
  return `<section class="card" aria-label="Datos del repo"><div class="facts">${items.map(([b, s]) => `<div class="fact"><b>${esc(b)}</b><span>${esc(s)}</span></div>`).join('')}</div>${chart}</section>`;
}
function shareLink(full) { return location.href.split(/[?#]/)[0] + '?repo=' + encodeURIComponent(full); }
function shareBox(full) {
  if (EMBED) return '';
  // Una sola fila: copiar el enlace sin mostrarlo, o compartirlo con lo que ofrezca el sistema.
  const link = esc(shareLink(full));
  const nativo = typeof navigator !== 'undefined' && typeof navigator.share === 'function';
  return `<div class="share" role="group" aria-label="Compartir este resultado"><button class="btn sec" type="button" data-copy="${link}">${ms('link')}Copiar enlace</button>${nativo ? `<button class="btn sec" type="button" data-share="${link}" data-share-t="${esc(full)}">${ms('share')}Compartir</button>` : ''}</div>`;
}
function techBox(data, r, ctx) {
  const req = (data.requests || []);
  const rows = req.map((x) => `<tr><td>${esc(x.url.replace(/^https:\/\/(api\.github\.com|raw\.githubusercontent\.com|api\.osv\.dev)/, (m, h) => h === 'api.github.com' ? 'API ' : h === 'api.osv.dev' ? 'OSV ' : 'Archivo '))}</td><td>${esc(x.status)}</td><td>${x.skipped ? '—' : esc(x.ms) + ' ms'}</td></tr>`).join('');
  const done = req.filter((x) => !x.skipped);
  const apiAll = done.filter((x) => /api\.github\.com/.test(x.url));
  const srch = apiAll.filter((x) => x.bucket === 'search').length;
  const api = apiAll.length - srch;
  const osv = done.filter((x) => x.bucket === 'osv').length;
  const raw = done.length - apiAll.length - osv;
  const nSkip = req.filter((x) => x.skipped && !x.cached).length;
  const failed = r.failed.length ? `<p>No se pudo revisar: ${esc(r.failed.map((k) => (E.CHECKS.find((c) => c.key === k) || {}).name || k).join(', '))}.</p>` : '';
  return `<details class="tech"><summary><span class="tico" aria-hidden="true">${ms('data_object')}</span><span class="tt">Detalle técnico<small>Qué revisamos y cómo, para quien quiera saber más</small></span>${ms('expand_more')}</summary><div class="in">
    <p>Catálogo de señales del ${esc(r.catalog)}. ${ctx.demo ? 'En los ejemplos no se consulta GitHub: el motor de Ojito corre igual, sobre los datos del ejemplo.' : SERVER && !ctx.local && !ctx.gh ? 'La revisión la hizo el servidor de Ojito con su propia cuenta de GitHub, con el mismo motor de esta página.' : `Esta revisión usó ${plural(api + srch, 'consulta', 'consultas')} a GitHub y leyó ${plural(raw, 'archivo', 'archivos')} como texto.${osv ? ` Además le preguntó a OSV.dev, la base pública de problemas de seguridad de paquetes, por ${data.osv && data.osv.checked === 1 ? '1 dependencia' : ((data.osv && data.osv.checked) || 0) + ' dependencias'}.` : ''}${nSkip ? ` No pedimos ${nSkip} ${nSkip === 1 ? 'consulta' : 'consultas'} porque ya no quedaban.` : ''}`}</p>
    ${data.rate && data.rate.remaining != null ? (ctx.gh ? `<p>Con tu cuenta, GitHub deja ${esc(num(data.rate.limit))} consultas por hora; quedan ${esc(num(data.rate.remaining))}.</p>` : `<p>GitHub deja ${esc(data.rate.limit)} consultas por hora sin cuenta; quedan ${esc(data.rate.remaining)}. ${esc(SERVER ? mixLine() : rateLine())}</p>`) : ''}
    ${failed}
    ${rows ? `<div class="tbl"><table><thead><tr><th>Pedido</th><th>Respuesta</th><th>Tiempo</th></tr></thead><tbody>${rows}</tbody></table></div>` : ''}
    <details><summary style="cursor:pointer;font-weight:700;min-height:40px;display:flex;align-items:center">Ver el resultado en crudo</summary><pre class="quote" style="max-height:320px;overflow:auto">${esc(JSON.stringify({ verdict: r.verdict, graves: r.graves, leves: r.leves, failed: r.failed, signals: r.signals, notes: r.notes, checks: r.checks, facts: Object.assign({}, r.facts, { starChart: r.facts.starChart ? '[…]' : null }) }, null, 2))}</pre></details>
  </div></details>`;
}

function errTech() {
  const e = lastErr; lastErr = null;
  if (!e || !e.log || !e.log.length) return '';
  const rows = e.log.map(x => `<tr><td>${esc(String(x.url).replace(/^https:\/\/[^/]+/, ''))}</td><td>${esc(x.status)}${x.remaining != null ? ` · quedan ${esc(x.remaining)}` : ''}</td><td>${esc(x.ms)} ms</td></tr>`).join('');
  const r = e.rate || {};
  const when = r.reset ? new Date(r.reset).toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit', hour12: false }) : '';
  return `<details class="tech"><summary><span class="tico" aria-hidden="true">${ms('data_object')}</span><span class="tt">Detalle técnico<small>Qué respondió GitHub</small></span>${ms('expand_more')}</summary><div class="in">
    <p>Respuesta ${esc(e.status || 'sin respuesta')}${r.limit != null ? `. Límite sin cuenta: ${esc(r.limit)} consultas por hora; quedan ${esc(r.remaining)}` : ''}${when ? `; se renueva a las ${esc(when)}` : ''}.</p>
    <div class="tbl"><table><thead><tr><th>Pedido</th><th>Respuesta</th><th>Tiempo</th></tr></thead><tbody>${rows}</tbody></table></div>
  </div></details>`;
}
// Errores: qué pasó, por qué y cómo seguir. Título en gris: el error no es del repo.
const FORM_ERR = ['profile', 'not-github', 'other-host', 'not-found'];
const MAIL = 'ojito@marianofedel.com.ar';
function viewError(kind, full, extra = {}) {
  setBoard(BOARD_ERROR[kind] || 2, 'error');
  let [t, x] = ERR[kind] || ERR.other;
  if (kind === 'other-host' && extra.host) x = `Es un enlace de ${extra.host}. ${x}`;
  const reset = lastRate && lastRate.reset;
  if (kind === 'rate-limit' && SERVER) x = reset && reset > Date.now() ? x.replace('{hora}', hora(reset)) : x.replace('volver después de las {hora}', 'volver más tarde');
  const m = mark('error', 'Resultado: ' + t);
  const withForm = FORM_ERR.includes(kind);
  const retry = ['github-down', 'network', 'other', 'http', 'bad-token'].includes(kind) || !ERR[kind];
  const buscar = full ? `#ya-analizados?q=${encodeURIComponent(full)}` : '#ya-analizados';
  let btns = '', boxes = '';
  limitFull = kind === 'rate-limit' ? (full || '') : '';
  let offer = '';
  if (kind === 'rate-limit') {
    // Sin la cuenta puesta, se ofrece seguir con la propia cuenta de GitHub (Usar mi GitHub).
    if (!ghSes() && !EMBED) offer = ghOffer(full);
    if (ghOut) { ghAviso = null; offer = ghAvisoHtml({ k: 'limite', repo: full }).replace('wrap ghaviso', 'ghaviso'); }
    ghOut = false;
    btns = offer
      ? `${SERVER ? `<a class="btn sec" href="${esc(buscar)}">${ms('history')}Buscar en Ya analizados</a>` : ''}<button class="btn sec" type="button" data-home>Revisar otro repo</button>`
      : `${SERVER ? `<a class="btn" href="${esc(buscar)}">${ms('search')}Buscar en Ya analizados</a>` : ''}<button class="btn${SERVER ? ' sec' : ''}" type="button" data-home>Volver al inicio</button>`;
    if (SERVER && !offer) boxes = `<div class="box">${ms('schedule')}<div><h3>¿Por qué pasa?</h3><p>GitHub deja hacer pocas consultas por hora. Primero usamos las de tu conexión y después las de Ojito. Cuando se terminan las dos, hay que esperar a que GitHub las renueve.</p></div></div>`;
  } else if (!withForm) {
    btns = `${retry && full ? `<button class="btn" type="button" data-try="${esc(full)}">${ms('refresh')}Volver a intentar</button>` : ''}`;
    if (kind === 'github-down' && SERVER) btns += `<a class="btn sec" href="${esc(buscar)}">Buscar en Ya analizados</a>`;
    else if (kind === 'other') btns += `<a class="btn sec" href="mailto:${MAIL}?subject=${encodeURIComponent('Algo falló en Ojito')}">${ms('mail')}Avisarnos</a>`;
    else btns += `<button class="btn sec" type="button" data-home>Revisar otro repo</button>`;
    if (kind === 'github-down' && SERVER) boxes = `<div class="box">${ms('history')}<div><h3>Puede que ya lo hayamos revisado</h3><p>Si alguien ya revisó este repo con Ojito, el resultado puede estar en Ya analizados.</p></div></div>`;
    if (kind === 'network') boxes = `<div class="box">${ms('wifi_off')}<div><h3>No perdiste el enlace</h3><p>Cuando vuelva la conexión, tocá Volver a intentar y seguimos con el mismo.</p></div></div>`;
  }
  const lim = kind === 'rate-limit' && !SERVER && renew(reset) ? `<p class="small muted">${esc(renew(reset))}</p>` : '';
  const side = `${offer}${withForm ? exampleBox() : ''}${boxes}${errTech()}`;
  show(`<div class="wrap stack errp">
    <div class="cx errmain"><section class="verdict error">${m.svg}<div class="txt"><h1>${esc(t)}</h1><p class="lead" id="errlead">${esc(x)}</p>${lim}</div></section>
    ${withForm ? `<form class="errform" id="f" novalidate>${urlField(extra.input != null ? extra.input : (full || ''), null, kind !== 'not-found', 'errlead urlhint')}</form>` : `<div class="chips">${btns}</div>`}</div>
    <div class="cx errside">${side}</div>
  </div>`, t);
}
// Página que no existe.
function view404() {
  setBoard(6, '404');
  show(`<div class="wrap"><section class="nf">
    <div style="display:flex;flex-direction:column;gap:14px;align-items:flex-start">
      <p class="lab small">Error 404</p>
      <h1>Esta página no existe</h1>
      <p class="lead">Le echamos un ojito y no la encontramos.</p>
      <a class="btn" href="./" data-home>Ir al inicio${ms('arrow_forward')}</a>
    </div>
    <div class="eye" aria-hidden="true">${OJ.eye.anim}</div>
  </section></div>`, 'Esta página no existe');
}

/* ------------------------------------------------------------ Ya analizados */
const FILTROS = [['todos', 'Todos', null], ['no', 'No conviene', ['no', 'parecido']], ['duda', 'Hay dudas', ['duda', 'alerta']], ['sin', 'Sin señales', ['sin']], ['oficial', 'Oficiales', ['oficial', 'alerta']]];
const hace = (iso) => {
  const min = Math.max(0, Math.round((Date.now() - Date.parse(iso)) / 60000));
  if (min < 60) return min <= 1 ? 'hace un momento' : `hace ${min} minutos`;
  const h = Math.round(min / 60); if (h < 24) return h === 1 ? 'hace 1 hora' : `hace ${h} horas`;
  const d = Math.round(h / 24); return d === 1 ? 'ayer' : d < 30 ? `hace ${d} días` : fecha(iso);
};
let anaItems = null, anaQ = '', anaF = 'todos';
function anaParams() { const i = location.hash.indexOf('?'); return new URLSearchParams(i < 0 ? '' : location.hash.slice(i + 1)); }
async function viewAnalizados() {
  setBoard(6, 'ya-analizados');
  const prm = anaParams();
  anaQ = (prm.get('q') || '').trim(); anaF = FILTROS.some((f) => f[0] === prm.get('f')) ? prm.get('f') : 'todos';
  show(`<div class="wrap stack">
    <div class="stack" style="gap:10px"><h1>Ya analizados</h1><p class="lead read">Los últimos repos que alguien revisó con Ojito. Si el que buscás está acá, ya tenés el resultado.</p></div>
    ${SERVER ? '' : `<div class="box ochre">${ms('science')}<div><h3>En este prototipo la lista está vacía</h3><p>Ya analizados muestra lo que revisó el servidor de Ojito, y esta versión no tiene servidor. Así se ve el día del lanzamiento.</p></div></div>`}
    <div class="cx anabar"><form class="errform" id="fa" role="search" novalidate><div class="field"><label for="aq">Buscar un repo</label><div class="row"><input class="input" id="aq" type="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="cuenta/repo" value="${esc(anaQ)}"><button class="btn sec" type="submit">${ms('search')}Buscar</button></div></div></form>
    <div class="chips" role="group" aria-label="Filtrar por resultado">${FILTROS.map(([k, n]) => `<button class="chip" type="button" data-f="${k}" aria-pressed="${k === anaF}">${esc(n)}</button>`).join('')}</div></div>
    <div id="alist" aria-live="polite"><p class="muted">Buscando…</p></div>
    <div class="box">${ms('info')}<div><p>Los resultados se guardan para no repetir la revisión. Si un repo cambió, al abrirlo lo volvemos a revisar.</p></div></div>
  </div>`, 'Ya analizados');
  const my = ++running;
  let items = [];
  if (SERVER) { try { items = await window.OjitoAPI.analizados(anaQ); } catch (e) { items = null; } }
  if (my !== running) return;
  anaItems = items; renderAna();
}
function renderAna() {
  const box = $('#alist'); if (!box) return;
  if (anaItems === null) { box.innerHTML = `<div class="box">${ms('cloud_off')}<div><h3>No pudimos traer la lista</h3><p>Probá de nuevo en un rato.</p></div></div>`; return; }
  const f = FILTROS.find((x) => x[0] === anaF);
  const shown = anaItems.filter((it) => !f[2] || f[2].includes(it.veredicto));
  if (!shown.length) {
    const p = E.parseRepoUrl(anaQ);
    if (anaQ) box.innerHTML = `<div class="empty">${ms('search_off')}<p>Todavía no revisamos ese repo. ¿Querés que le echemos un ojito?</p><button class="btn" type="button" ${p.ok ? `data-try="${esc(p.owner + '/' + p.repo)}"` : 'data-home'}>Revisar ahora${ms('arrow_forward')}</button></div>`;
    else if (anaItems.length) box.innerHTML = `<div class="empty">${ms('filter_alt_off')}<p>No hay repos con este resultado todavía.</p><button class="btn sec" type="button" data-f="todos">Ver todos</button></div>`;
    else box.innerHTML = `<div class="empty"><div class="eye" aria-hidden="true">${OJ.eye.anim}</div><p>Acá van a aparecer los repos que la gente revise con Ojito. Podés ser la primera persona.</p><button class="btn" type="button" data-home>Revisar un repo${ms('arrow_forward')}</button></div>`;
    return;
  }
  box.innerHTML = `<div class="list">${shown.map((it) => {
    const [o, n] = String(it.nombre || '').split('/');
    const tt = (verdictText({ verdict: it.veredicto, graves: it.graves || 0, leves: it.leves || 0, checks: [] }) || ['Resultado'])[0];
    return `<a href="?repo=${encodeURIComponent(it.nombre)}">${mark(OJ.marks[it.veredicto] ? it.veredicto : 'parcial', '').svg.replace(' role="img" aria-label=""', ' aria-hidden="true"')}<span class="nm"><b><span>${esc(o)}/</span>${esc(n || '')}</b><span class="small">${esc(tt)}</span></span><span class="when">${esc(hace(it.analizado_en))}</span>${ms('chevron_right')}</a>`;
  }).join('')}</div>`;
}

function viewBlocked() {
  setBoard(4, 'error');
  const m = mark('parcial', 'Resultado: no se pudo consultar GitHub desde acá');
  show(`<div class="wrap stack">
    <section class="verdict parcial">${m.svg}<div class="txt"><h1>Desde acá no podemos consultar GitHub</h1><p class="lead">Claude no deja que esta página se conecte con otros sitios. El motor de Ojito está completo: lo que falta es abrirlo fuera de Claude.</p></div></section>
    <div class="box">${ms('open_in_browser')}<div><h3>Para revisar repos reales</h3><p>Abrí el archivo <b>ojito.html</b> en Chrome. Ahí la página habla directo con GitHub, sin cuenta y sin instalar nada.</p></div></div>
    <div class="box hi">${ms('science')}<div><h3>Mientras tanto, mirá cómo responde</h3><p>Estos ejemplos corren el mismo motor sobre datos guardados.</p>${demoChips()}</div></div>
    <div><button class="btn sec" type="button" data-home>Volver al inicio</button></div>
  </div>`, 'Sin conexión a GitHub');
}

// Lo que encontramos en el repo recién revisado, para que la guía hable de ese caso y no sea igual para todos.
function ranContext() {
  const lr = lastResult; if (!lr || !lr.signals.length) return '';
  const ids = new Set(lr.signals.map((x) => x.id));
  const any = (...k) => k.some((x) => ids.has(x));
  const extra = [
    any('command', 'command-own') && 'Si pegaste el comando del README, eso ya ejecutó el programa: hacé todos los pasos.',
    any('exe', 'bait-exe', 'danger-ext', 'password', 'readme-only-dl') && 'Si abriste el archivo que se baja desde ahí, borralo también de Descargas y de la papelera.',
    any('npm-preinstall', 'npm-install', 'npm-postinstall', 'malicious-dep') && 'Si corriste npm install, el paquete se ejecutó al instalarse: borrá la carpeta node_modules de ese proyecto.',
    any('vscode-task', 'msbuild', 'suo') && 'Si lo abriste en VS Code o Visual Studio, la tarea pudo ejecutarse sola al abrir la carpeta.',
    any('ai-hook', 'ai-config') && 'Si lo abriste con un asistente de IA, revisá qué comandos ejecutó y sacá el repo de su carpeta de trabajo.',
  ].filter(Boolean);
  return `<div class="box ranctx red">${ms('fact_check')}<div><h3>Lo que encontramos en ${esc(lr.full)}</h3><ul>${lr.signals.slice(0, 4).map((x) => `<li>${esc(x.title)}</li>`).join('')}</ul>${extra.length ? `<p style="margin-top:8px">${extra.map(esc).join(' ')}</p>` : ''}</div></div>`;
}
function viewRan() {
  setBoard(2, 'si-ya-lo-ejecutaste');
  const steps = [
    ['Desconectá la compu de internet', 'Sacá el wifi o el cable. Así el programa no puede mandar tus datos ni bajar otras cosas.'],
    ['Cambiá tus contraseñas desde otro dispositivo', 'Usá el celular u otra compu. Empezá por el mail, después el banco y después GitHub.'],
    ['Cerrá las sesiones abiertas', 'En tu mail, GitHub y redes, buscá la opción para cerrar sesión en todos los dispositivos y activá la verificación en dos pasos.'],
    ['Revisá la compu con un antivirus', 'Actualizalo, hacé un análisis completo y borrá la carpeta del repo y todo lo que hayas bajado de ahí.'],
    ['Cambiá tus claves de programador', 'Si en esa compu tenías claves de API, tokens o billeteras cripto, generá claves nuevas y anulá las viejas.'],
    ['Si es una compu del trabajo, avisá', 'Contale al área de sistemas qué ejecutaste y cuándo. Cuanto antes lo sepan, mejor.'],
  ];
  show(`<div class="wrap stack"><div class="doc ranp" style="gap:20px">
    <a class="back" href="#" data-back>${ms('arrow_back')}Volver</a>
    <div style="display:flex;gap:14px;align-items:flex-start">${ms('healing', ' style="font-size:36px;color:var(--oj-red);margin-top:4px"')}<h1>Si ya lo ejecutaste, hacé esto ahora</h1></div>
    <p class="lead">Seguí los pasos en orden. El primero es el más urgente, y los demás podés hacerlos con calma.</p>
    ${ranContext()}
    <ol class="steps">${steps.map(([b, x]) => `<li><div><b>${esc(b)}</b>${esc(x)}</div></li>`).join('')}</ol>
    <div class="box hi">${ms('favorite')}<div><h3>No es tu culpa</h3><p>Estas copias están hechas para engañar, y caen personas con mucha experiencia. Lo importante es actuar rápido.</p></div></div>
  </div></div>`, 'Si ya lo ejecutaste');
}
function viewLegal(key) {
  setBoard(3, key);
  const L = OJ.legal[key];
  const toc = [];
  const body = L.html.replace(/<h2>([\s\S]*?)<\/h2>/g, (m, t) => { const id = `${key}-${toc.length + 1}`; toc.push([id, t.replace(/<[^>]+>/g, '')]); return `<h2 id="${id}" tabindex="-1">${t}</h2>`; });
  show(`<div class="wrap legalp">
    ${toc.length ? `<nav class="ltoc" aria-label="En esta página"><p class="small muted">En esta página</p><ol>${toc.map(([id, t]) => `<li><button type="button" data-toc="${id}">${esc(t)}</button></li>`).join('')}</ol></nav>` : ''}
    <article class="doc">
    <a class="back" href="#" data-back>${ms('arrow_back')}Volver</a>
    <h1>${esc(L.title)}</h1>
    ${L.note ? `<div class="box ochre">${ms('draft')}<div><h3>Borrador</h3><p>${esc(L.note)}</p></div></div>` : ''}
    ${body}
  </article></div>`, L.title);
}

/* ------------------------------------------------------------ Cómo funciona */
function viewComo() {
  setBoard(4, 'como-funciona');
  const pasos = [['Pegás el enlace', 'Copiás la dirección del repo desde GitHub y la pegás en Ojito.'], ['Revisamos 9 cosas', 'El README, los archivos para bajar, el historial, la cuenta del autor y más.'], ['Te decimos qué hacer', 'Un resultado en palabras simples y los pasos a seguir.']];
  const res = [['no', 'No conviene bajarlo', 'Encontramos señales graves. Mejor buscá otra opción.'], ['duda', 'Hay dudas, revisalo antes', 'Encontramos señales leves. Miralas antes de decidir.'], ['sin', 'No encontramos señales de riesgo', 'No vimos nada raro. Es una ayuda, no una garantía.'], ['oficial', 'Es el repo oficial', 'Solo para cuentas verificadas o repos revisados a mano, sin señales graves.']];
  const que = [['article', 'README y sus enlaces'], ['folder_zip', 'Archivos de Releases'], ['folder', 'Lista de archivos del repo'], ['settings', 'Archivos de configuración'], ['history', 'Historial de cambios'], ['content_copy', 'Nombres parecidos a repos conocidos'], ['star', 'Ritmo de estrellas'], ['calendar_today', 'Fecha de creación del repo'], ['person', 'Antigüedad de la cuenta del autor']];
  show(`<div class="wrap"><article class="doc como">
    <div class="cx chead"><h1>Cómo le echamos un ojito a un repo</h1>
    <p class="lead">Ojito mira lo que cualquiera puede ver de un repo público de GitHub y busca señales de que pueda hacerte daño. No baja ni ejecuta nada.</p></div>
    <div class="cx"><h2>En tres pasos</h2>
    <ol class="steps">${pasos.map(([b, x]) => `<li><div><b>${esc(b)}</b>${esc(x)}</div></li>`).join('')}</ol></div>
    <div class="cx"><h2>Los cuatro resultados</h2>
    <ul class="res">${res.map(([k, b, x]) => `<li>${mark(k, '').svg.replace(' role="img" aria-label=""', ' aria-hidden="true"')}<div><h3>${esc(b)}</h3><p>${esc(x)}</p></div></li>`).join('')}</ul></div>
    <div class="cx ccols"><div class="cx"><h2>Qué revisamos</h2>
    <ul class="que">${que.map(([i, x]) => `<li>${ms(i)}<span>${esc(x)}</span></li>`).join('')}</ul></div>
    <div class="cx cboxes"><div class="box">${ms('menu_book')}<div><h3>De dónde salen las señales</h3><p>Las señales salen de un catálogo fijo que armamos con ayuda de IA, a partir de casos publicados por equipos de seguridad e investigadores. Son las mismas para todos los repos: no cambian de un análisis a otro.</p></div></div>
    <div class="box">${ms('do_not_disturb_on')}<div><h3>Lo que no hacemos</h3><p>No bajamos ni ejecutamos el código, no te pedimos que inicies sesión y no miramos repos privados.</p></div></div></div></div>
    <div class="ccta"><button class="btn" type="button" data-home>Revisar un repo${ms('arrow_forward')}</button></div>
  </article></div>`, 'Cómo funciona');
}

/* ------------------------------------------------------------ análisis */
async function analyze(input) {
  const p = E.parseRepoUrl(input);
  if (!p.ok) {
    // Enlaces que no son de un repo de GitHub: pantalla de error con el campo para corregirlo.
    if (['profile', 'not-github', 'other-host'].includes(p.kind)) { running++; return viewError(p.kind, '', { host: p.host, input }); }
    return viewHome(input, FIELD_ERR[p.kind] || FIELD_ERR['not-github']);
  }
  const full = `${p.owner}/${p.repo}`;
  // Si este navegador ya lo revisó completo hace menos de 24 horas, se muestra eso: no gasta consultas.
  const kept = keepGet(full);
  if (kept) {
    const mine = ++running;
    viewAnalyzing(full);
    await new Promise((res) => setTimeout(res, 300));
    if (mine !== running) return;
    viewResult(Object.assign({ requests: [], rate: {} }, kept.data), kept.r, { saved: new Date(kept.at).toISOString(), old: false, local: true });
    try { history.replaceState(null, '', EMBED ? location.pathname + location.search : '?repo=' + encodeURIComponent(full)); } catch (e) {}
    return;
  }
  // Si ya sabemos que no quedan consultas, no gastamos tiempo en pedidos que van a fallar.
  const ses = ghSes();
  if (!SERVER && !ses && lastRate && lastRate.remaining === 0 && lastRate.reset && lastRate.reset > Date.now()) return viewError('rate-limit', full);
  const my = ++running;
  viewAnalyzing(full);
  const slow = setTimeout(() => { const s = $('#slow'); if (s && my === running) s.textContent = 'Está tardando más de lo normal. GitHub a veces responde lento; seguimos revisando.'; }, 20000);
  let data, r = null;
  const ctx = {};
  const viaServer = async () => {
    const tk = await turnstileToken();
    if (my !== running) throw { kind: 'cancelado' };
    let res;
    try { res = await window.OjitoAPI.analizar(`https://github.com/${full}`, { turnstile: tk, onStep }); }
    finally { turnstileUsed(); }
    r = res.result;
    if (res.guardado) { ctx.saved = res.analizadoEn; ctx.old = !!res.viejo; return Object.assign({ requests: [], rate: {} }, res.view); }
    return res.data;
  };
  // Con la cuenta puesta: lo guardado en el servidor (no gasta) y, si no hay, desde este
  // navegador con el cupo de la cuenta. Si la cuenta no puede, sigue el camino de siempre.
  const viaGithub = async () => {
    if (SERVER) {
      let saved = null;
      try { saved = await window.OjitoAPI.resultado(p.owner, p.repo); } catch (e) {}
      if (my !== running) throw { kind: 'cancelado' };
      if (saved && saved.analizadoEn && Date.now() - Date.parse(saved.analizadoEn) < 24 * 3600 * 1000) {
        r = saved.result; ctx.saved = saved.analizadoEn; ctx.old = false;
        return Object.assign({ requests: [], rate: {} }, saved.view);
      }
    }
    try {
      const d = await E.collect(p.owner, p.repo, { onStep, token: ses.token, thrifty: true });
      ctx.gh = true; ghSaveRate(d.rate);
      return d;
    } catch (e) {
      if (e && e.kind === 'bad-token') { ghEnd('anulado'); viewAnalyzing(full); return null; }
      if (e && e.kind === 'rate-limit') { ghSaveRate(e.rate); ghOut = true; viewAnalyzing(full); return null; }
      throw e;
    }
  };
  const onStep = (k, st, payload) => {
    if (my !== running) return;
    if (k === 'meta') { if (payload) $('#gh').innerHTML = ghCard(payload, null, null); return; }
    setCheck(k, st);
  };
  try {
    if (ses && !ses.demo) data = await viaGithub();
    if (data) { /* listo con la cuenta */ }
    else if (SERVER) {
      // 1. Si el servidor ya lo revisó hace menos de 24 horas, se muestra eso: no gasta consultas.
      let saved = null;
      try { saved = await window.OjitoAPI.resultado(p.owner, p.repo); } catch (e) {}
      if (my !== running) return;
      if (saved && saved.analizadoEn && Date.now() - Date.parse(saved.analizadoEn) < 24 * 3600 * 1000) {
        data = Object.assign({ requests: [], rate: {} }, saved.view); r = saved.result;
        ctx.saved = saved.analizadoEn; ctx.old = false;
      } else {
        // 2. Si a tu conexión le alcanzan las consultas, la revisión se hace desde tu navegador.
        let local = null, tried = false;
        await checkRate();
        if (my !== running) return;
        if (localRate && localRate.remaining >= PER_MAX) {
          tried = true;
          try {
            local = await E.collect(p.owner, p.repo, { onStep });
            if (Object.values(local.failed || {}).some((k) => k === 'rate-limit' || k === 'network')) local = null;
          } catch (e) {
            if (e && e.kind === 'not-found') throw e; // el repo no existe: el servidor diría lo mismo
            local = null;
          }
          if (my !== running) return;
        }
        if (local) { data = local; ctx.local = true; localRate = local.rate; }
        else {
          // 3. Si no alcanzaron, sigue el servidor de Ojito, con su propia cuenta de GitHub.
          if (tried) viewAnalyzing(full);
          data = await viaServer();
        }
      }
    } else {
      data = await E.collect(p.owner, p.repo, { onStep });
    }
  } catch (e) {
    clearTimeout(slow);
    if (my !== running) return;
    if (e && e.rate) lastRate = e.rate;
    if (SERVER && e && e.reset) lastRate = { remaining: 0, reset: e.reset };
    lastErr = e || null;
    const kind = e && e.kind || 'other';
    if (FIELD_ERR[kind]) return viewHome(input, FIELD_ERR[kind]);
    if (kind !== 'rate-limit') ghOut = false;
    if (kind === 'network' && EMBED) return viewBlocked();
    if (kind === 'network' && navigator.onLine !== false) return viewError('network', full);
    return viewError(ERR[kind] ? kind : 'other', full);
  }
  clearTimeout(slow);
  if (my !== running) return;
  if (!SERVER) lastRate = data.rate;
  if (!r) { try { r = E.evaluate(data); } catch (e) { console.error(e); return viewError('other', full); } }
  if (!ctx.saved && (!SERVER || ctx.local || ctx.gh)) keepSet(full, data, r);
  await new Promise((res) => setTimeout(res, 500));
  if (my !== running) return;
  viewResult(data, r, ctx);
  try { history.replaceState(null, '', EMBED ? location.pathname + location.search : '?repo=' + encodeURIComponent(full)); } catch (e) {}
}
async function runDemo(i) {
  const d = OJ.demos[i]; if (!d) return;
  const my = ++running;
  viewAnalyzing(d.full);
  $('#gh').innerHTML = ghCard(d.data.repo, null, null);
  for (const c of E.CHECKS) {
    if (my !== running) return;
    setCheck(c.key, 'now'); await new Promise((res) => setTimeout(res, 260)); setCheck(c.key, 'ok');
  }
  await new Promise((res) => setTimeout(res, 300));
  if (my !== running) return;
  const r = E.evaluate(d.data, { now: d.now });
  viewResult(d.data, r, { demo: d.kind === 'real'
    ? `La lista de archivos, el README, la configuración y el historial son los reales de ${d.full}, bajados de GitHub el 17 de diciembre de 2026. Las estrellas, las fechas y los archivos de Releases son de prueba.`
    : 'Es un repo inventado con datos de prueba, armado con los patrones de casos publicados. El veredicto lo calcula el motor de Ojito en este momento.' });
}

/* ------------------------------------------------------------ rutas y eventos */
function route() {
  const h = location.hash.replace(/^#/, '');
  if (h === 'terminos' || h === 'privacidad') return viewLegal(h);
  if (h === 'si-ya-lo-ejecutaste') return viewRan();
  if (h === 'ya-analizados' || h.startsWith('ya-analizados?')) return viewAnalizados();
  if (h === 'como-funciona') return viewComo();
  if (h === 'usar-mi-github') return viewGhAntes();
  // Una dirección del sitio que no existe: en el sitio publicado, cualquier ruta que no sea la de inicio.
  if (h || (SERVER && !/^\/(index\.html)?$/.test(location.pathname))) return view404();
  const q = new URLSearchParams(location.search).get('repo');
  if (q && !EMBED) return analyze(q);
  viewHome();
}
let lastView = null;
document.addEventListener('input', (e) => {
  if (e.target.id !== 'url') return;
  const v = stripGh(e.target.value);
  if (v !== e.target.value.trim()) e.target.value = v;
});
document.addEventListener('click', (e) => { if (e.target.closest && e.target.closest('.pre-t')) $('#url').focus(); });
document.addEventListener('submit', (e) => {
  if (e.target.id === 'f') { e.preventDefault(); analyze($('#url').value); }
  else if (e.target.id === 'gha') { e.preventDefault(); if (!$('#ghc').checked) return $('#ghc').focus(); try { localStorage.setItem(GH_ACEPTO, LEGAL_V); } catch (x) {} ghGo(); }
  else if (e.target.id === 'hs') { e.preventDefault(); const v = $('#hsu').value.trim(); if (v) { $('#hsu').value = ''; analyze(v); } else $('#hsu').focus(); }
  else if (e.target.id === 'fa') { e.preventDefault(); const q = $('#aq').value.trim(); const f = anaF !== 'todos' ? `&f=${anaF}` : ''; location.hash = q || f ? `ya-analizados?q=${encodeURIComponent(q)}${f}` : 'ya-analizados'; }
});
// Filtros de Ya analizados: cambian la lista sin volver a pedirla.
document.addEventListener('click', (e) => {
  const c = e.target.closest && e.target.closest('[data-f]'); if (!c) return;
  e.preventDefault(); anaF = c.dataset.f;
  document.querySelectorAll('.chip[data-f]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.f === anaF)));
  try { history.replaceState(null, '', location.pathname + location.search + '#ya-analizados?' + new URLSearchParams(Object.assign(anaQ ? { q: anaQ } : {}, anaF !== 'todos' ? { f: anaF } : {}))); } catch (x) {}
  renderAna();
});
// Usar mi GitHub: entrar, ver qué se usa, salir y el menú del celular.
document.addEventListener('change', (e) => { if (e.target.id === 'ghc') $('#ghgo').disabled = !e.target.checked; });
document.addEventListener('click', (e) => {
  const g = e.target.closest && e.target.closest('[data-gh],[data-gh-ver],[data-gh-salir],#ghtu');
  const m = $('#ghm');
  if (m && !m.hidden && (!g || g.id !== 'ghtu') && !e.target.closest('#ghm')) { m.hidden = true; $('#ghtu').setAttribute('aria-expanded', 'false'); }
  if (!g) return;
  e.preventDefault();
  if (g.id === 'ghtu') { const open = m.hidden; m.hidden = !open; g.setAttribute('aria-expanded', String(open)); if (open) m.querySelector('button').focus(); }
  else if (g.matches('[data-gh-salir]')) ghSalir();
  else if (g.matches('[data-gh-ver]')) { ghIntent = g.dataset.ghVer || ''; if (!location.hash) lastView = app.innerHTML; location.hash = 'usar-mi-github'; }
  else ghStart(g.dataset.gh || '');
});
document.addEventListener('keydown', (e) => { const m = $('#ghm'); if (e.key === 'Escape' && m && !m.hidden) { m.hidden = true; $('#ghtu').setAttribute('aria-expanded', 'false'); $('#ghtu').focus(); } });
document.addEventListener('click', (e) => {
  const tc = e.target.closest && e.target.closest('[data-toc]');
  if (tc) { const h = document.getElementById(tc.dataset.toc); if (h) { h.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); h.focus({ preventScroll: true }); } return; }
  const sh = e.target.closest && e.target.closest('[data-share]');
  if (sh) { e.preventDefault(); navigator.share({ title: `${sh.dataset.shareT} en Ojito`, url: sh.dataset.share }).catch(() => {}); return; }
  const t = e.target.closest('[data-try],[data-demo],[data-home],[data-copy],[data-back],.brand');
  if (!t) return;
  if (t.matches('[data-try]')) { e.preventDefault(); analyze(t.dataset.try); }
  else if (t.matches('[data-demo]')) { e.preventDefault(); runDemo(+t.dataset.demo); }
  else if (t.matches('[data-home]') || t.matches('.brand')) { e.preventDefault(); running++; const home = SERVER ? '/' : location.pathname; if (location.hash) history.pushState(null, '', home); try { history.replaceState(null, '', home); } catch (x) {} viewHome(); }
  else if (t.matches('[data-back]')) { e.preventDefault(); if (ghLegalBack && /^#(terminos|privacidad)$/.test(location.hash)) { ghLegalBack = false; location.hash = 'usar-mi-github'; } else if (lastView) { const v = lastView; lastView = null; history.pushState(null, '', location.pathname + location.search); app.innerHTML = v; window.scrollTo(0, 0); } else { history.pushState(null, '', location.pathname); viewHome(); } }
  else if (t.matches('[data-copy]')) {
    const v = t.dataset.copy; const done = () => toast('Enlace copiado');
    const viejo = () => { const ta = document.createElement('textarea'); ta.value = v; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch (x) {} ta.remove(); done(); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(v).then(done, viejo); else viejo();
  }
});
// Al ir a una página de texto desde un resultado, guardamos el resultado para volver.
document.addEventListener('click', (e) => {
  const a = e.target.closest('a[href^="#"]'); if (!a || a.matches('[data-back]')) return;
  const h = a.getAttribute('href').slice(1);
  if (['terminos', 'privacidad', 'si-ya-lo-ejecutaste', 'como-funciona'].includes(h) && !location.hash) lastView = app.innerHTML;
  ghLegalBack = location.hash === '#usar-mi-github' && (h === 'terminos' || h === 'privacidad');
  if (h.startsWith('ya-analizados')) lastView = null;
}, true);
function toast(msg) { const d = document.createElement('div'); d.className = 'toast'; d.setAttribute('role', 'status'); d.textContent = msg; document.body.appendChild(d); setTimeout(() => d.remove(), 2200); }
window.addEventListener('hashchange', () => {
  const h = location.hash.slice(1);
  if (h) return route();
  if (lastView) { app.innerHTML = lastView; lastView = null; } else viewHome();
});
ghHeader(); ghArm();
if (!ghFromUrl()) { route(); ghRate(); }
// Cuántas consultas quedan desde esta conexión. Este pedido no gasta del límite de GitHub.
async function checkRate() {
  if (EMBED) return;
  try {
    const res = await fetch('https://api.github.com/rate_limit', { headers: { Accept: 'application/vnd.github+json' } });
    if (!res.ok) return;
    const j = await res.json(); const c = j && j.resources && j.resources.core;
    if (!c || typeof c.remaining !== 'number') return;
    const fresh = { remaining: c.remaining, limit: c.limit, reset: c.reset * 1000 };
    if (SERVER) localRate = fresh; else lastRate = Object.assign({}, lastRate, fresh);
    const el = $('#rl'); if (el && !el.parentNode.classList.contains('ghrl')) el.textContent = SERVER ? mixLine() : rateLine();
  } catch (e) { /* sin conexión: se ve el texto general */ }
}
checkRate();
}

// 21 dic: menú del celular, ejemplos de Inicio y cintas de la tarjeta de GitHub
(() => {
  const burger = document.getElementById('burger'), menu = document.getElementById('menu');
  const close = () => { if (!menu.classList.contains('open')) return; menu.classList.remove('open'); burger.setAttribute('aria-expanded', 'false'); burger.setAttribute('aria-label', 'Abrir el menú'); };
  burger.addEventListener('click', (e) => {
    e.stopPropagation();
    const open = !menu.classList.contains('open');
    menu.classList.toggle('open', open); burger.setAttribute('aria-expanded', String(open)); burger.setAttribute('aria-label', open ? 'Cerrar el menú' : 'Abrir el menú');
    if (open) { const a = menu.querySelector('a'); if (a) a.focus(); }
  });
  document.addEventListener('click', (e) => { if (!menu.contains(e.target)) close(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && menu.classList.contains('open')) { close(); burger.focus(); } });
  window.addEventListener('hashchange', close);
  // La página del encabezado que corresponde a la pantalla actual
  const mark = () => { const h = location.hash.replace(/^#/, '').split('?')[0]; menu.querySelectorAll('a').forEach((a) => { if (a.getAttribute('href') === '#' + h) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); }); };
  window.addEventListener('hashchange', mark); mark();
  document.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('#exb');
    if (b) { const x = document.getElementById('exs'); const open = x.hidden; x.hidden = !open; b.setAttribute('aria-expanded', String(open)); if (open) { const c = x.querySelector('button'); if (c) c.focus(); } return; }
    const t = e.target.closest && e.target.closest('.ghw .sinfx');
    if (t) { t.classList.add('pegada'); setTimeout(() => t.classList.remove('pegada'), 900); }
  });
})();
