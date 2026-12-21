# Pasa la Superficie de Ojito a la identidad pizarrón.
# Uso: python3 pizarron.py  (lee /home/user/sup/orig/project, escribe /home/user/sup/project)
import re, os, json, glob, sys
ORIG = '/home/user/sup/orig/project/'
OUT = '/home/user/sup/project/'

# ---- paleta pizarrón (ajustada para pasar 4,5:1 en la parte más clara del degradé) ----
PAL = {
 'bg': '#1F4A3B', 'surface': '#1A4234', 'ink': '#F3F1E7', 'muted': '#CCD8CF',
 'red': '#FFB4A8', 'redTint': 'rgba(255,180,168,.14)',
 'hi': '#F5D96B', 'hiTint': 'rgba(245,217,107,.14)', 'hiInk': '#F5D96B',
 'line': 'rgba(243,241,231,.24)', 'fieldLine': '#9DB8A8',
 'ochre': '#F6C27A', 'ochreInk': '#F6C27A', 'ochreTint': 'rgba(246,194,122,.14)',
 'inkHover': '#FDFCF7', 'inkPress': '#DCD8C8', 'redHover': '#FFC7BE', 'redPress': '#F4A092',
 'wash': 'rgba(243,241,231,.08)', 'disabledBg': 'rgba(243,241,231,.06)', 'disabledInk': '#93A89B',
 'link': '#A8D4F7', 'sky': '#A8D4F7', 'leaf': '#B5E3A0',
}

# Degradés: la luz nunca pasa la luminancia de #275641, para que el texto mantenga el contraste.
def grad(light, lpos, shadow, spos, a, c1, c2, c3, lsize='120% 900px', ssize='100% 760px'):
    def rgba0(h):
        h = h.lstrip('#'); return 'rgba(%d,%d,%d,0)' % tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    return (f'radial-gradient({lsize} at {lpos}, {light} 0%, {rgba0(light)} 60%), '
            f'radial-gradient({ssize} at {spos}, {shadow} 0%, {rgba0(shadow)} 62%), '
            f'linear-gradient({a}deg, {c1} 0%, {c2} 52%, {c3} 100%)')

VAR = {
 1: ('Mañana', 'La luz entra arriba a la izquierda.', grad('#275641', '16% 0', '#143326', '94% 100%', 168, '#21503E', '#1D4636', '#183C2F')),
 2: ('Ventana', 'La luz entra arriba a la derecha.', grad('#275641', '86% 0', '#143326', '4% 100%', 192, '#21503E', '#1D4636', '#183C2F')),
 3: ('Mediodía', 'Luz arriba al centro, esquinas de abajo en sombra.', grad('#275641', '50% 0', '#143326', '50% 100%', 180, '#204E3D', '#1C4535', '#173A2D', lsize='90% 760px', ssize='140% 700px')),
 4: ('Tarde', 'Luz baja desde la izquierda.', grad('#275641', '0 38%', '#132F24', '100% 72%', 100, '#21503E', '#1C4535', '#173A2D', lsize='80% 1100px', ssize='90% 1000px')),
 5: ('Verde agua', 'Un verde más frío, con luz arriba a la izquierda.', grad('#23554B', '20% 0', '#11302A', '90% 100%', 165, '#1E4D43', '#1A453C', '#143830')),
 6: ('Musgo', 'Un verde más cálido, con luz arriba a la derecha.', grad('#2B543D', '80% 0', '#142E21', '10% 100%', 195, '#244B33', '#1F432E', '#1A3A28')),
}

# Qué degradé usa cada pantalla o tablero (escritorio y celular comparten).
FAMILIA = {
 'Inicio': 1, 'Github-activo': 1, 'Analizando': 3, 'Resultado': 2, 'Hay-dudas': 4, 'Sin-senales': 5,
 'Oficial': 3, 'Oficial-con-alerta': 6, 'Parece-copia': 2, 'Parcial': 4, 'Detalle-senal': 6,
 'Guardado': 5, 'Ya-analizados': 6, 'Como-funciona': 4, 'Pedir-revision': 5, 'Si-ya-lo-ejecutaste': 2,
 'Terminos': 3, 'Privacidad': 3, 'Pagina-404': 6, 'Error': 4, 'Error-cuenta': 4, 'Error-github': 4,
 'Error-limite': 6, 'Error-no-existe': 5, 'Error-ojito': 2, 'Error-sin-conexion': 3,
 'Github-antes': 5, 'Github-limite': 6, 'Github-vuelta': 1, 'Github-otros-casos': 5,
}
def variante(name):
    base = re.sub(r'\.dc\.html$', '', name)
    m = re.match(r'(Marca|Sistema)-(\d+)', base)
    if m: return (int(m.group(2)) + (0 if m.group(1) == 'Marca' else 3) - 1) % 6 + 1
    base = re.sub(r'-(escritorio|celular)$', '', base)
    return FAMILIA.get(base, 1)

def paljs(v):
    d = dict(PAL); d['board'] = VAR[v][2]
    return 'const pal = { ' + ', '.join(f"{k}: '{x}'" for k, x in d.items()) + ' };'

# Colores sueltos (fuera de la tarjeta de GitHub): paleta vieja -> pizarrón
LIT = {
 '#1C2150': '#F3F1E7', '#F5F3EE': '#1F4A3B', '#FFFFFF': '#1A4234', '#5F5E5A': '#CCD8CF', '#DAD6CC': 'rgba(243,241,231,.24)',
 '#C2362B': '#FFB4A8', '#E9C21C': '#F5D96B', '#FBEFB8': 'rgba(245,217,107,.14)', '#A06F00': '#F6C27A', '#6A4E00': '#F5D96B',
 '#8A6000': '#F6C27A', '#E9E7E4': 'rgba(243,241,231,.08)', '#FCEBE8': 'rgba(255,180,168,.14)', '#8C8A84': '#9DB8A8',
 '#FBF1D6': 'rgba(246,194,122,.14)', '#E8E5DD': 'rgba(243,241,231,.06)', '#7A7873': '#93A89B', '#2E3674': '#FFFFFF',
 '#11153A': '#DCD8C8', '#A92E24': '#FFC7BE', '#8F261E': '#F4A092', '#7A7974': '#BCCDC2',
 'rgba(28,33,80,.075)': 'rgba(243,241,231,.065)', 'rgba(28,33,80,.10)': 'rgba(0,0,0,.28)', 'rgba(28,33,80,.12)': 'rgba(0,0,0,.30)',
 'rgba(28,33,80,.08)': 'rgba(0,0,0,.22)', 'rgba(28,33,80,.25)': 'rgba(0,0,0,.42)', 'rgba(28,33,80,.45)': 'rgba(9,24,18,.66)',
 'rgba(194,54,43,.18)': 'rgba(255,180,168,.18)',
}
LITRE = re.compile('|'.join(re.escape(k) for k in sorted(LIT, key=len, reverse=True)))

FILTERS = '''<svg width="0" height="0" aria-hidden="true" focusable="false" style="position: absolute; width: 0; height: 0; filter: none"><defs>
<filter id="tz" x="-30%" y="-30%" width="160%" height="160%" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" result="n"></feTurbulence>
<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -3.2 2.35" result="g"></feColorMatrix>
<feComposite in="SourceGraphic" in2="g" operator="in" result="c"></feComposite>
<feTurbulence type="fractalNoise" baseFrequency="0.07" numOctaves="1" seed="3" result="w"></feTurbulence>
<feDisplacementMap in="c" in2="w" scale="2.4" xChannelSelector="R" yChannelSelector="G" result="d"></feDisplacementMap>
<feGaussianBlur in="SourceGraphic" stdDeviation="1.4" result="b"></feGaussianBlur>
<feComponentTransfer in="b" result="h"><feFuncA type="linear" slope="0.22"></feFuncA></feComponentTransfer>
<feMerge><feMergeNode in="h"></feMergeNode><feMergeNode in="d"></feMergeNode></feMerge>
</filter>
<filter id="tzt" x="-10%" y="-20%" width="120%" height="140%" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="5" result="n"></feTurbulence>
<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.2 2.05" result="g"></feColorMatrix>
<feComposite in="SourceGraphic" in2="g" operator="in"></feComposite>
</filter>
<filter id="polvo" x="0" y="0" width="100%" height="100%">
<feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" seed="11"></feTurbulence>
<feColorMatrix type="matrix" values="0 0 0 0 0.95  0 0 0 0 0.95  0 0 0 0 0.91  0 0 0 -2.6 1.32"></feColorMatrix>
</filter>
<filter id="nube" x="0" y="0" width="100%" height="100%">
<feTurbulence type="fractalNoise" baseFrequency="0.0035 0.006" numOctaves="3" seed="SEED"></feTurbulence>
<feColorMatrix type="matrix" values="0 0 0 0 0.95  0 0 0 0 0.95  0 0 0 0 0.91  0 0 0 1.9 -0.92"></feColorMatrix>
</filter>
</defs></svg>'''

CSS = '''
svg{filter:url(#tz)}
header svg,footer svg{filter:url(#tzt)}
h1,h2,h3,.num{filter:url(#tzt)}
.ms{filter:url(#tzt)}
.gh svg,.gh h3,.gh .ms,.ghx svg,.sinfx,.sinfx svg{filter:none}
.borr{filter:url(#tz) blur(1.6px)}
input::placeholder{color:#BCCDC2}
'''

GH_PATHS = [('M6 32L24 50L64 8', 70, 60, 4), ('M62 8C30 4 6 20 6 44c0 22 22 38 50 38 30 0 50-17 48-40C102 20 82 8 52 10', 110, 90, 4),
            ('M4 14c14-10 22 8 36 0s22-10 36 0 22 8 36 0 22-10 36 0 16 6 18 2', 170, 24, 4), ('M8 20C8 6 36 4 36 21c0 12-16 15-16 30', 44, 74, 5),
            ('M4 12C40 6 90 6 146 10', 150, 20, 4)]
def ghosts(w, h, seed):
    pos = [(0.03, 0.16), (0.86, 0.34), (0.05, 0.55), (0.93, 0.72), (0.08, 0.9), (0.82, 0.08)]
    out = []
    for i, (x, y) in enumerate(pos):
        d, vw, vh, sw = GH_PATHS[(i + seed) % len(GH_PATHS)]
        out.append(f'<svg class="borr" width="{int(vw*1.3)}" height="{int(vh*1.3)}" viewBox="0 0 {vw} {vh}" aria-hidden="true" style="position: absolute; left: {int(x*w)}px; top: {int(y*h)}px; opacity: 0.09; overflow: visible; transform: rotate({(-8+i*5)}deg)"><path d="{d}" fill="none" stroke="#F3F1E7" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"></path></svg>')
    return ''.join(out)

def layer(w, h, v, ghost=True):
    # Manchas de borrador: posición según la variante, para que cada pantalla se vea distinta
    spots = {1: ((-6, 18, -7), (-8, 46, 5)), 2: ((44, 14, 6), (-10, 52, -4)), 3: ((20, 8, -3), (40, 60, 7)),
             4: ((-10, 40, 8), (50, 22, -6)), 5: ((30, 30, -5), (-6, 66, 4)), 6: ((50, 10, 5), (0, 48, -8))}[v]
    (l1, t1, r1), (l2, t2, r2) = spots
    hh = h or 1200
    sm = (f'<div style="position: absolute; left: {l1}%; top: {t1}%; width: 62%; height: {min(260, int(hh*.3))}px; transform: rotate({r1}deg); background: radial-gradient(closest-side, rgba(243,241,231,.06), rgba(243,241,231,0))"></div>'
          f'<div style="position: absolute; left: {l2}%; top: {t2}%; width: 58%; height: {min(220, int(hh*.26))}px; transform: rotate({r2}deg); background: radial-gradient(closest-side, rgba(243,241,231,.05), rgba(243,241,231,0))"></div>')
    return ('<div aria-hidden="true" style="position: absolute; inset: 0; z-index: -1; overflow: hidden; pointer-events: none">'
            + FILTERS.replace('SEED', str(17 + v * 4)) +
            '<svg width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0; filter: none"><rect width="100%" height="100%" fill="#fff" filter="url(#nube)" opacity="0.20"></rect><rect width="100%" height="100%" fill="#fff" filter="url(#polvo)" opacity="0.26"></rect></svg>'
            + sm + (ghosts(w, h or 1200, v) if ghost else '') + '</div>')

def gh_blocks(s):
    out = []
    for m in re.finditer(r'<(\w+)[^>]*class="ghx?"', s):
        tag = m.group(1); i = m.start(); depth = 0
        for t in re.finditer(r'<(/?)' + tag + r'\b[^>]*>', s[i:]):
            depth += -1 if t.group(1) else 1
            if depth == 0:
                out.append((i, i + t.end(), tag)); break
    # quitar anidados
    res = []
    for a, b, t in out:
        if not any(a > x and b <= y for x, y, _ in out): res.append((a, b, t))
    return res

TAPE = ('<span aria-hidden="true" class="sinfx cinta" style="position: absolute; top: -12px; left: -18px; width: 92px; height: 24px; background: rgba(243,241,231,.62); --r: -28deg; transform: rotate(-28deg); border-radius: 2px"></span>'
        '<span aria-hidden="true" class="sinfx cinta" style="position: absolute; bottom: -12px; right: -18px; width: 92px; height: 24px; background: rgba(243,241,231,.58); --r: -28deg; transform: rotate(-28deg); border-radius: 2px"></span>')

def litmap(seg):
    seg = seg.replace('color: #FFFFFF', 'color: {{bg}}').replace('color: #fff;', 'color: #1F4A3B;').replace('color: #fff"', 'color: #1F4A3B"')
    seg = seg.replace('accent-color:#1C2150', 'accent-color:#F3F1E7')
    return LITRE.sub(lambda m: LIT[m.group(0)], seg)

def chalkify(name, texts=(), ghost=None, pre=None):
    s = open(ORIG + name).read()
    if pre: s = pre(s)
    v = variante(name)
    s, n = re.subn(r'const pal = \{[^}]*\};', paljs(v), s, count=1)
    assert n == 1, name
    # raíz
    i = s.find('</helmet>'); j = s.find('<div', i); k = s.find('>', j)
    tag = s[j:k]
    sz = re.search(r'width: (\d+)px; (?:min-)?height: (\d+)px', tag) or re.search(r'width: (\d+)px', tag)
    w = int(sz.group(1)); h = int(sz.group(2)) if sz.lastindex and sz.lastindex >= 2 else None
    tag2 = re.sub(r'background: (\{\{bg\}\}|#F5F3EE)', 'background: {{board}}', tag, count=1)
    assert tag2 != tag, name
    if 'position: relative' not in tag2: tag2 = tag2.replace('style="', 'style="position: relative; ', 1)
    tag2 = tag2.replace('style="', 'style="isolation: isolate; ', 1)
    if 'overflow: hidden' not in tag2: tag2 = tag2.replace('style="', 'style="overflow: hidden; ', 1)
    if ghost is None: ghost = not name.startswith(('Inicio', 'Github-activo'))
    s = s[:j] + tag2 + '>' + layer(w, h, v, ghost) + s[k+1:]
    # colores sueltos, protegiendo la tarjeta de GitHub
    blocks = gh_blocks(s)
    parts, last, first_div = [], 0, True
    for a, b, t in blocks:
        parts.append(litmap(s[last:a]))
        blk = s[a:b]
        if blk[:200].find('class="ghx"') >= 0:
            pass
        elif t in ('span', 'p'):
            blk = blk.replace('color: #0969da', 'color: {{link}}', 1)
        else:
            blk = blk.replace('{{hiTint}}', '#FBEFB8').replace('{{red}}', '#C2362B')
            if first_div:
                q = blk.find('>')
                blk = blk[:q].replace('style="', 'style="position: relative; box-shadow: 0 18px 40px rgba(0,0,0,.30); ', 1) + '>' + TAPE + blk[q+1:]
                first_div = False
        parts.append(blk); last = b
    parts.append(litmap(s[last:]))
    s = ''.join(parts)
    # CSS de tiza (al final del helmet)
    s = s.replace('</helmet>', '<style>' + CSS + '</style>\n</helmet>', 1)
    s = s.replace('input::placeholder{color:#BCCDC2}\n', '', 1) if s.count('input::placeholder') > 1 else s
    for a, b in texts:
        assert a in s, (name, a); s = s.replace(a, b)
    open(OUT + name, 'w').write(s)
    return w, h, v

if __name__ == '__main__':
    from textos import TEXTOS, SKIP, PRE
    done = {}
    for f in sorted(os.listdir(ORIG)):
        if not f.endswith('.dc.html') or f in SKIP: continue
        done[f] = chalkify(f, TEXTOS.get(f, ()), pre=PRE.get(f))
    print(len(done), 'tableros')
