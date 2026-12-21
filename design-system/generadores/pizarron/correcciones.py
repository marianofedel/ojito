# Correcciones de Mariano del 21/12 (vistas en el navegable en celular). Corre después de pizarron.py y tableros.py
import re, os, glob, sys, json
sys.path.insert(0, os.path.dirname(__file__))
D = '/home/user/sup/project/'

def rd(f): return open(D + f).read()
def wr(f, s): open(D + f, 'w').write(s)
def files(): return sorted(os.path.basename(p) for p in glob.glob(D + '*.dc.html'))
def is_cel(f): return f.endswith('-celular.dc.html')
def kind(f): return 'marca' if f.startswith('Marca') else 'sistema' if f.startswith('Sistema') else 'pantalla'

def matching(s, i, tag):
    """índice de fin del elemento <tag> que empieza en i"""
    depth = 0
    for m in re.finditer(r'<(/?)' + tag + r'\b[^>]*>', s[i:]):
        depth += -1 if m.group(1) else 1
        if depth == 0: return i + m.end()
    raise ValueError(tag)

GH = '<svg class="sinfx" width="SZ" height="SZ" viewBox="0 0 16 16" aria-hidden="true" style="flex: none"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"></path></svg>'
def gh(sz): return GH.replace('SZ', str(sz))

GLOBAL_CSS = '''
button{white-space:nowrap}
h1,h2,h3{text-wrap:balance}
p,li,summary,label,dd,td{text-wrap:pretty}
input,textarea{text-overflow:ellipsis}
input{white-space:nowrap}
.skip{position:absolute;left:-9999px}
summary{list-style:none}summary::-webkit-details-marker{display:none}
.cinta{transition:transform .35s cubic-bezier(.2,.7,.2,1),box-shadow .35s;transform-origin:20% 50%;cursor:pointer;pointer-events:auto}
.cinta:hover{transform:rotate(var(--r,0deg)) translateY(-6px) rotate(-7deg) scaleY(.92);box-shadow:0 8px 12px rgba(0,0,0,.28)}
.cinta:active{transform:rotate(var(--r,0deg));box-shadow:none;transition-duration:.12s}
@media (prefers-reduced-motion: reduce){.cinta,.cinta:hover{transition:none}}
.cta{box-shadow:0 8px 20px rgba(0,0,0,.28)}
'''
OVERLAY_CSS = '''
@keyframes ojVelo{from{opacity:0}to{opacity:1}}
@keyframes ojHoja{from{opacity:0;transform:translateY(28px) scale(.985)}to{opacity:1;transform:none}}
@keyframes ojEntra{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.ojvelo{animation:ojVelo .4s cubic-bezier(.2,.7,.2,1) both}
.ojhoja{animation:ojHoja .55s cubic-bezier(.2,.7,.2,1) .12s both}
.ojhoja>*{animation:ojEntra .45s cubic-bezier(.2,.7,.2,1) both}
.ojhoja>*:nth-child(1){animation-delay:.38s}.ojhoja>*:nth-child(2){animation-delay:.46s}.ojhoja>*:nth-child(3){animation-delay:.54s}.ojhoja>*:nth-child(4){animation-delay:.62s}.ojhoja>*:nth-child(n+5){animation-delay:.70s}
@media (prefers-reduced-motion: reduce){.ojvelo,.ojhoja,.ojhoja>*{animation:none}}
'''

# ---------- ojo animado ----------
SRC_EYE = rd('Inicio-escritorio.dc.html')
KEYFR = next(m.group(0) for m in re.finditer(r'<style>.*?</style>', SRC_EYE, re.S) if '@keyframes ojk' in m.group(0))
HERO_RE = re.compile(r'<svg width="\d+" height="\d+" viewBox="0 0 120 80" role="img" aria-label="El ojo de Ojito se dibuja[^"]*"[^>]*>.*?</svg>', re.S)
HERO = HERO_RE.search(SRC_EYE).group(0)
EYE_CSS = next(m.group(0) for m in re.finditer(r'<style>.*?</style>', SRC_EYE, re.S) if '.seqk{' in m.group(0))
def anim_eye(w):
    h = round(w * 80 / 120)
    s = re.sub(r'<svg width="\d+" height="\d+"', f'<svg width="{w}" height="{h}"', HERO, count=1)
    s = s.replace('role="img" aria-label="El ojo de Ojito se dibuja trazo por trazo y cambia de gesto: guiña, levanta la ceja, mira de reojo"', 'aria-hidden="true"', 1)
    s = re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{float(m.group(1))*1.35:.2f}"', s)
    return s

STATIC_EYE = None
def static_eye(s, w):
    m = re.search(r'<footer.*?(<svg[^>]*viewBox="0 0 120 80".*?</svg>)', s, re.S)
    e = m.group(1)
    h = round(w * 80 / 120)
    e = re.sub(r'<svg width="\d+" height="\d+"', f'<svg width="{w}" height="{h}"', e, count=1)
    return e.replace('role="img" aria-label="Ojito"', 'aria-hidden="true"', 1)

BTN_GH_D = ('<button type="button" style="flex: none; height: 44px; padding: 0 16px; border-radius: 999px; border: 1.5px solid {{fieldLine}}; background: transparent; color: {{ink}}; font: inherit; font-size: 15px; font-weight: 700; display: inline-flex; align-items: center; gap: 8px">' + gh(18) + 'Entrar con GitHub</button>')
BTN_GH_C = ('<button type="button" style="flex: none; height: 44px; padding: 0 12px; border-radius: 999px; border: 1.5px solid {{fieldLine}}; background: transparent; color: {{ink}}; font: inherit; font-size: 15px; font-weight: 700; display: inline-flex; align-items: center; gap: 6px">' + gh(18) + 'Entrar</button>')
NAV_D = ('<nav aria-label="Principal" style="justify-self: start; display: flex; gap: 4px; padding: 4px; border: 1px solid {{line}}; border-radius: 999px">'
         '<a href="#" style="padding: 10px 18px; border-radius: 999px; text-decoration: none; font-weight: 500; white-space: nowrap">Ya analizados</a>'
         '<a href="#" style="padding: 10px 18px; border-radius: 999px; text-decoration: none; font-weight: 500; white-space: nowrap">Cómo funciona</a></nav>')
SEARCH_D = ('<form role="search" style="display: flex; align-items: center; gap: 8px; width: 270px; height: 44px; padding: 0 4px 0 14px; box-sizing: border-box; border-radius: 999px; border: 1px solid {{fieldLine}}; background: {{bg}}">'
            '<label for="u" class="skip">Enlace del repo</label><span class="ms" aria-hidden="true" style="font-size: 20px; color: {{muted}}">link</span>'
            '<input id="u" type="text" placeholder="Pegá el enlace de otro repo" style="flex: 1; min-width: 0; height: 100%; border: 0; background: transparent; color: {{ink}}; font: inherit; font-size: 15px; outline: none; text-overflow: ellipsis">'
            '<button type="button" style="flex: none; width: 36px; height: 36px; border-radius: 999px; border: 0; background: {{ink}}; color: {{bg}}; display: inline-flex; align-items: center; justify-content: center"><span class="ms" aria-hidden="true" style="font-size: 20px">search</span><span class="skip">Analizar</span></button></form>')
MENU_C = ('<button type="button" aria-label="Abrir el menú" style="flex: none; width: 44px; height: 44px; border-radius: 999px; border: 1px solid {{line}}; background: transparent; color: {{ink}}; display: inline-flex; align-items: center; justify-content: center"><span class="ms" aria-hidden="true" style="font-size: 24px">menu</span></button>')
LUPA_C = ('<button type="button" style="flex: none; width: 44px; height: 44px; border-radius: 999px; border: 0; background: {{ink}}; color: {{bg}}; display: inline-flex; align-items: center; justify-content: center"><span class="ms" aria-hidden="true" style="font-size: 22px">search</span><span class="skip">Otro repo</span></button>')
CUENTA_D = ('<span style="display: inline-flex; align-items: center; gap: 8px; height: 44px; padding: 0 14px; box-sizing: border-box; border-radius: 999px; background: {{wash}}; border: 1px solid {{line}}; font-size: 15px; font-weight: 700; white-space: nowrap">' + gh(18) + 'Con tu GitHub</span>'
            '<button type="button" style="flex: none; height: 44px; padding: 0 16px; border-radius: 999px; border: 0; background: transparent; color: {{ink}}; font: inherit; font-size: 15px; font-weight: 700; text-decoration: underline; text-underline-offset: 3px">Salir</button>')
CUENTA_C = ('<button type="button" aria-haspopup="menu" style="flex: none; height: 44px; padding: 0 8px 0 12px; border-radius: 999px; border: 1px solid {{line}}; background: {{wash}}; color: {{ink}}; font: inherit; font-size: 14px; font-weight: 700; display: inline-flex; align-items: center; gap: 4px">' + gh(18) + '<span style="margin-left: 2px">Tu GitHub</span><span class="ms" aria-hidden="true" style="font-size: 20px">expand_more</span></button>')

def header(cel, buscar, cuenta):
    if cel:
        eye = f'<a href="#" style="justify-self: center; display: flex; text-decoration: none">{anim_eye(54)}<span class="skip">Ojito</span></a>'
        left = '<div style="justify-self: start; display: flex; gap: 8px">' + MENU_C + (LUPA_C if buscar else '') + '</div>'
        right = '<div style="justify-self: end; display: flex; gap: 8px">' + (CUENTA_C if cuenta else BTN_GH_C) + '</div>'
        return ('<header style="position: relative; margin: 0 8px; padding: 8px; background: {{surface}}; border: 1px solid {{line}}; border-top: 0; border-radius: 0 0 16px 16px; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 8px">'
                + left + eye + right + '</header>')
    eye = f'<a href="#" style="justify-self: center; display: flex; text-decoration: none">{anim_eye(66)}<span class="skip">Ojito</span></a>'
    right = '<div style="justify-self: end; display: flex; align-items: center; gap: 8px">' + (SEARCH_D if buscar else '') + (CUENTA_D if cuenta else BTN_GH_D) + '</div>'
    return ('<header style="position: relative; margin: 0 48px; padding: 10px 24px; background: {{surface}}; border: 1px solid {{line}}; border-top: 0; border-radius: 0 0 24px 24px; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 24px">'
            + NAV_D + eye + right + '</header>')

def footer(cel, eye):
    m = '0 8px' if cel else '0 48px'; r = '16px 16px 0 0' if cel else '24px 24px 0 0'; pad = '16px' if cel else '20px 24px'
    return (f'<footer style="margin: {m}; padding: {pad}; background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-bottom: 0; border-radius: {r}; display: flex; flex-direction: column; align-items: center; gap: 6px; font-size: 14px; line-height: 1.45; color: {{{{muted}}}}; text-align: center">'
            f'<a href="#" style="display: inline-flex; height: 20px; align-items: center">{eye}<span class="skip">Ojito</span></a>'
            '<p style="margin: 0">© 2026 Mariano Fedel · <a href="#">marianofedel.com.ar</a></p>'
            '<nav aria-label="Sobre Ojito" style="display: flex; flex-wrap: wrap; justify-content: center; gap: 4px 20px"><a href="#">Cómo funciona</a><a href="#terminos">Términos</a><a href="#privacidad">Privacidad</a></nav>'
            '</footer>')

def add_css(s, css):
    return s.replace('</helmet>', '<style>' + css + '</style>\n</helmet>', 1)

# ---------- pantallas ----------
TITULOS = [(r'No encontramos señales de riesgo', 'Sin señales de riesgo'),
           (r'Es la cuenta oficial, pero encontramos algo raro', 'Oficial, pero con algo raro')]
def titulos(s):
    for a, b in TITULOS:
        pat = a.replace(' ', '[ \u00a0]')
        s = re.sub(r'(<h1[^>]*>)' + pat + '(</h1>)', r'\1' + b + r'\2', s)
        s = re.sub(r'(<(?:h2|h3|strong|span|p)[^>]*>)' + pat + r'(</)', r'\1' + b + r'\2', s)
        s = re.sub(r'(aria-label=")' + pat + '"', r'\1' + b + '"', s)
    return s

def forms_error(s, cel):
    def rep(m):
        inp, btn = m.group(2), m.group(3)
        red = 'border: 2px solid {{red}}' in inp
        border = '2px solid {{red}}' if red else '1.5px solid {{ink}}'
        inp2 = re.sub(r'style="[^"]*"', 'style="flex: 1; min-width: 0; height: 100%; border: 0; background: transparent; color: {{ink}}; font: inherit; font-size: 18px; outline: none; text-overflow: ellipsis"', inp, count=1)
        icon = '<span class="ms" aria-hidden="true" style="font-size: 24px; color: {{muted}}">link</span>'
        if cel:
            btn2 = re.sub(r'style="[^"]*"', 'style="height: 52px; border-radius: 999px; border: 0; background: {{ink}}; color: {{bg}}; font: inherit; font-size: 18px; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; gap: 8px"', btn, count=1)
            return (f'<div style="display: flex; flex-direction: column; gap: 10px"><div style="display: flex; align-items: center; gap: 10px; height: 58px; padding: 0 18px; box-sizing: border-box; border-radius: 999px; border: {border}; background: {{{{surface}}}}">{icon}{inp2}</div>{btn2}</div>')
        btn2 = re.sub(r'style="[^"]*"', 'style="flex: none; height: 52px; padding: 0 24px; border-radius: 999px; border: 0; background: {{ink}}; color: {{bg}}; font: inherit; font-size: 18px; font-weight: 700; display: inline-flex; align-items: center; gap: 8px"', btn, count=1)
        return (f'<div style="display: flex; align-items: center; gap: 10px; height: 68px; padding: 0 8px 0 24px; box-sizing: border-box; border-radius: 999px; border: {border}; background: {{{{surface}}}}">{icon}{inp2}{btn2}</div>')
    return re.sub(r'<div style="display: flex; gap: 8px; (flex-direction: column; )?">(<input[^>]*height: 52px[^>]*>)(<button.*?</button>)</div>', rep, s, flags=re.S)

def h2_afuera(s, cel):
    main_i = s.find('<main')
    if main_i < 0: return s
    ref = re.search(r'<h2 style="(margin: 0; font-family: \{\{fDisplay\}\}[^"]*font-size: (24|28)px[^"]*)">Qué encontramos</h2>', s)
    size = '24px' if cel else '28px'
    h2style = ref.group(1) if ref else f'margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: {size}; font-weight: 800'
    out, pos = [], 0
    for m in re.finditer(r'<section style="(background: \{\{surface\}\}[^"]*)">\s*<h2 style="[^"]*">(.*?)</h2>', s):
        if m.start() < main_i or m.start() < pos: continue
        end = matching(s, m.start(), 'section')
        inner = s[m.end():end - len('</section>')]
        title = m.group(2)
        if 'ms' in title and 'healing' in title:
            title = re.sub(r'<span class="ms" style="font-size: 24px; color: \{\{red\}\}">healing</span>', '<span class="ms" aria-hidden="true" style="font-size: 28px; color: {{red}}">healing</span>', title)
            hs = h2style + '; display: flex; align-items: center; gap: 10px'
        else: hs = h2style
        out.append(s[pos:m.start()])
        out.append(f'<section style="display: flex; flex-direction: column; gap: 14px"><h2 style="{hs}">{title}</h2><div style="{m.group(1)}">{inner}</div></section>')
        pos = end
    out.append(s[pos:])
    return ''.join(out)

def detalle_tecnico(s):
    def rep(m):
        body = m.group(2)
        return ('<details style="border: 2px dashed rgba(243,241,231,.34); border-radius: 18px; padding: 14px 18px; background: transparent">'
                '<summary style="display: flex; align-items: center; gap: 14px; min-height: 48px; cursor: pointer">'
                '<span aria-hidden="true" style="flex: none; width: 48px; height: 48px; border-radius: 14px; border: 1.5px solid {{line}}; display: inline-flex; align-items: center; justify-content: center"><span class="ms" style="font-size: 28px">data_object</span></span>'
                '<span style="flex: 1; display: flex; flex-direction: column; gap: 2px"><span style="font-family: {{fDisplay}}; font-size: 20px; line-height: 1.2; font-weight: 800">Detalle técnico</span><span style="font-size: 15px; line-height: 1.4; color: {{muted}}">Qué revisamos y cómo, para quien quiera saber más</span></span>'
                '<span class="ms" aria-hidden="true" style="font-size: 26px">expand_more</span></summary>' + body + '</details>')
    return re.sub(r'<details style="[^"]*"><summary style="[^"]*">(Detalle técnico: qué revisamos)</summary>(.*?)</details>', rep, s, flags=re.S)

def botones(s):
    # botones con fondo apagado (wash) pasan a borde de tiza; los principales sólidos ganan sombra
    s = re.sub(r'(<(?:button|a)\b[^>]*style="[^"]*?)background: (?:\{\{wash\}\}|rgba\(243,241,231,\.08\)); color: (?:\{\{ink\}\}|#F3F1E7)',
               r'\1background: transparent; color: {{ink}}; box-shadow: inset 0 0 0 2px {{ink}}', s)
    s = re.sub(r'<button type="button"( style="[^"]*min-height: 52px[^"]*background: \{\{ink\}\}; color: \{\{bg\}\})', r'<button type="button" class="cta"\1', s)
    s = re.sub(r'<button type="button"( style="height: 52px[^"]*background: \{\{ink\}\}; color: \{\{bg\}\})', r'<button type="button" class="cta"\1', s)
    return s

def casillas(s):
    s = s.replace('<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true" style="flex: none; margin-top: 1px"><rect x="2" y="2" width="18" height="18" rx="4" fill="{{surface}}" stroke="{{ink}}" stroke-width="2"></rect></svg>',
                  '<svg class="sinfx" width="22" height="22" viewBox="0 0 22 22" aria-hidden="true" style="flex: none; margin-top: 1px"><rect x="1" y="1" width="20" height="20" rx="3" fill="#F3F1E7" stroke="#C9D3CB" stroke-width="1.5"></rect></svg>')
    s = s.replace('<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true" style="flex: none; margin-top: 1px"><rect x="1" y="1" width="20" height="20" rx="5" fill="{{ink}}"></rect><path d="M6 11.5l3.4 3.4L16.5 7.5" fill="none" stroke="{{bg}}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"></path></svg>',
                  '<svg class="sinfx" width="22" height="22" viewBox="0 0 22 22" aria-hidden="true" style="flex: none; margin-top: 1px"><rect x="1" y="1" width="20" height="20" rx="3" fill="#F3F1E7" stroke="#C9D3CB" stroke-width="1.5"></rect><path d="M6 11.5l3.4 3.4L16.5 7.5" fill="none" stroke="#1F4A3B" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"></path></svg>')
    s = s.replace('style="width: 22px; height: 22px; margin: 1px 0 0; flex: none"', 'style="width: 22px; height: 22px; margin: 1px 0 0; flex: none; accent-color: #F3F1E7; color-scheme: light"')
    return s

def margen_pie(s):
    m = re.search(r'<main id="contenido" style="([^"]*)"', s)
    if not m: return s
    st = m.group(1)
    st2 = re.sub(r'padding: (\d+)px (\d+)px (\d+)px', lambda x: f'padding: {x.group(1)}px {x.group(2)}px {min(int(x.group(3)), 24 if int(x.group(2)) <= 24 else 40)}px', st, count=1)
    return s.replace(m.group(0), f'<main id="contenido" style="{st2}"', 1)

def gh_margen(s):
    return s.replace('<section aria-label="Repo que revisamos" style="display: flex; flex-direction: column; gap: 10px">',
                     '<section aria-label="Repo que revisamos" style="display: flex; flex-direction: column; gap: 26px">')

def overlay(s):
    s = re.sub(r'<div style="(position: absolute; inset: 0; background: rgba\(9,24,18,\.66\);[^"]*)"><div role="dialog"( aria-modal="true" aria-labelledby="dlg")? style="',
               lambda m: f'<div class="ojvelo" style="{m.group(1)}"><div role="dialog" class="ojhoja"{m.group(2) or ""} style="', s)
    if 'class="ojvelo"' in s: s = add_css(s, OVERLAY_CSS)
    return s

COLOR_MARCA = {'Sin-senales': 'leaf', 'Guardado': 'leaf', 'Github-vuelta': 'leaf', 'Oficial': 'sky'}
def colores_veredicto(s, base):
    tok = COLOR_MARCA.get(base)
    if tok:
        def rep(m): return m.group(0).replace('{{ink}}', '{{' + tok + '}}')
        s = re.sub(r'<svg width="\d+" height="\d+" viewBox="0 0 80 80" role="img" aria-label="[^"]*".*?</svg>', rep, s, count=1, flags=re.S)
        s = re.sub(r'(<h1 id="veredicto" style="[^"]*color: )\{\{ink\}\}', r'\1{{' + tok + '}}', s, count=1)
    # listas con marcas: Cómo funciona y Ya analizados
    for lab, t in (('Es el repo oficial', 'sky'), ('Sin señales de riesgo', 'leaf'), ('No encontramos señales de riesgo', 'leaf')):
        s = re.sub(r'<svg width="\d+" height="\d+" viewBox="0 0 80 80" role="img" aria-label="' + lab + r'".*?</svg>', lambda m: m.group(0).replace('{{ink}}', '{{' + t + '}}'), s, flags=re.S)
    return s

def inicio_cel(s):
    s = s.replace('<h1 style="margin: 0; font-family: {{fDisplay}}; font-stretch: {{dStretch}}; font-size: 40px; line-height: 1.05; font-weight: 700; letter-spacing: -0.8px; color: {{ink}}"><span style="display: block">Antes de bajar un repo,</span><span style="display: block; font-style: {{dItal}}; color: {{red}}">',
                  '<h1 style="margin: 0; font-family: {{fDisplay}}; font-stretch: {{dStretch}}; line-height: 1.05; font-weight: 700; letter-spacing: -0.8px; color: {{ink}}"><span style="display: block; font-size: 32px; white-space: nowrap">Antes de bajar un repo,</span><span style="display: block; font-size: 46px; font-style: {{dItal}}; color: {{red}}">')
    s = s.replace('¿No tenés uno a mano? Probá con un ejemplo<span', '¿No tenés uno? Probá con un ejemplo<span')
    return s

def legal_lineas(s):
    return re.sub(r'(<p style="margin: 0; max-width: \d+px; font-size: 14px; line-height: 1.45; color: \{\{muted\}\}">)Ojito es una ayuda, no una garantía\. Al usarlo aceptás los (<a href="#">Términos</a>)\.</p>',
                  r'\1<span style="display: block">Ojito es una ayuda, no una garantía.</span><span style="display: block">Al usarlo aceptás los \2.</span></p>', s)

def sacar_heroe(s):
    # el ojo animado pasa al header: en Inicio el héroe arranca por el título
    return HERO_RE.sub('', s, count=1)

def cinta_doble(s):
    return s

def header_tipo(h):
    t = re.sub(r'<svg.*?</svg>', '', h, flags=re.S); t = re.sub(r'<[^>]+>', ' ', t)
    return ('Analizar' in t or 'Otro' in t), ('Con tu GitHub' in t or 'Tu GitHub' in t)

def pantalla(f, s):
    cel = is_cel(f); base = re.sub(r'-(escritorio|celular)\.dc\.html$|\.dc\.html$', '', f)
    hm = re.search(r'<header.*?</header>', s, re.S)
    if hm:
        buscar, cuenta = header_tipo(hm.group(0))
        s = s[:hm.start()] + header(cel, buscar, cuenta) + s[hm.end():]
        if '@keyframes ojk' not in s:
            s = s.replace('</helmet>', KEYFR + '\n' + (EYE_CSS if '.seqk{' not in s else '') + '\n</helmet>', 1)
    fm = re.search(r'<footer.*?</footer>', s, re.S)
    if fm:
        e = static_eye(s, 30)
        s = s[:fm.start()] + footer(cel, e) + s[fm.end():]
    if base in ('Inicio', 'Github-activo'):
        s = sacar_heroe(s)
        if cel: s = inicio_cel(s)
    s = legal_lineas(s)
    s = titulos(s)
    s = forms_error(s, cel)
    s = h2_afuera(s, cel)
    s = detalle_tecnico(s)
    s = gh_margen(s)
    s = overlay(s)
    s = colores_veredicto(s, base)
    s = margen_pie(s)
    return s

def comun(f, s):
    s = add_css(s, GLOBAL_CSS)
    s = botones(s)
    s = casillas(s)
    # rótulo decorativo de tableros ("Marca 02 · Ojito"): lo dice el marco
    s = re.sub(r'<span style="font-size: 14px; font-weight: 700; letter-spacing: \.6px; text-transform: uppercase; color: \{\{muted\}\}">(Marca|Sistema) \d\d · Ojito</span>\s*', '', s)
    return s

def main():
    from tableros_fix import tableros
    for f in files():
        s = rd(f)
        if kind(f) == 'pantalla': s = pantalla(f, s)
        s = comun(f, s)
        s = tableros(f, s)
        wr(f, s)
    from vuelta import vuelta
    vuelta()
    print('ok')

if __name__ == '__main__':
    main()
