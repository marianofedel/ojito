# Versión de celular de los tableros fijos (identidad visual y sistema):
# reescribe los estilos en línea para que el contenido baje a una columna.
import re
from html.parser import HTMLParser

ANCHO = 354  # ancho útil en un celular de 390 con 18px de margen a cada lado
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


def decls(st):
    out = []
    for d in st.split(';'):
        if ':' in d:
            k, v = d.split(':', 1)
            out.append([k.strip(), v.strip()])
    return out


def px(v):
    m = re.fullmatch(r'(-?\d+(?:\.\d+)?)px', v)
    return float(m.group(1)) if m else None


def font(n):
    if n >= 48: f = n * .6
    elif n >= 36: f = n * .7
    elif n >= 28: f = n * .8
    elif n >= 22: f = n * .88
    elif n >= 20: f = n * .9
    else: f = n
    return f'{round(f)}px'


def esp(v, minimo=12):  # padding y gap: achica lo grande
    def r(m):
        n = float(m.group(1))
        return f'{max(minimo, round(n * .6))}px' if n >= 24 else m.group(0)
    return re.sub(r'(\d+(?:\.\d+)?)px', r, v)


def estilo(tag, st, raiz):
    d = decls(st)
    k = {a: b for a, b in d}
    out = []
    w = px(k.get('width', ''))
    es_flex_fila = k.get('display') in ('flex', 'inline-flex') and k.get('flex-direction', 'row') == 'row'
    for a, v in d:
        n = px(v)
        if raiz:
            if a in ('width', 'height'):
                continue
            if a == 'padding':
                v = '28px 18px'
            elif a == 'gap':
                v = esp(v)
        elif a == 'width' and n is not None and n >= 200:
            out.append(['max-width', f'{n:g}px']); v = '100%'
        elif a == 'width' and n is not None:
            out.append(['max-width', '100%'])
        elif a == 'height' and n is not None and tag in ('img', 'svg'):
            v = 'auto'
        elif a == 'height' and n is not None and n >= 60:
            out.append(['min-height', f'{round(n if n < 200 else n * .6)}px']); v = 'auto'
        elif a == 'min-width' and n is not None and n > ANCHO:
            continue
        elif a == 'font-size' and n is not None:
            v = font(n)
        elif a in ('padding', 'gap'):
            v = esp(v, 8)
        elif a == 'grid-template-columns':
            m = re.match(r'repeat\((\d+)', v)
            v = 'repeat(2, minmax(0, 1fr))' if m and int(m.group(1)) >= 4 else 'minmax(0, 1fr)'
        elif a == 'flex' and re.match(r'1(\s|$)', v):
            v = '1 1 240px'; out.append(['min-width', '0'])
        out.append([a, v])
    if es_flex_fila and 'flex-wrap' not in k:
        out.append(['flex-wrap', 'wrap'])
    return '; '.join(f'{a}: {v}' for a, v in out)


class Rehacer(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.o = []
        self.pila = []   # (tag, cierre extra)
        self.fijo = 0    # profundidad dentro de un esquema que no se toca
        self.raiz = True

    def tag(self, tag, attrs, cerrado):
        raw = self.get_starttag_text()
        st = dict(attrs).get('style')
        antes, extra, congela = '', '', False
        if self.fijo:
            pass
        elif st is not None:
            k = {a: b for a, b in decls(st)}
            w = px(k.get('width', ''))
            if not self.raiz and k.get('position') == 'relative' and w:
                congela = True  # esquema con piezas en posición absoluta: queda igual
                if w > ANCHO:
                    antes, extra = '<div class="desl">', '</div>'
            else:
                nuevo = estilo(tag, st, self.raiz)
                raw = re.sub(r'style="[^"]*"', lambda m: f'style="{nuevo}"', raw, count=1)
            self.raiz = False
        wa = dict(attrs).get('width') or ''
        if tag in ('svg', 'img') and not self.fijo and re.fullmatch(r'\d+(\.\d+)?', wa) and float(wa) > ANCHO \
                and not (st and 'width' in {a for a, _ in decls(st)}):
            if st is None:
                raw = raw[:-2] + ' style="max-width: 100%; height: auto"/>' if raw.endswith('/>') else raw[:-1] + ' style="max-width: 100%; height: auto">'
            else:
                raw = re.sub(r'style="([^"]*)"', lambda m: f'style="{m.group(1)}; max-width: 100%; height: auto"', raw, count=1)
        if tag == 'table' and not self.fijo:
            antes, extra = '<div class="desl">', '</div>'
        self.o.append(antes + raw)
        if cerrado or tag in VOID:
            self.o.append(extra)
            return
        self.pila.append((tag, extra, congela))
        if congela:
            self.fijo += 1

    def handle_starttag(self, tag, attrs): self.tag(tag, attrs, False)
    def handle_startendtag(self, tag, attrs): self.tag(tag, attrs, True)

    def handle_endtag(self, tag):
        self.o.append(f'</{tag}>')
        while self.pila:
            t, extra, congela = self.pila.pop()
            if congela:
                self.fijo -= 1
            if t == tag:
                self.o.append(extra)
                break

    def handle_data(self, d): self.o.append(d)
    def handle_entityref(self, n): self.o.append(f'&{n};')
    def handle_charref(self, n): self.o.append(f'&#{n};')
    def handle_comment(self, d): self.o.append(f'<!--{d}-->')
    def handle_decl(self, d): self.o.append(f'<!{d}>')


def celular(body):
    p = Rehacer()
    p.feed(body)
    p.close()
    return ''.join(p.o)


CSS = """body{width:auto!important;overflow-x:hidden}
.desl{overflow-x:auto;max-width:100%;-webkit-overflow-scrolling:touch;padding-bottom:6px}
.desl::before{content:"Deslizá hacia el costado para ver todo.";display:block;position:sticky;left:0;font:400 13px/1.4 'Chivo',system-ui,sans-serif;color:#CCD8CF;margin-bottom:8px}
h1,h2,h3,p,li{overflow-wrap:break-word}"""
