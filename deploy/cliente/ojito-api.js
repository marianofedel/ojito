/*
 * Ojito · cliente de la API del Worker (para cuando se publique).
 *
 * Reemplaza a OjitoEngine.collect() + evaluate() en el navegador: el análisis
 * pasa a hacerlo el servidor con el token de Ojito. La pantalla Analizando
 * sigue igual, porque onStep recibe los mismos pasos que daba collect().
 *
 * Uso:
 *   const r = await OjitoAPI.analizar('dueño/repo', { turnstile, onStep });
 *   r.guardado  → true si vino de la base (analizado hace menos de 24 h)
 *   r.data      → solo en análisis nuevos: lo mismo que devolvía collect()
 *   r.view      → solo en guardados: { repo, account, tree: { count } }
 *   r.result    → lo mismo que devolvía evaluate()
 * Si falla, tira un error con .kind igual que el motor ('rate-limit', 'not-found', 'turnstile', ...).
 */
(function (root) {
  'use strict';
  class APIError extends Error { constructor(kind, extra) { super(kind); this.kind = kind; Object.assign(this, extra || {}); } }

  async function analizar(repo, opts = {}) {
    const onStep = opts.onStep || (() => {});
    let res;
    try {
      res = await fetch('/api/analizar', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ repo, turnstile: opts.turnstile || '' }),
      });
    } catch (e) { throw new APIError('network'); }
    const type = res.headers.get('content-type') || '';
    if (!type.includes('ndjson')) {
      let body = {}; try { body = await res.json(); } catch (e) {}
      throw new APIError(body.error === 'field' ? body.kind : (body.error || 'other'), body);
    }
    const reader = res.body.getReader();
    const dec = new TextDecoder();
    let buf = '', fin = null;
    for (;;) {
      const { value, done } = await reader.read();
      if (value) buf += dec.decode(value, { stream: true });
      let i;
      while ((i = buf.indexOf('\n')) >= 0) {
        const line = buf.slice(0, i); buf = buf.slice(i + 1);
        if (!line.trim()) continue;
        const m = JSON.parse(line);
        if (m.t === 'paso') onStep(m.k, m.s, m.repo);
        else if (m.t === 'error') throw new APIError(m.kind);
        else if (m.t === 'fin') fin = m;
      }
      if (done) break;
    }
    if (!fin) throw new APIError('other');
    return fin;
  }

  async function resultado(owner, repo) {
    const r = await fetch(`/api/resultado/${encodeURIComponent(owner)}/${encodeURIComponent(repo)}`);
    if (r.status === 404) return null;
    if (!r.ok) throw new APIError('other');
    return r.json();
  }

  async function analizados(q) {
    const r = await fetch('/api/analizados' + (q ? '?q=' + encodeURIComponent(q) : ''));
    if (!r.ok) throw new APIError('other');
    return (await r.json()).items;
  }

  async function pedirRevision({ repo, mensaje, email, consiente, turnstile }) {
    const r = await fetch('/api/revision', {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ repo, mensaje, email, consiente: consiente === true, turnstile }),
    });
    if (r.ok) return true;
    let body = {}; try { body = await r.json(); } catch (e) {}
    throw new APIError(body.error === 'field' ? body.kind : (body.error || 'other'));
  }

  root.OjitoAPI = { analizar, resultado, analizados, pedirRevision, APIError };
})(typeof self !== 'undefined' ? self : this);
