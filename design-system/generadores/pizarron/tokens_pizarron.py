# Actualiza tokens.json y tokens.css a la paleta pizarrón y escribe pizarron.css + pizarron-filtros.svg
import json, re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import pizarron as P
from tableros import TOK

SRC = '/mnt/project-files/proyectos/ojito/design-system/'
OUT = '/home/user/sup/ds/'
os.makedirs(OUT, exist_ok=True)
d = json.load(open(SRC + 'tokens.json'))
uso = {k: u for _, items in TOK for k, v, u in items}
col = {}
for k, v in P.PAL.items():
    col[k] = {'value': v, 'uso': uso.get(k, '')}
col['placeholder'] = {'value': '#BCCDC2', 'uso': 'Texto de ejemplo dentro de los campos'}
d['color'] = col
d['board'] = {f'board-{v}': {'value': P.VAR[v][2], 'nombre': P.VAR[v][0], 'uso': P.VAR[v][1]} for v in P.VAR}
d['board']['_regla'] = 'La luz nunca pasa de #275641 (peor caso de contraste). Escritorio y celular de la misma pantalla usan el mismo. Ver FAMILIA en pizarron.py para qué pantalla usa cuál.'
d['boardPorPantalla'] = {k: f'board-{v}' for k, v in P.FAMILIA.items()}
d['shadow'] = {'overlay': '0 24px 60px rgba(0,0,0,.42)', 'card': '0 18px 40px rgba(0,0,0,.30)', 'search': '0 14px 40px rgba(0,0,0,.30)'}
d['scrim'] = 'rgba(9,24,18,.66)'
d['focus'] = {'outline': '2px solid ink', 'offset': 3}
d['textura'] = {
  'trazos': 'filter: url(#tz) en svg de trazos, marcas, logo, dibujos',
  'titulos': 'filter: url(#tzt) en h1, h2, h3, números (.num) e íconos (.ms)',
  'sinGrano': 'texto corrido, campos, botones y la tarjeta de GitHub (.gh)',
  'fondo': 'capa detrás del contenido: polvo (#polvo, opacidad .26) y nubes de borrador (#nube, opacidad .20) + 2 manchas radiales al 5-6 %',
  'restosBorrados': 'trazos viejos al 9 % con filter url(#tz) blur(1.6px); no van en Inicio ni en Usar mi GitHub',
  'cinta': 'la tarjeta de GitHub lleva dos tiras de cinta rgba(243,241,231,.6) en esquinas vacías (arriba a la izquierda y abajo a la derecha), nunca a los costados; al pasar el mouse se despegan y al tocarlas se pegan (.cinta)',
}
json.dump(d, open(OUT + 'tokens.json', 'w'), ensure_ascii=False, indent=1)

css = open(SRC + 'tokens.css').read()
a = css.index('  /* Color: paleta '); b = css.index('  /* Zona GitHub')
lines = ['  /* Color: paleta pizarrón */'] + [f"  --oj-{k}: {v['value']};  /* {v['uso']} */" for k, v in col.items()]
lines += ['  /* Fondos de pantalla: seis degradés */'] + [f"  --oj-board-{v}: {P.VAR[v][2]};  /* {P.VAR[v][0]} */" for v in P.VAR]
lines += ['  --oj-board: var(--oj-board-1);', '  --oj-scrim: rgba(9,24,18,.66);', '  --oj-shadow-card: 0 18px 40px rgba(0,0,0,.30);']
css = css[:a] + '\n'.join(lines) + '\n' + css[b:]
css = css.replace('--oj-shadow-overlay: 0 24px 60px rgba(28,33,80,.25);', '--oj-shadow-overlay: 0 24px 60px rgba(0,0,0,.42);')
open(OUT + 'tokens.css', 'w').write(css)

filtros = P.FILTERS.replace('SEED', '21')
open(OUT + 'pizarron-filtros.svg', 'w').write(filtros + '\n')
open(OUT + 'pizarron.css', 'w').write('''/* Pizarrón: textura de tiza. Requiere pizarron-filtros.svg pegado una vez al principio del <body>. */
body { background: var(--oj-board); background-attachment: scroll; color: var(--oj-ink); }
/* Capa de fondo: un div.oj-polvo como primer hijo de body (position: fixed o absolute, inset 0, z-index -1) */
.oj-polvo { position: fixed; inset: 0; z-index: -1; pointer-events: none; overflow: hidden; }
.oj-polvo svg { position: absolute; inset: 0; width: 100%; height: 100%; filter: none; }
/* en esa capa: <rect width="100%" height="100%" fill="#fff" filter="url(#nube)" opacity=".20"/> y otra igual con filter="url(#polvo)" opacity=".26" */
svg { filter: url(#tz); }
header svg, footer svg { filter: url(#tzt); }
h1, h2, h3, .num, .ms { filter: url(#tzt); }
.gh svg, .gh h3, .gh .ms, .sinfx, .sinfx svg, .oj-polvo svg { filter: none; }
.borr { filter: url(#tz) blur(1.6px); opacity: .09; }
input::placeholder, textarea::placeholder { color: var(--oj-placeholder); }
.gh { position: relative; box-shadow: var(--oj-shadow-card); }
/* Cinta: dos span.sinfx dentro de .gh, ver Superficie (Resultado) */
/* Cinta que se despega al pasar el mouse y se pega al tocarla */
.cinta { transition: transform .35s cubic-bezier(.2,.7,.2,1), box-shadow .35s; transform-origin: 20% 50%; cursor: pointer; }
.cinta:hover { transform: rotate(var(--r,0deg)) translateY(-6px) rotate(-7deg) scaleY(.92); box-shadow: 0 8px 12px rgba(0,0,0,.28); }
.cinta:active { transform: rotate(var(--r,0deg)); box-shadow: none; transition-duration: .12s; }
/* Una línea siempre: botones, campos y buscadores */
button { white-space: nowrap; }
input { white-space: nowrap; text-overflow: ellipsis; }
h1, h2, h3 { text-wrap: balance; } p, li, label { text-wrap: pretty; }
/* CTA: sólido con sombra; secundario: sin fondo, borde de tiza de 2 por dentro */
.cta { box-shadow: 0 8px 20px rgba(0,0,0,.28); }
/* Casillas de términos y privacidad: cuadrado formal, sin grano */
input[type=checkbox] { accent-color: #F3F1E7; color-scheme: light; filter: none; }
/* Detalle de una señal: velo, hoja que sube y contenido que entra después */
@keyframes ojVelo { from { opacity: 0 } to { opacity: 1 } }
@keyframes ojHoja { from { opacity: 0; transform: translateY(28px) scale(.985) } to { opacity: 1; transform: none } }
@keyframes ojEntra { from { opacity: 0; transform: translateY(10px) } to { opacity: 1; transform: none } }
.ojvelo { animation: ojVelo .4s cubic-bezier(.2,.7,.2,1) both; }
.ojhoja { animation: ojHoja .55s cubic-bezier(.2,.7,.2,1) .12s both; }
.ojhoja > * { animation: ojEntra .45s cubic-bezier(.2,.7,.2,1) both; animation-delay: calc(.38s + var(--i, 0) * .08s); }
@media (prefers-reduced-motion: reduce) { .cinta, .ojvelo, .ojhoja, .ojhoja > * { transition: none; animation: none; } }
@media (forced-colors: active) { svg, h1, h2, h3, .num, .ms { filter: none; } }
''')
print('ok', len(col), 'colores')
