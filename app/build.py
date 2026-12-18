"""Arma ojito.html: un solo archivo con tokens, estilos, dibujos, textos legales,
ejemplos, motor e interfaz. Uso: python3 build.py"""
import json, os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
OJ = os.path.dirname(HERE)
rd = lambda *p: open(os.path.join(*p), encoding='utf8').read()

tokens = rd(OJ, 'design-system', 'tokens.css')
styles = rd(HERE, 'src', 'styles.css')
engine = rd(HERE, 'src', 'engine.js')
app = rd(HERE, 'src', 'app.js')
eye = json.load(open(os.path.join(HERE, 'src', 'eye.json')))
demos = json.load(open(os.path.join(HERE, 'src', 'demos.json')))
marks = json.load(open(os.path.join(OJ, 'gen', 'marks.json')))
ring = json.load(open(os.path.join(OJ, 'gen', 'countring.json')))

COL = {'red': '#C2362B', 'ink': '#1C2150', 'muted': '#5F5E5A', 'ochre': '#A06F00'}
def fill(s):
    for k, v in COL.items(): s = s.replace('{{%s}}' % k, v)
    return s
marks = {k: [[t, fill(a)] for t, a in v] for k, v in marks.items()}

# Textos legales: borradores de la pestaña "Voz, tono y legales" del Doc.
raw = rd('/tmp/legal.txt') if os.path.exists('/tmp/legal.txt') else rd(HERE, 'src', 'legal.txt')
if os.path.exists('/tmp/legal.txt'):
    open(os.path.join(HERE, 'src', 'legal.txt'), 'w', encoding='utf8').write(raw)
lines = raw.split('\n')
def section(start, end):
    a = next(i for i, l in enumerate(lines) if l.strip() == start)
    b = next(i for i, l in enumerate(lines) if i > a and l.startswith(end))
    return lines[a + 1:b]
def parse(sec, title):
    # Las viñetas del Doc vienen como "- " en una línea y el texto en la siguiente.
    fixed = []
    for i, l in enumerate(sec):
        if l.strip() == '-': fixed.append('\x00'); continue
        fixed.append(l)
    out, ul, note = [], False, ''
    bullet = False
    for ln in fixed:
        if ln == '\x00': bullet = True; continue
        ln = ln.rstrip()
        if not ln: continue
        if ln.startswith('Borrador revisado'): note = ln; continue
        if ln == title: continue
        x = re.sub(r'\[([^\]]+)\]', r'<mark>\1</mark>', html.escape(ln, quote=False))
        if ln.startswith('### '):
            if ul: out.append('</ul>'); ul = False
            out.append('<h2>%s</h2>' % x[4:])
        elif bullet:
            if not ul: out.append('<ul>'); ul = True
            out.append('<li>%s</li>' % x); bullet = False
        else:
            if ul: out.append('</ul>'); ul = False
            out.append('<p>%s</p>' % x)
    if ul: out.append('</ul>')
    return {'title': title.replace(' de Ojito', ''), 'note': note, 'html': '\n'.join(out)}
LEGAL = {
    'terminos': parse(section('## Términos de uso', '## Política de privacidad'), 'Términos de uso de Ojito'),
    'privacidad': parse(section('## Política de privacidad', '## Decisiones tomadas'), 'Política de privacidad de Ojito'),
}

# Íconos usados, para pedir a Google Fonts solo esos.
src_all = app + engine
icons = set(re.findall(r"ms\('([a-z_]+)'", src_all)) | set(re.findall(r"icon: '([a-z_]+)'", src_all))
for v in [r"\['([a-z_]+)', '"]: icons |= set(re.findall(v, app))
icons |= {'book', 'visibility', 'fork_right', 'star', 'history', 'folder', 'draft', 'link', 'calendar_today', 'person', 'flag', 'info', 'error', 'help', 'folder_open', 'science'}
NOT_ICONS = {'no', 'sin', 'duda', 'alerta', 'oficial', 'parcial', 'parecido', 'terminos', 'privacidad'}
icons = sorted(i for i in icons if re.fullmatch(r'[a-z_]+', i) and i not in NOT_ICONS)
# Dos pedidos separados: con icon_names, Google recorta TODAS las familias del pedido a esas letras.
FONT_URLS = ['https://fonts.googleapis.com/css2?family=Bitter:wght@700;800&family=Chivo:wght@400;700&display=swap',
             'https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,400,0,0&icon_names=' + ','.join(icons) + '&display=block']

data = {'marks': marks, 'ring': ring, 'eye': {'logo': eye['logo'], 'anim': eye['anim']}, 'demos': demos, 'legal': LEGAL}
data_js = 'window.OJ=' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + ';'

def page_html(fonts_head, extra_head='', extra_body='', mode_js=''):
    return f'''<!DOCTYPE html>
<html lang="es-AR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ojito · Antes de bajar un repo, echale un ojito</title>
<meta name="claude:search" content="Ojito revisa repos públicos de GitHub y busca señales de que puedan hacer daño, sin bajar ni ejecutar el código. Pegás el enlace de un repo y devuelve un veredicto dibujado a mano, las señales encontradas y qué hacer. Es un auditor o detector de repos maliciosos, con aspecto de hoja corregida por un docente.">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#F5F3EE">
{fonts_head}{extra_head}
<style>
{tokens}
{styles}
{chr(10).join(eye['kf']) if isinstance(eye['kf'], list) else eye['kf']}
</style>
</head>
<body>
<a class="sr" href="#app">Ir al contenido</a>
<header class="top"><div class="wrap"><a class="brand" href="#" aria-label="Ojito, ir al inicio">{eye['logo']}<span>Ojito</span></a><span class="grow"></span><span class="small muted">Prototipo</span></div></header>
<main id="app" tabindex="-1"><div class="wrap"><p>Cargando Ojito…</p></div></main>
{'<div id="ts" class="wrap" style="display:flex;justify-content:center"></div>' if mode_js else ''}
<footer class="foot"><div class="wrap"><p class="muted" style="max-width:520px;margin:0">Ojito es una ayuda para decidir, no una garantía. Revisamos lo que se puede ver desde afuera del repo.</p><nav aria-label="Pie"><a href="#terminos">Términos</a><a href="#privacidad">Privacidad</a><a href="#si-ya-lo-ejecutaste">Si ya lo ejecutaste</a></nav></div></footer>
<script>{mode_js}{data_js}</script>
<script>{engine}</script>
{extra_body}<script>{app}</script>
{'<script src="https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&amp;onload=ojitoTurnstileListo" async defer></script>' if mode_js else ''}
</body>
</html>
'''
GOOGLE_HEAD = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
               + ''.join(f'<link rel="stylesheet" href="{html.escape(u)}">' for u in FONT_URLS))

# 1) ojito.html: un solo archivo, consulta GitHub desde el navegador.
page = page_html(GOOGLE_HEAD)
open(os.path.join(HERE, 'ojito.html'), 'w', encoding='utf8').write(page)
print('ojito.html', round(len(page.encode()) / 1024), 'KB ·', len(icons), 'íconos')

# 2) sitio/: la versión para publicar en el Worker (deploy/). Consulta al servidor de Ojito
#    (/api/analizar), usa Turnstile y sirve las fuentes desde el propio sitio.
#    Uso: python3 build.py --sitio   (TURNSTILE_SITE_KEY=... para la clave real)
import sys
if '--sitio' in sys.argv:
    import urllib.request
    SITIO = os.path.join(HERE, 'sitio'); FONTS = os.path.join(SITIO, 'fonts')
    os.makedirs(FONTS, exist_ok=True)
    for f in os.listdir(FONTS): os.remove(os.path.join(FONTS, f))
    UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60).read()
    css = '\n'.join(get(u).decode('utf8') for u in FONT_URLS)
    seen = {}
    def local(m):
        url = m.group(1)
        if url not in seen:
            name = 'f%02d.woff2' % len(seen)
            open(os.path.join(FONTS, name), 'wb').write(get(url))
            seen[url] = name
        return 'url(/fonts/%s)' % seen[url]
    css = re.sub(r'url\((https://fonts\.gstatic\.com/[^)]+)\)', local, css)
    css = re.sub(r'/\*.*?\*/\s*', '', css, flags=re.S)
    open(os.path.join(FONTS, 'fuentes.css'), 'w', encoding='utf8').write(css)
    api_js = rd(OJ, 'deploy', 'cliente', 'ojito-api.js')
    key = os.environ.get('TURNSTILE_SITE_KEY', '1x00000000000000000000AA')  # clave de prueba oficial: siempre aprueba
    mode_js = 'window.OJ_MODE=' + json.dumps({'server': True, 'turnstileKey': key}) + ';'
    site = page_html('<link rel="stylesheet" href="/fonts/fuentes.css">', mode_js=mode_js,
                     extra_body='<script>' + api_js + '</script>\n')
    assert 'fonts.googleapis' not in site and 'fonts.gstatic' not in site
    open(os.path.join(SITIO, 'index.html'), 'w', encoding='utf8').write(site)
    print('sitio/index.html', round(len(site.encode()) / 1024), 'KB ·', len(seen), 'fuentes · Turnstile', 'de prueba' if key.startswith('1x0000') else 'real')
