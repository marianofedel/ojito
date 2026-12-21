# Pasa los apartados de Términos y Privacidad de legales-ojito.md a los tableros del lienzo.
import re, html, json
from PIL import ImageFont
C = '/home/user/canvas/project'
MD = open('/mnt/project-files/proyectos/ojito/legales-ojito.md').read()
MARK = '<mark style="background: {{hiTint}}; color: {{ink}}; padding: 0 2px">'
P = '<p style="margin: 0; font-size: 16px; line-height: 1.5">'
LI = '<li style="font-size: 16px; line-height: 1.5">'
UL = '<ul style="margin: 0; padding: 0 0 0 24px; display: flex; flex-direction: column; gap: 8px">'
H3 = '<h3 style="margin: 0; font-family: {{fDisplay}}; font-size: 22px; line-height: 1.25; font-weight: 800">'
SEC = '<section id="{id}" style="display: flex; flex-direction: column; gap: 12px;{b}">'
BORDER = ' padding-bottom: 24px; border-bottom: 1px solid {{line}};'
TOC_LI = '<li><a href="#{id}" style="display: flex; align-items: center; min-height: 40px; font-size: 16px; line-height: 1.3; color: {{ink}}">{t}</a></li>'

def inline(t):
    """Corchetes de borrador a marcas, enlaces a Privacidad, negritas."""
    t = t.replace('&#91;', '\x01').replace('\\[', '\x01').replace('\\]', '\x02')
    t = html.escape(t, quote=False)
    out, depth, buf = [], 0, ''
    for ch in t:
        if ch == '\x01':
            if depth == 0:
                out.append(buf); buf = ''
            else:
                buf += '['
            depth += 1
        elif ch == '\x02':
            depth -= 1
            if depth == 0:
                if buf == 'Política de privacidad':
                    out.append('<a href="#privacidad">Política de privacidad</a>')
                elif re.fullmatch(r'[\w.]+@[\w.]+', buf):
                    out.append(MARK + buf + '</mark>')
                else:
                    out.append(MARK + '[' + buf + ']</mark>')
                buf = ''
            else:
                buf += ']'
        else:
            buf += ch
    out.append(buf)
    t = ''.join(out)
    t = re.sub(r'\[([^\]]+)\]\((https://[^)\s]+)\)', r'<a href="\2">\1</a>', t)
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)

def sections(part):
    i = MD.index(f'## {part}')
    j = MD.index('\n## ', i + 5)
    body = MD[i:j]
    secs = re.findall(r'^### (\d+)\. (.+?)\n(.*?)(?=^### |\Z)', body, re.S | re.M)
    return [(int(n), t.strip(), txt.strip()) for n, t, txt in secs]

def block_html(txt):
    parts, items = [], []
    for para in re.split(r'\n\s*\n', txt):
        lines = [l for l in para.split('\n') if l.strip()]
        if lines and all(l.startswith('- ') for l in lines):
            parts.append(UL + ''.join(LI + inline(l[2:]) + '</li>' for l in lines) + '</ul>')
        elif lines:
            parts.append(P + inline(' '.join(lines)) + '</p>')
    return ''.join(parts)

def build(part, pre):
    secs = sections(part)
    out = []
    for k, (n, t, txt) in enumerate(secs):
        b = BORDER if k < len(secs) - 1 else ''
        out.append(SEC.format(id=f'{pre}{n}', b=b) + H3 + html.escape(f'{n}. {t}', quote=False) + '</h3>' + block_html(txt) + '</section>')
    toc = ''.join(TOC_LI.format(id=f'{pre}{n}', t=html.escape(f'{n}. {t}', quote=False)) for n, t, _ in secs)
    return ''.join(out), toc, secs

# medida aproximada para ajustar el alto de los tableros
F16 = ImageFont.truetype('/tmp/fontdl/Chivo.ttf', 16)
F22 = ImageFont.truetype('/tmp/fontdl/Bitter700.ttf', 22)
def lines(text, font, width):
    words, n, cur = text.split(), 1, ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if font.getlength(test) > width and cur:
            n += 1; cur = w
        else:
            cur = test
    return n
def height(secs_html, width):
    h = 0
    for sec in re.findall(r'<section id=.*?</section>', secs_html, re.S):
        h3 = re.sub(r'<[^>]+>', '', re.search(r'<h3.*?</h3>', sec, re.S).group(0))
        h += lines(h3, F22, width) * 27.5
        for kind, inner in re.findall(r'<(p|li)\b[^>]*>(.*?)</\1>', sec, re.S):
            txt = html.unescape(re.sub(r'<[^>]+>', '', inner))
            w = width - (24 if kind == 'li' else 0)
            h += 12 + lines(txt, F16, w) * 24 + (-4 if kind == 'li' else 0)
        h += 24 + 1 + 24
    return h

if __name__ == '__main__':
    report = {}
    for part, pre, base in [('Términos de uso', 't', 'Terminos'), ('Política de privacidad', 'p', 'Privacidad')]:
        secs_html, toc, secs = build(part, pre)
        for dev, width in [('escritorio', 680), ('celular', 358)]:
            f = f'{C}/{base}-{dev}.dc.html'
            s = open(f).read()
            m = re.search(rf'<div style="display: flex; flex-direction: column; gap: 24px">(<section id="{pre}1".*?</section>)</div>', s, re.S)
            assert m, (f, 'secciones')
            old = m.group(1)
            s = s.replace(old, secs_html, 1)
            tm = re.search(rf'<ul style="margin: 0; padding: 0; list-style: none">(<li><a href="#{pre}1".*?)</ul>', s, re.S)
            assert tm, (f, 'indice')
            old_toc = tm.group(1)
            s = s.replace(old_toc, toc, 1)
            dh = height(secs_html, width) - height(old, width)
            dtoc = (len(secs) - old_toc.count('<li>')) * 40 if dev == 'celular' else 0  # en celular el índice está cerrado
            dtoc = 0
            delta = int(round((dh + dtoc) / 20.0)) * 20 + (40 if abs(dh) > 300 else 0)
            hm = re.search(r'(<div style="position: relative; width: \d+px; height: )(\d+)px', s)
            newh = int(hm.group(2)) + delta
            s = s.replace(hm.group(0), hm.group(1) + str(newh) + 'px', 1)
            s = re.sub(r'("\$preview": \{"width": \d+, "height": )\d+', lambda x: x.group(1) + str(newh), s)
            open(f, 'w').write(s)
            report[f'{base}-{dev}.dc.html'] = newh
            print(base, dev, 'secciones', len(secs), 'delta', round(dh), '->', newh)
    c = json.load(open(f'{C}/canvas.json'))
    for k, h in report.items():
        c['boards'][k]['h'] = h
    json.dump(c, open(f'{C}/canvas.json', 'w'), ensure_ascii=False, indent=1)
