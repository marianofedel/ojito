# Trae las pantallas de Usar mi GitHub al lienzo del design system, con el encabezado y pie de Ojito,
# y suma el botón Usar mi GitHub al encabezado de todas las pantallas.
import re, json, sys
P = '/home/user/pago'
C = '/home/user/canvas/project'

GH_E = ('<button type="button" style="flex: none; height: 44px; padding: 0 18px; border-radius: 999px; border: 1.5px solid {{fieldLine}}; '
        'background: transparent; color: {{ink}}; font: inherit; font-size: 14px; font-weight: 700; display: inline-flex; align-items: center; gap: 6px; white-space: nowrap">'
        '<span class="ms" aria-hidden="true" style="font-size: 20px">login</span>Usar mi GitHub</button>')
GH_C = ('<button type="button" style="flex: none; height: 44px; padding: 0 12px; border-radius: 999px; border: 1.5px solid {{fieldLine}}; '
        'background: transparent; color: {{ink}}; font: inherit; font-size: 14px; font-weight: 700; white-space: nowrap">Usar mi GitHub</button>')
CON_E = ('<span style="flex: none; display: inline-flex; align-items: center; gap: 8px; height: 44px; box-sizing: border-box; padding: 0 6px 0 14px; '
         'border-radius: 999px; border: 1px solid {{line}}; font-size: 14px; color: {{ink}}; white-space: nowrap">'
         '<span class="ms" aria-hidden="true" style="font-size: 20px">account_circle</span>Con tu GitHub'
         '<button type="button" style="height: 32px; padding: 0 12px; border-radius: 999px; border: 0; background: {{wash}}; color: {{ink}}; font: inherit; font-size: 14px; font-weight: 700">Salir</button></span>')
CON_C = ('<button type="button" aria-haspopup="menu" style="flex: none; height: 44px; padding: 0 8px 0 12px; border-radius: 999px; border: 1px solid {{line}}; '
         'background: transparent; color: {{ink}}; font: inherit; font-size: 14px; font-weight: 700; display: inline-flex; align-items: center; gap: 2px; white-space: nowrap">'
         'Tu GitHub<span class="ms" aria-hidden="true" style="font-size: 20px">expand_more</span></button>')

def add_to_header(h, cel, el):
    """Pone el botón o la etiqueta al final del encabezado; en celular, antes del último botón (Otro o Menú)."""
    if 'Usar mi GitHub' in h or 'Tu GitHub' in h:
        return h
    if cel:
        m = list(re.finditer(r'<button\b', h))
        if m:
            i = m[-1].start()
            return h[:i] + el + '\n' + h[i:]
    i = h.rfind('</header>')
    return h[:i] + el + '\n' + h[i:]

def header_of(name):
    s = open(f'{C}/{name}.dc.html').read()
    return re.search(r'<header.*?</header>', s, re.S).group(0)

def footer_of(name):
    s = open(f'{C}/{name}.dc.html').read()
    return re.search(r'<footer.*?</footer>', s, re.S).group(0)

def script_of(name):
    s = open(f'{C}/{name}.dc.html').read()
    return re.search(r'<script type="text/x-dc".*?</script>', s, re.S).group(0)

def helmet_of(name):
    s = open(f'{C}/{name}.dc.html').read()
    return re.search(r'<helmet>.*?</helmet>', s, re.S).group(0)

EXTRA_CSS = 'h1,h2,h3,p{margin:0}button{font:inherit}input[type=checkbox]{accent-color:#1C2150}:focus-visible{outline:2px solid #1C2150;outline-offset:3px;border-radius:4px}\n'
INFO_OLD = 'background: #FBEFB8'

def neutral(s):
    # Avisos informativos: blancos con borde, como en Sistema 11 (el amarillo queda para esperas y guardados).
    s = re.sub(r'background: #FBEFB8; (border: 1px solid transparent; )?', 'background: #FFFFFF; border: 1px solid #DAD6CC; ', s)
    s = s.replace('font-size: 24px; color: #6A4E00;">info', 'font-size: 24px; color: #1C2150;">info')
    return s

def convert(src, dest, ref_header, el, cel, interactive=False):
    s = open(f'{P}/{src}').read()
    s = re.sub(r'\{\{\s*(\w+)\s*\}\}', r'{{\1}}', s)
    ref_dev = 'celular' if cel else 'escritorio'
    hel = helmet_of(ref_header)
    hel = hel.replace('<style>\n', '<style>\n' + EXTRA_CSS, 1)
    s = re.sub(r'<helmet>.*?</helmet>', lambda m: hel, s, count=1, flags=re.S)
    if '<header' in s:
        h = add_to_header(header_of(ref_header), cel, el)
        s = re.sub(r'<header.*?</header>', lambda m: h, s, count=1, flags=re.S)
    if '<footer' in s:
        f = footer_of('Error-limite-' + ref_dev)
        s = re.sub(r'<footer.*?</footer>', lambda m: f, s, count=1, flags=re.S)
    sc = script_of('Error-limite-' + ref_dev)
    w, hgt = (390, 0) if cel else (1280, 0)
    if interactive:
        sc = sc.replace('class Component extends DCLogic {\n',
                        'class Component extends DCLogic {\nstate = { ok: false };\ntoggle = () => this.setState({ ok: !this.state.ok });\n')
        sc = sc.replace('return { ...pal, ...type };',
                        "const ok = this.state.ok;\nreturn { ...pal, ...type, ok, off: !ok, toggle: this.toggle, goBg: ok ? '#1C2150' : '#E8E5DD', goFg: ok ? '#FFFFFF' : '#7A7873', goCur: ok ? 'pointer' : 'default' };")
    s = re.sub(r'<script type="text/x-dc".*?</script>', lambda m: sc, s, count=1, flags=re.S)
    s = neutral(s)
    open(f'{C}/{dest}.dc.html', 'w').write(s)
    return s

MAP = [
    ('Inicio.dc.html', 'Github-inicio-escritorio', 'Inicio-escritorio', GH_E, False, False),
    ('Inicio-celular.dc.html', 'Github-inicio-celular', 'Inicio-celular', GH_C, True, False),
    ('Inicio-con-GitHub.dc.html', 'Github-activo-escritorio', 'Inicio-escritorio', CON_E, False, False),
    ('Inicio-celular.dc.html', 'Github-activo-celular', 'Inicio-celular', CON_C, True, False),
    ('Main.dc.html', 'Github-limite-escritorio', 'Error-limite-escritorio', GH_E, False, False),
    ('Limite-celular.dc.html', 'Github-limite-celular', 'Error-limite-celular', GH_C, True, False),
    ('Antes-de-GitHub.dc.html', 'Github-antes-escritorio', 'Error-limite-escritorio', GH_E, False, True),
    ('Antes-de-GitHub-celular.dc.html', 'Github-antes-celular', 'Error-limite-celular', GH_C, True, True),
    ('Con-tu-GitHub.dc.html', 'Github-vuelta-escritorio', 'Resultado-escritorio', CON_E, False, False),
    ('Con-tu-GitHub-celular.dc.html', 'Github-vuelta-celular', 'Resultado-celular', CON_C, True, False),
    ('Otros-casos.dc.html', 'Github-otros-casos', 'Error-limite-escritorio', GH_E, False, False),
]

if __name__ == '__main__':
    for src, dest, ref, el, cel, inter in MAP:
        s = convert(src, dest, ref, el, cel, inter)
        if dest == 'Github-activo-celular':
            old = 'Gratis y sin crear cuenta · Para repos públicos de GitHub'
            assert old in s
            s = s.replace(old, 'Con tu cuenta de GitHub te quedan 4.997 consultas hasta las 16:12, unas 1.600 revisiones.')
            open(f'{C}/{dest}.dc.html', 'w').write(s)
        print(dest, len(s))
    # Botón en el encabezado de todas las pantallas que ya estaban
    import glob, os
    n = 0
    for f in sorted(glob.glob(f'{C}/*.dc.html')):
        b = os.path.basename(f)
        if b.startswith(('Marca', 'Sistema', 'Github')):
            continue
        s = open(f).read()
        cel = b.endswith('-celular.dc.html')
        def rep(m):
            return add_to_header(m.group(0), cel, GH_C if cel else GH_E)
        t = re.sub(r'<header.*?</header>', rep, s, flags=re.S)
        if t != s:
            open(f, 'w').write(t); n += 1
    print('encabezados con el botón:', n)
