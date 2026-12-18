/*
 * Pruebas de regresión con dos repos que Mariano probó el 17 de diciembre de 2026.
 *
 * Desde este entorno no hay acceso a la API de GitHub, así que los datos están
 * armados a mano a partir de sus capturas de pantalla (números, fechas, señales
 * que mostró Ojito). El texto del README, los nombres de archivos de Releases y
 * el ritmo día por día de las estrellas son DATOS DE PRUEBA aproximados.
 * También repasa los 8 ejemplos de demos.json.
 *
 * Uso: node tests/casos-reales.js
 */
const E = require('../src/engine.js');
const demos = require('../src/demos.json');
const NOW = '2026-12-17T17:30:00Z';
const ago = (n) => new Date(Date.parse(NOW) - n * 86400000).toISOString();
const wk = Math.floor(Date.parse(NOW) / 1000 / 604800) * 604800;
let fails = 0;
const ok = (cond, msg) => { console.log((cond ? 'OK   ' : 'FALLA') + ' ' + msg); if (!cond) fails++; };

function repoData(o) {
  return {
    owner: o.owner, failed: {}, catalog: E.CATALOG_VERSION,
    repo: Object.assign({ owner: o.owner, fullName: `${o.owner}/${o.name}`, topics: [], fork: false, parent: null, archived: false,
      defaultBranch: 'main', pushedAt: ago(0), size: 1000, license: 'MIT', htmlUrl: `https://github.com/${o.owner}/${o.name}` }, o.repo),
    account: o.account, tree: { paths: o.paths, truncated: false }, readme: { path: 'README.md', text: o.readme },
    configs: [], commits: [], releases: o.releases, lookalikes: [], starHistory: o.starHistory,
  };
}
const codePaths = (n, dir) => Array.from({ length: n }, (_, i) => `${dir}/m${i}.ts`);

// --- walidboulanouar/freefall: 24 mil estrellas, 4.372 forks y 87 seguidores en 2 días
const freefall = repoData({
  owner: 'walidboulanouar', name: 'freefall',
  repo: { name: 'freefall', description: 'The #1 open-source alternative to OpenAI Skydive', homepage: 'https://freefall.run',
    stars: 24000, forks: 4372, watchers: 87, createdAt: '2026-12-14T21:00:00Z', ownerType: 'User' },
  account: { login: 'walidboulanouar', type: 'User', createdAt: '2020-10-01T00:00:00Z', verified: false },
  paths: ['README.md', 'package.json', ...codePaths(761, 'src')],
  readme: '# Freefall\n\nThe #1 open-source alternative.\n\n## Install\n\n```\ncurl -fsSL https://freefall.run/install.sh | bash\n```\n',
  releases: [{ tag: 'v1.0.0', name: 'v1.0.0', body: '', assets: [
    'Freefall-Setup-1.0.0.exe', 'Freefall-1.0.0.dmg', 'Freefall-1.0.0-arm64.dmg', 'Freefall-1.0.0.AppImage', 'freefall_1.0.0_amd64.deb',
    'Freefall-1.0.0-win.zip', 'Freefall-1.0.0-mac.zip', 'latest.yml', 'latest-mac.yml', 'latest-linux.yml', 'checksums.txt'].map((name) => ({ name, size: 1e8 })) }],
  starHistory: [{ week: wk, total: 23500, days: [0, 0, 0, 0, 0, 0, 0].map((_, i) => [0, 6, 9000, 9500, 4500, 400, 94][i]) },
    { week: wk - 604800, total: 0, days: [0, 0, 0, 0, 0, 0, 0] }],
});
const rf = E.evaluate(freefall, { now: NOW });
ok(rf.verdict === 'no', `freefall: veredicto "no" (dio "${rf.verdict}")`);
ok(rf.signals.some((s) => s.id === 'combo-stars-run' && s.sev === 'grave'), 'freefall: señal grave combinada de estrellas infladas y algo para ejecutar');
ok(/cuentas viejas/.test((rf.signals.find((s) => s.id === 'combo-stars-run') || {}).text || ''), 'freefall: la cuenta vieja no compensa');
ok(/casi nadie lo sigue/.test((rf.signals.find((s) => s.id === 'star-burst') || {}).text || ''), 'freefall: los pocos seguidores aparecen como dato de apoyo');
ok(!rf.signals.some((s) => /En un repo nuevo o con poca historia/.test(s.text)), 'freefall: el ejecutable usa los datos del repo, no un texto genérico');

// Sin historial de estrellas (si falla ese pedido), la velocidad sola alcanza para la combinación
const sinHist = Object.assign({}, freefall, { starHistory: null, failed: { stars: 'rate-limit' } });
ok(E.evaluate(sinHist, { now: NOW }).verdict === 'no', 'freefall sin historial de estrellas: sigue siendo "no"');

// Un repo nuevo que se hizo viral pero no trae nada para ejecutar: dudas, no riesgo
const viral = repoData({ owner: 'alguien', name: 'lista', repo: { name: 'lista', description: 'Una lista', homepage: '', stars: 8000, forks: 300, watchers: 120, createdAt: ago(5), ownerType: 'User' },
  account: { login: 'alguien', type: 'User', createdAt: ago(3000), verified: false }, paths: ['README.md', ...codePaths(40, 'src')], readme: '# Lista\n', releases: [], starHistory: null });
ok(E.evaluate(viral, { now: NOW }).verdict === 'duda', 'repo viral sin ejecutables: "duda", no "no"');

// --- pingdotgg/t3code: organización verificada, 104 mil estrellas, 10 meses
const t3 = repoData({
  owner: 'pingdotgg', name: 't3code',
  repo: { name: 't3code', description: 'T3 Code', homepage: 'https://t3.codes', stars: 104000, forks: 8000, watchers: 600, createdAt: ago(305), ownerType: 'Organization' },
  account: { login: 'pingdotgg', type: 'Organization', createdAt: ago(1850), verified: true },
  paths: ['README.md', 'package.json', '.claude/settings.json', ...codePaths(285, 'apps')],
  readme: '# T3 Code\n\n```\ncurl -fsSL https://t3.codes/install.sh | sh\n```\n',
  releases: [{ tag: 'v0.9.0', name: 'v0.9.0', body: '', assets: ['T3-Code-Setup.exe', 'T3-Code.dmg', 'T3-Code.AppImage'].map((name) => ({ name, size: 1e8 })) }],
  starHistory: Array.from({ length: 30 }, (_, i) => ({ week: wk - i * 604800, total: 2100, days: [300, 300, 300, 300, 300, 300, 300] })),
});
const rt = E.evaluate(t3, { now: NOW });
ok(rt.verdict === 'oficial', `t3code: veredicto "oficial" (dio "${rt.verdict}")`);
ok(rt.leves === 0 && rt.graves === 0, `t3code: sin señales (dio ${rt.graves} graves y ${rt.leves} leves)`);
ok(['command-own', 'exe-established', 'ai-config'].every((id) => rt.notes.some((n) => n.id === id)), 't3code: el instalador, los ejecutables y la config de IA van como datos');
ok(rt.notes.every((n) => !/más de un año/.test(n.text)), 't3code: el dato de los ejecutables no dice "más de un año"');

// --- Los 8 ejemplos
const esperado = { 'anthropics/anthropic-sdk-python': 'oficial', 'sharkdp/bat': 'sin', 'gamer-tools-x/fortnite-aimbot': 'no', 'vsc0de-team/vsc0de': 'parecido',
  'devhelper22/colorz-utils': 'no', 'bigcorp/editor': 'alerta', 'ana-dev/mi-primer-cli': 'duda', 'ana-dev/utilidades': 'parcial' };
for (const d of demos) {
  const r = E.evaluate(d.data, { now: d.now });
  ok(r.verdict === esperado[d.full], `ejemplo ${d.full}: ${r.verdict} (esperado ${esperado[d.full]})`);
}
console.log(fails ? `\n${fails} fallas` : '\nTodo bien');
process.exit(fails ? 1 : 0);
