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
# El ojo animado en tiza: trazo blanco tiza y el brillo de la pupila del color del panel (como en la Superficie).
eye['anim'] = eye['anim'].replace('#1C2150', '#F3F1E7').replace('#FFFFFF', '#1A4234')
# El ojo animado vive en el encabezado (corrección del 21 dic): una copia sin texto para lectores de pantalla.
eye['head'] = eye['anim'].replace('class="eye-anim"', 'class="eye-anim hd-eye"', 1).replace('role="img" aria-label="Ojito está revisando el repo"', 'aria-hidden="true"', 1)
pizarron_css = rd(OJ, 'design-system', 'pizarron.css')
pizarron_svg = rd(OJ, 'design-system', 'pizarron-filtros.svg').strip()
# Capa de fondo: nube y polvo de tiza, dos manchas de borrador y restos borrados (ocultos en Inicio).
BORR = [('M4 14c14-10 22 8 36 0s22-10 36 0 22 8 36 0 22-10 36 0 16 6 18 2', 170, 24, 4, '3%', '22%', -8),
        ('M8 20C8 6 36 4 36 21c0 12-16 15-16 30', 44, 74, 5, '90%', '36%', -3),
        ('M4 12C40 6 90 6 146 10', 150, 20, 4, '5%', '62%', 2),
        ('M6 32L24 50L64 8', 70, 60, 4, '92%', '76%', 7),
        ('M62 8C30 4 6 20 6 44c0 22 22 38 50 38 30 0 50-17 48-40C102 20 82 8 52 10', 110, 90, 4, '84%', '6%', 12)]
POLVO = ('<div class="oj-polvo" aria-hidden="true"><svg aria-hidden="true"><rect width="100%" height="100%" fill="#fff" filter="url(#nube)" opacity="0.20"></rect>'
         '<rect width="100%" height="100%" fill="#fff" filter="url(#polvo)" opacity="0.26"></rect></svg>'
         '<i class="mancha m1"></i><i class="mancha m2"></i>'
         + ''.join(f'<svg class="borr" width="{int(w*1.3)}" height="{int(h*1.3)}" viewBox="0 0 {w} {h}" aria-hidden="true" style="left:0;top:0;translate:{x[:-1]}vw {y[:-1]}vh;width:{int(w*1.3)}px;height:{int(h*1.3)}px;transform:rotate({r}deg)">'
                   f'<path d="{d}" fill="none" stroke="#F3F1E7" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
                   for d, w, h, sw, x, y, r in BORR) + '</div>')
demos = json.load(open(os.path.join(HERE, 'src', 'demos.json')))
marks = json.load(open(os.path.join(OJ, 'gen', 'marks.json')))
ring = json.load(open(os.path.join(OJ, 'gen', 'countring.json')))

# Pizarrón (21 dic): las marcas van en tiza. #A06F00 era el ocre fijo de los dibujos viejos.
COL = {'red': '#FFB4A8', 'ink': '#F3F1E7', 'muted': '#CCD8CF', 'ochre': '#F6C27A'}
def fill(s):
    for k, v in COL.items(): s = s.replace('{{%s}}' % k, v)
    return s.replace('#A06F00', COL['ochre'])
marks = {k: [[t, fill(a)] for t, a in v] for k, v in marks.items()}
# Tizas nuevas del 21 dic: verde para Sin señales, celeste para Es el repo oficial.
TIZA = {'sin': '#B5E3A0', 'oficial': '#A8D4F7'}
marks = {k: [[t, a.replace(COL['ink'], TIZA[k]) if k in TIZA else a] for t, a in v] for k, v in marks.items()}

# Textos legales: copia de legales-ojito.md (la fuente) en src/legal.txt, en markdown.
raw = rd(HERE, 'src', 'legal.txt')
lines = raw.split('\n')
def section(start, end=None):
    a = next(i for i, l in enumerate(lines) if l.strip() == start)
    b = next((i for i, l in enumerate(lines) if i > a and end and l.startswith(end)), len(lines))
    return lines[a + 1:b]
def inline(t):
    """Markdown de una línea a HTML. Los corchetes de afuera (lo que falta completar) van resaltados;
    [Política de privacidad] y [Términos de uso] pasan a ser enlaces."""
    # Enlaces en markdown [texto](https://…): se guardan aparte para que los corchetes no se lean como "falta completar".
    links = []
    def keep(m):
        links.append((m.group(1), m.group(2))); return '\x00%d\x00' % (len(links) - 1)
    t = re.sub(r'\[([^\[\]]+)\]\((https://[^)\s]+)\)', keep, t)
    # Direcciones sueltas (https://…) también pasan a ser enlaces; el punto final no es parte de la dirección.
    def bare(m):
        u = m.group(0).rstrip('.,;:'); links.append((u, u)); return '\x00%d\x00' % (len(links) - 1) + m.group(0)[len(u):]
    t = re.sub(r'https://[^\s)\]<]+', bare, t)
    t = t.replace('\\[', '[').replace('\\]', ']').replace('&#91;', '[').replace('&#93;', ']')
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = t.replace('[Política de privacidad]', '<a href="#privacidad">Política de privacidad</a>')
    t = t.replace('[Términos de uso]', '<a href="#terminos">Términos de uso</a>')
    out, depth = [], 0
    for ch in t:
        if ch == '[':
            out.append('<mark>' if depth == 0 else '['); depth += 1
        elif ch == ']' and depth:
            depth -= 1; out.append('</mark>' if depth == 0 else ']')
        else: out.append(ch)
    res = ''.join(out) + '</mark>' * (1 if depth else 0)
    return re.sub('\x00(\\d+)\x00', lambda m: '<a href="%s" rel="noopener">%s</a>' % (html.escape(links[int(m.group(1))][1]), html.escape(links[int(m.group(1))][0], quote=False)), res)
def parse(sec, title):
    out, ul, note = [], False, ''
    for ln in sec:
        ln = ln.rstrip()
        if not ln.strip(): continue
        if ln.startswith('*Borrador') and ln.endswith('*'):
            # La nota del borrador, sin la parte interna (de dónde sale la estructura).
            parts = [x.strip() for x in re.split(r'(?<=\.)\s+', ln.strip('*')) if 'UN/COVER' not in x]
            note = ' '.join(parts).replace('entre corchetes', 'marcado en amarillo')
            continue
        if ln.strip('*') == title: continue
        if ln.startswith('### '):
            if ul: out.append('</ul>'); ul = False
            out.append('<h2>%s</h2>' % inline(ln[4:]))
        elif ln.startswith('- '):
            if not ul: out.append('<ul>'); ul = True
            out.append('<li>%s</li>' % inline(ln[2:]))
        else:
            if ul: out.append('</ul>'); ul = False
            out.append('<p>%s</p>' % inline(ln))
    if ul: out.append('</ul>')
    return {'title': title.replace(' de Ojito', ''), 'note': note, 'html': '\n'.join(out)}
LEGAL = {
    'terminos': parse(section('## Términos de uso', '## Política de privacidad'), 'Términos de uso de Ojito'),
    'privacidad': parse(section('## Política de privacidad', '## '), 'Política de privacidad de Ojito'),
}

# Íconos usados, para pedir a Google Fonts solo esos.
src_all = app + engine
icons = set(re.findall(r"ms\('([a-z_]+)'", src_all)) | set(re.findall(r"icon: '([a-z_]+)'", src_all))
for v in [r"\['([a-z_]+)', '"]: icons |= set(re.findall(v, app))
icons |= {'menu', 'search', 'link', 'check', 'data_object', 'expand_more', 'fact_check', 'open_in_new', 'arrow_forward', 'book', 'visibility', 'fork_right', 'star', 'history', 'folder', 'draft', 'link', 'calendar_today', 'person', 'flag', 'info', 'error', 'help', 'folder_open', 'science'}
# Usar mi GitHub (íconos que app.js pasa en variables)
icons |= {'check_circle', 'block', 'timer_off', 'logout', 'hourglass_empty', 'speed', 'public', 'lock', 'timer', 'history_toggle_off', 'refresh', 'login', 'task_alt', 'account_circle', 'bolt'}
NOT_ICONS = {'no', 'sin', 'duda', 'alerta', 'oficial', 'parcial', 'parecido', 'terminos', 'privacidad'}
icons = sorted(i for i in icons if re.fullmatch(r'[a-z_]+', i) and i not in NOT_ICONS)
# Dos pedidos separados: con icon_names, Google recorta TODAS las familias del pedido a esas letras.
FONT_URLS = ['https://fonts.googleapis.com/css2?family=Bitter:wght@700;800&family=Chivo:wght@400;700&display=swap',
             'https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,400,0,0&icon_names=' + ','.join(icons) + '&display=block']

# Íconos del sitio (design-system/iconos). El favicon va adentro de la página como data URI,
# así funciona en ojito.html y en el sitio sin archivos aparte.
import base64
ICONOS = os.path.join(OJ, 'design-system', 'iconos')
b64 = lambda f: base64.b64encode(open(os.path.join(ICONOS, f), 'rb').read()).decode()
ICON_HEAD = (f'<link rel="icon" href="data:image/svg+xml;base64,{b64("favicon.svg")}" type="image/svg+xml">\n'
             f'<link rel="icon" href="data:image/png;base64,{b64("favicon-32.png")}" sizes="32x32" type="image/png">\n')
SHARE_DESC = 'Antes de bajar un repo, echale un ojito. Pegá el enlace de GitHub y te decimos, en palabras simples, si tiene señales de esconder algo dañino.'
# SEO (22 dic): descripción para Google, dirección canónica y datos estructurados (WebApplication).
SITE_URL = 'https://ojito.marianofedel.com.ar/'
SEO_DESC = 'Revisá gratis si un repo público de GitHub tiene señales de ser malicioso antes de bajarlo o ejecutarlo. Pegá el enlace y te lo explicamos en palabras simples.'
SEO_LD = json.dumps({'@context': 'https://schema.org', '@type': 'WebApplication', 'name': 'Ojito', 'url': SITE_URL,
    'description': SEO_DESC, 'inLanguage': 'es-AR', 'applicationCategory': 'SecurityApplication', 'operatingSystem': 'Web',
    'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'ARS'},
    'author': {'@type': 'Person', 'name': 'Mariano Fedel', 'url': 'https://marianofedel.com.ar'}}, ensure_ascii=False)
SITE_HEAD = (f'<meta name="description" content="{html.escape(SEO_DESC)}">\n<link rel="canonical" href="{SITE_URL}">\n'
             f'<meta property="og:url" content="{SITE_URL}"><meta property="og:type" content="website">\n'
             f'<script type="application/ld+json">{SEO_LD}</script>\n'
             '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<link rel="manifest" href="/site.webmanifest">\n'
             '<meta property="og:title" content="Ojito · Antes de bajar un repo, echale un ojito">\n'
             f'<meta property="og:description" content="{html.escape(SHARE_DESC)}">\n'
             '<meta property="og:image" content="https://ojito.marianofedel.com.ar/compartir/compartir-general.png">\n'
             '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
             '<meta property="og:site_name" content="Ojito"><meta property="og:locale" content="es_AR">\n'
             '<meta name="twitter:card" content="summary_large_image">\n')

GH_LOGO = re.search(r"const GH_LOGO = '([^']+)';", app).group(1)
GHH_INICIAL = f'<button class="ghb" type="button" data-gh>{GH_LOGO}<span class="lg">Entrar con GitHub</span><span class="sm">Entrar</span></button>'
data = {'marks': marks, 'ring': ring, 'eye': {'logo': eye['logo'], 'anim': eye['anim']}, 'demos': demos, 'legal': LEGAL}
data_js = 'window.OJ=' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + ';'

def page_html(fonts_head, extra_head='', extra_body='', mode_js=''):
    return f'''<!DOCTYPE html>
<html lang="es-AR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ojito · Antes de bajar un repo, echale un ojito</title>
<meta name="claude:search" content="Ojito revisa repos públicos de GitHub y busca señales de que puedan hacer daño, sin bajar ni ejecutar el código. Pegás el enlace de un repo y devuelve un veredicto dibujado a mano, las señales encontradas y qué hacer. Es un auditor o detector de repos maliciosos, con aspecto de pizarrón, como las correcciones en tiza de un docente.">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#1F4A3B">
{ICON_HEAD}{fonts_head}{extra_head}
<style>
{tokens}
{styles}
{pizarron_css}
{chr(10).join(eye['kf']) if isinstance(eye['kf'], list) else eye['kf']}
</style>
</head>
<body data-board="1" data-pantalla="inicio">
{pizarron_svg}
{POLVO}
<a class="sr" href="#app">Ir al contenido</a>
<header class="top"><div class="hd">
<a class="brand" href="#" aria-label="Ojito, ir al inicio">{eye['head']}</a>
<nav class="topnav" id="menu" aria-label="Principal"><a href="#ya-analizados">Ya analizados</a><a href="#como-funciona">Cómo funciona</a></nav>
<div class="hdr"><form class="hsearch" id="hs" role="search" novalidate><label for="hsu" class="sr">Enlace de otro repo</label><span class="ms" aria-hidden="true">link</span><input id="hsu" type="text" inputmode="url" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Pegá el enlace de otro repo"><button type="submit" aria-label="Revisar"><span class="ms" aria-hidden="true">search</span></button></form><a class="hlupa" href="#" data-home aria-label="Revisar otro repo"><span class="ms" aria-hidden="true">search</span></a><div class="ghh" id="ghh">{GHH_INICIAL}</div>{'' if mode_js else '<span class="proto small muted">Prototipo</span>'}<button class="burger" type="button" id="burger" aria-expanded="false" aria-controls="menu" aria-label="Abrir el menú"><span class="ms" aria-hidden="true">menu</span></button></div>
</div></header>
<main id="app" tabindex="-1"><div class="wrap cargando"><p>Cargando Ojito…</p></div></main>
{'<div id="ts" class="wrap" style="display:flex;justify-content:center"></div>' if mode_js else ''}
<footer class="foot"><div class="wrap fcol"><span class="feye" aria-hidden="true">{eye['logo']}</span><p>© 2026 Mariano Fedel · <a href="https://marianofedel.com.ar" rel="noopener">marianofedel.com.ar</a></p><nav aria-label="Pie"><a href="#como-funciona">Cómo funciona</a><a href="#terminos">Términos</a><a href="#privacidad">Privacidad</a></nav></div></footer>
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
#    Uso: python3 build.py --sitio   (usa la clave real de Turnstile; TURNSTILE_SITE_KEY=1x00000000000000000000AA para probar fuera del subdominio)
import sys
if '--sitio' in sys.argv:
    import urllib.request
    SITIO = os.path.join(HERE, 'sitio'); FONTS = os.path.join(SITIO, 'fonts')
    os.makedirs(FONTS, exist_ok=True)
    UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60).read()
    # Primero se baja todo a memoria; si Google Fonts no responde, se usan las fuentes que ya están en sitio/fonts/.
    try:
        css = '\n'.join(get(u).decode('utf8') for u in FONT_URLS)
        seen, files = {}, {}
        def local(m):
            url = m.group(1)
            if url not in seen:
                seen[url] = 'f%02d.woff2' % len(seen); files[seen[url]] = get(url)
            return 'url(/fonts/%s)' % seen[url]
        css = re.sub(r'url\((https://fonts\.gstatic\.com/[^)]+)\)', local, css)
        css = re.sub(r'/\*.*?\*/\s*', '', css, flags=re.S)
        for f in os.listdir(FONTS): os.remove(os.path.join(FONTS, f))
        for name, b in files.items(): open(os.path.join(FONTS, name), 'wb').write(b)
        open(os.path.join(FONTS, 'fuentes.css'), 'w', encoding='utf8').write(css)
    except OSError as e:
        print('Google Fonts no respondió (%s): uso las fuentes guardadas en sitio/fonts/' % e)
        css = rd(FONTS, 'fuentes.css')
        seen = {f: f for f in os.listdir(FONTS) if f.endswith('.woff2')}
    api_js = rd(OJ, 'deploy', 'cliente', 'ojito-api.js')
    key = os.environ.get('TURNSTILE_SITE_KEY', '0x4AAAAAAG25Pk7JtXEfE6HB')  # clave pública del widget de ojito.marianofedel.com.ar (modo invisible)
    mode_js = 'window.OJ_MODE=' + json.dumps({'server': True, 'turnstileKey': key}) + ';'
    import shutil
    for f in ['favicon.svg', 'favicon.ico', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'site.webmanifest']:
        shutil.copy(os.path.join(ICONOS, f), os.path.join(SITIO, f))
    shutil.copytree(os.path.join(ICONOS, 'compartir'), os.path.join(SITIO, 'compartir'), dirs_exist_ok=True)
    def pick(block):
        latin = 'U+0000-00FF' in block
        return ('Material Symbols' in block) or (latin and ("'Bitter'" in block and '800' in block or "'Chivo'" in block and '400' in block))
    pre = []
    for block in re.findall(r'@font-face\s*\{[^}]*\}', css):
        f = re.search(r'url\((/fonts/[^)]+)\)', block).group(1)
        if pick(block) and f not in pre: pre.append(f)
    PRELOAD = ''.join(f'<link rel="preload" href="{f}" as="font" type="font/woff2" crossorigin>' for f in pre)
    site = page_html(PRELOAD + '\n<style>' + css + '</style>', extra_head=SITE_HEAD, mode_js=mode_js,
                     extra_body='<script>' + api_js + '</script>\n')
    # En el sitio el favicon va como archivo (22 dic): la página pesa unos 14 KB menos y el navegador lo guarda aparte.
    # Rendimiento (22 dic): el código va en /ojito.js con defer, en el mismo orden que antes. Así la página se dibuja
    # ("Cargando Ojito…", encabezado y fondo) sin esperar a que el navegador lea y ejecute todo el código.
    inline = f'<script>{mode_js}{data_js}</script>\n<script>{engine}</script>\n<script>{api_js}</script>\n<script>{app}</script>'
    assert site.count(inline) == 1
    site = site.replace(inline, '<script src="/ojito.js" defer></script>')
    js = '\n;\n'.join([mode_js + data_js, engine, api_js, app]) + '\n'
    open(os.path.join(SITIO, 'ojito.js'), 'w', encoding='utf8').write(js)
    # Turnstile después de ojito.js (defer respeta el orden), así ojitoTurnstileListo ya existe cuando carga.
    site = site.replace('onload=ojitoTurnstileListo" async defer>', 'onload=ojitoTurnstileListo" defer>')
    site = site.replace(ICON_HEAD, '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<link rel="icon" href="/favicon.ico" sizes="32x32">\n', 1)
    assert 'fonts.googleapis' not in site and 'fonts.gstatic' not in site
    open(os.path.join(SITIO, 'index.html'), 'w', encoding='utf8').write(site)
    # Para buscadores (22 dic): robots.txt deja pasar todo menos /api/ y avisa dónde está el mapa del sitio.
    import datetime
    open(os.path.join(SITIO, 'robots.txt'), 'w', encoding='utf8').write(f'User-agent: *\nDisallow: /api/\n\nSitemap: {SITE_URL}sitemap.xml\n')
    open(os.path.join(SITIO, 'sitemap.xml'), 'w', encoding='utf8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{SITE_URL}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n</urlset>\n')
    print('sitio/index.html', round(len(site.encode()) / 1024), 'KB ·', len(seen), 'fuentes · Turnstile', 'de prueba' if key.startswith('1x0000') else 'real')
