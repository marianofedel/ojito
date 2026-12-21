# Arma de nuevo Marca 05 (paleta y textura) y Sistema 01 (color) para el pizarrón.
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import pizarron as P
from contraste import cr, mix

SRC = '/home/user/sup/nuevos/'
os.makedirs(SRC, exist_ok=True)
HEAD = open('/home/user/sup/orig/project/Sistema-01-color.dc.html').read().split('</helmet>')[0] + '</helmet>\n'
TAIL = '''</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview": {"width": W, "height": H}}'>
class Component extends DCLogic {
renderVals() {
const pal = { bg: '#F5F3EE' };
const type = { fDisplay: "'Bitter', Georgia, serif", fText: "'Chivo', system-ui, sans-serif" };
return { ...pal, ...type };
}
}
</script>
</body>
</html>
'''
LUZ, PANEL = '#275641', '#1A4234'
CARD = 'background: rgba(20,51,40,.55); border: 1px solid {{line}}; border-radius: 20px'
SCRIB = 'M10 40C30 22 52 46 74 28S118 44 140 26 186 40 206 30'

def doc(title, w, h, body):
    return HEAD.replace('<title>Sistema 01 · Color</title>', f'<title>{title}</title>') + \
        f'<div style="width: {w}px; height: {h}px; box-sizing: border-box; padding: 56px 72px; background: {{{{bg}}}}; color: {{{{ink}}}}; font-family: {{{{fText}}}}; display: flex; flex-direction: column; gap: 32px">' + \
        body + '</div>\n' + TAIL.replace('W', str(w)).replace('H', str(h))

def head(eyebrow, h1, p):
    return (f'<div style="display: flex; flex-direction: column; gap: 12px; max-width: 920px">'
            f'<span style="font-size: 14px; font-weight: 700; letter-spacing: .6px; text-transform: uppercase; color: {{{{muted}}}}">{eyebrow}</span>'
            f'<h1 style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 56px; line-height: 1.05; font-weight: 800">{h1}</h1>'
            f'<p style="margin: 0; font-size: 20px; line-height: 1.5; color: {{{{muted}}}}">{p}</p></div>')

def h2(t, p=''):
    return (f'<div style="display: flex; flex-direction: column; gap: 8px"><h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 28px; line-height: 1.2; font-weight: 800">{t}</h2>'
            + (f'<p style="margin: 0; font-size: 16px; line-height: 1.5; color: {{{{muted}}}}; max-width: 820px">{p}</p>' if p else '') + '</div>')

def r(x): return f'{x:.2f}'.replace('.', ',') + ':1'

STOPS = [('#275641', 'Luz', 'Donde el pizarrón se aclara. Nunca más clara que esto.'), ('#21503E', 'Pizarrón', 'El verde de fondo'),
         ('#183C2F', 'Sombra', 'Las esquinas en sombra'), ('#1A4234', 'Panel', 'Cabecera, pie y tarjetas')]
CHALKS = [('#F3F1E7', 'Tiza blanca', 'Texto, logo, botón principal y foco'), ('#CCD8CF', 'Tiza gris', 'Texto secundario y ayudas'),
          ('#FFB4A8', 'Tiza coral', 'No conviene, Parece una copia, señales graves'), ('#F6C27A', 'Tiza naranja', 'Hay dudas'),
          ('#F5D96B', 'Tiza amarilla', 'Resaltar, tildar y señales leves'), ('#B5E3A0', 'Tiza verde', 'Sin señales y Guardado'),
          ('#A8D4F7', 'Tiza celeste', 'Es el repo oficial y nombres de repo')]

def tile_grad(v, hgt=120):
    return f'<div style="height: {hgt}px; border-radius: 14px; border: 1px solid {{{{line}}}}; background: {P.VAR[v][2]}"></div>'

DONDE = {1: 'Inicio, Usar mi GitHub', 2: 'No conviene, Parece una copia, Si ya lo ejecutaste', 3: 'Analizando, Es el oficial, Términos, Privacidad',
         4: 'Hay dudas, Revisión incompleta, Cómo funciona, errores', 5: 'Sin señales, Guardado, Pedir revisión', 6: 'Oficial con alerta, Detalle, Ya analizados, 404'}

def marca05():
    W, H = 1280, 2240
    st = ''.join(f'<div style="display: flex; flex-direction: column; gap: 6px"><span style="height: 56px; border-radius: 12px; background: {c}; border: 1px solid {{{{line}}}}"></span><span style="font-family: {{{{fDisplay}}}}; font-size: 18px; font-weight: 800">{n}</span><span style="font-size: 14px; line-height: 1.4; color: {{{{muted}}}}">{c} · {d}</span></div>' for c, n, d in STOPS)
    row1 = (f'<section aria-label="Verdes del pizarrón" style="{CARD}; padding: 24px; display: grid; grid-template-columns: 1.3fr repeat(4, minmax(0, 1fr)); gap: 20px; align-items: start">'
            + tile_grad(1, 150) + st + '</section>')
    ch = ''.join(f'<div style="{CARD}; padding: 18px; display: flex; flex-direction: column; gap: 8px"><svg width="178" height="53" viewBox="0 0 216 64" aria-hidden="true" style="display: block; width: 100%; max-width: 178px; height: auto"><path d="{SCRIB}" fill="none" stroke="{c}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"></path></svg><span style="font-family: {{{{fDisplay}}}}; font-size: 20px; font-weight: 800; color: {c}">{n}</span><span style="font-size: 15px; line-height: 1.4; color: {{{{muted}}}}">{d}</span><span class="tnum" style="font-size: 14px; color: {{{{muted}}}}">{c} · {r(cr(c, LUZ))} en la parte más clara</span></div>' for c, n, d in CHALKS)
    row2 = f'<section aria-label="Colores de tiza" style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px">{ch}</section>'
    vt = ''.join(f'<div style="display: flex; flex-direction: column; gap: 8px">{tile_grad(v, 110)}<span style="font-family: {{{{fDisplay}}}}; font-size: 18px; font-weight: 800">{P.VAR[v][0]}</span><span style="font-size: 15px; line-height: 1.4; color: {{{{muted}}}}">{P.VAR[v][1]}</span><span style="font-size: 14px; line-height: 1.4; color: {{{{muted}}}}">En: {DONDE[v]}</span></div>' for v in range(1, 7))
    row3 = (f'<section aria-labelledby="t-var" style="{CARD}; padding: 22px 24px; display: flex; flex-direction: column; gap: 16px"><h2 id="t-var" style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 24px; font-weight: 800">Seis degradés que varían</h2>'
            '<p style="margin: 0; font-size: 16px; line-height: 1.5; color: {{muted}}; max-width: 900px">Cada pantalla tiene su luz: cambia de dónde entra, y dos de ellos son un verde más frío o más cálido. Escritorio y celular de la misma pantalla usan el mismo. La luz nunca pasa de #275641, así el texto se lee igual en todos.</p>'
            f'<div style="display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 16px">{vt}</div></section>')
    tick = 'M14 34L32 52L74 10'
    tx = [('Trazo liso', 'Sin grano: solo en la tarjeta de GitHub.', 'background: #F5F3EE', '#1C2150', 'filter: none'),
          ('Tiza con grano', 'Grano y bordes que tiemblan apenas: trazos, títulos, números, íconos y marcas.', 'background: transparent', '#F3F1E7', ''),
          ('Tiza borrada', 'Lo que queda después de pasar el borrador: solo en el fondo.', 'background: transparent', '#F3F1E7', 'filter: url(#tz) blur(1.6px); opacity: .28')]
    t = ''.join(f'<div style="flex: 1; min-width: 0; display: flex; gap: 16px; align-items: center"><span class="sinfx" style="flex: none; width: 112px; height: 84px; border-radius: 14px; border: 1px solid {{{{line}}}}; {bgs}; display: inline-flex; align-items: center; justify-content: center"><svg width="88" height="62" viewBox="0 0 88 62" aria-hidden="true" style="overflow: visible; {fx}"><path d="{tick}" fill="none" stroke="{col}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"></path></svg></span><span style="display: flex; flex-direction: column; gap: 4px"><span style="font-family: {{{{fDisplay}}}}; font-size: 18px; font-weight: 800">{n}</span><span style="font-size: 15px; line-height: 1.4; color: {{{{muted}}}}">{d}</span></span></div>' for n, d, bgs, col, fx in tx)
    t = t.replace('class="sinfx" style="flex: none; width: 112px; height: 84px; border-radius: 14px; border: 1px solid {{line}}; background: #F5F3EE', 'class="gh" style="flex: none; width: 112px; height: 84px; border-radius: 14px; border: 1px solid {{line}}; background: #F5F3EE', 1)
    t = t.replace('class="sinfx" style="flex: none; width: 112px; height: 84px; border-radius: 14px; border: 1px solid {{line}}; background: transparent', 'style="flex: none; width: 112px; height: 84px; border-radius: 14px; border: 1px solid {{line}}; background: transparent')
    row4 = (f'<section aria-labelledby="t-textura" style="{CARD}; padding: 22px 24px; display: flex; flex-direction: column; gap: 16px"><h2 id="t-textura" style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 24px; font-weight: 800">Textura de tiza</h2>'
            f'<div style="display: flex; gap: 24px">{t}</div>'
            '<p style="margin: 0; display: flex; gap: 10px; align-items: flex-start; font-size: 16px; line-height: 1.5; color: {{muted}}"><span class="ms" aria-hidden="true" style="font-size: 22px; color: {{ink}}">visibility</span>El texto corrido va limpio, sin grano, para que se lea bien. El grano va solo en títulos, números, marcas, íconos y dibujos.</p></section>')
    polvo = '<svg width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0; filter: none"><rect width="100%" height="100%" fill="#fff" filter="url(#polvo)" opacity="0.45"></rect></svg>'
    mancha = '<span style="position: absolute; left: -20%; top: 18%; width: 110%; height: 70px; transform: rotate(-8deg); background: radial-gradient(closest-side, rgba(243,241,231,.16), rgba(243,241,231,0))"></span>'
    resto = '<svg class="borr" width="80" height="54" viewBox="0 0 70 60" aria-hidden="true" style="position: absolute; left: 24px; top: 24px; opacity: .3; overflow: visible"><path d="M6 32L24 50L64 8" fill="none" stroke="#F3F1E7" stroke-width="5" stroke-linecap="round"></path></svg>'
    pans = [('1', 'Degradé de verdes', ''), ('2', 'Polvo de tiza', polvo), ('3', 'Manchas de borrador', polvo + mancha), ('4', 'Restos borrados', polvo + mancha + resto)]
    pn = ''.join(f'<div style="display: flex; flex-direction: column; gap: 8px"><div style="position: relative; overflow: hidden; height: 130px; border-radius: 14px; border: 1px solid {{{{line}}}}; background: {P.VAR[1][2]}">{inner}</div><span style="font-size: 15px; color: {{{{muted}}}}"><strong style="color: {{{{ink}}}}">{n}.</strong> {lab}</span></div>' for n, lab, inner in pans)
    row5 = (f'<section aria-labelledby="t-fondo" style="{CARD}; padding: 22px 24px; display: flex; flex-direction: column; gap: 14px"><h2 id="t-fondo" style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 24px; font-weight: 800">Cómo se arma el fondo de cada pantalla</h2>'
            f'<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px">{pn}</div>'
            '<p style="margin: 0; font-size: 16px; line-height: 1.5; color: {{muted}}">En Inicio y en Usar mi GitHub no van restos borrados: ahí manda el buscador.</p></section>')
    body = head('Marca 05 · Ojito', 'Verde pizarrón y tiza', 'Un pizarrón de aula: verdes profundos que se aclaran donde pega la luz, y tiza con grano para los trazos. Sigue siendo verde, nunca negro. Los colores de corrección pasan a ser tizas de color.') + row1 + row2 + row3 + row4 + row5
    open(SRC + 'Marca-05-paleta.dc.html', 'w').write(doc('Marca 05 · Paleta', W, H, body))
    return W, H

TOK = [
 ('Base', [('bg', '#1F4A3B', 'Pizarrón liso: campos y fondo de respaldo cuando no hay degradé'), ('board', None, 'Fondo de cada pantalla: uno de los seis degradés'),
           ('surface', '#1A4234', 'Panel: tarjetas, encabezado, pie y hojas'), ('ink', '#F3F1E7', 'Tiza blanca: texto, botón principal y foco'),
           ('muted', '#CCD8CF', 'Tiza gris: texto secundario, ayudas'), ('line', 'rgba(243,241,231,.24)', 'Bordes de tarjetas y divisores (decorativo)'),
           ('fieldLine', '#9DB8A8', 'Borde de campos y controles: se tiene que ver (3:1)')]),
 ('Veredictos', [('red', '#FFB4A8', 'Tiza coral: No conviene, Parece una copia, señales graves'), ('redTint', 'rgba(255,180,168,.14)', 'Fondo de chips y avisos graves'),
                 ('hi', '#F5D96B', 'Tiza amarilla: trazos, tildes y marcas'), ('hiTint', 'rgba(245,217,107,.14)', 'Fondo de chips leves y del aviso de guardado'),
                 ('hiInk', '#F5D96B', 'Texto sobre hiTint'), ('ochre', '#F6C27A', 'Tiza naranja: marca ? y títulos de Hay dudas'),
                 ('leaf', '#B5E3A0', 'Tiza verde: marca y título de Sin señales y Guardado'), ('sky', '#A8D4F7', 'Tiza celeste: marca y título de Es el repo oficial')]),
 ('Duda y estados', [('ochreInk', '#F6C27A', 'Duda en texto chico: ahora es la misma tiza naranja'), ('ochreTint', 'rgba(246,194,122,.14)', 'Fondo de avisos de duda'),
                     ('inkHover', '#FDFCF7', 'Botón principal al pasar el mouse'), ('inkPress', '#DCD8C8', 'Botón principal al apretar'),
                     ('redHover', '#FFC7BE', 'Botón coral al pasar el mouse'), ('redPress', '#F4A092', 'Botón coral al apretar')]),
 ('Controles', [('wash', 'rgba(243,241,231,.08)', 'Fondo de botón secundario y filas al pasar el mouse'), ('disabledBg', 'rgba(243,241,231,.06)', 'Fondo de control deshabilitado'),
                ('disabledInk', '#93A89B', 'Texto de control deshabilitado'), ('link', '#A8D4F7', 'Nombre de repo fuera de la tarjeta de GitHub')]),
]

def sistema01():
    W, H = 1280, 3320
    def tile(name, val, desc):
        bgv = P.VAR[1][2] if name == 'board' else val
        shown = 'board-1 … board-6' if name == 'board' else val
        return (f'<div style="width: 176px; display: flex; flex-direction: column; gap: 8px"><div style="height: 80px; border-radius: 12px; background: {bgv}; border: 1px solid {{{{line}}}};"></div>'
                f'<div style="display: flex; flex-direction: column; gap: 2px"><span style="font-size: 16px; font-weight: 700">{name}</span><span class="tnum" style="font-size: 14px; color: {{{{muted}}}}; overflow-wrap: anywhere">{shown}</span></div>'
                f'<span style="font-size: 14px; line-height: 1.45; color: {{{{muted}}}}">{desc}</span></div>')
    secs = ''.join(f'<section style="display: flex; flex-direction: column; gap: 12px">{h2(t)}<div style="display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start;">{"".join(tile(*x) for x in items)}</div></section>' for t, items in TOK)
    vt = ''.join(f'<div style="display: flex; flex-direction: column; gap: 8px">{tile_grad(v, 90)}<span style="font-size: 16px; font-weight: 700">board-{v} · {P.VAR[v][0]}</span><span style="font-size: 14px; line-height: 1.45; color: {{{{muted}}}}">{DONDE[v]}</span></div>' for v in range(1, 7))
    degr = (f'<section style="display: flex; flex-direction: column; gap: 12px">{h2("Degradés", "Seis fondos para variar entre pantallas. Escritorio y celular de la misma pantalla comparten el suyo. Encima va el polvo de tiza y las manchas de borrador, siempre detrás del contenido.")}'
            f'<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 20px">{vt}</div></section>')
    rows = [('ink', '#F3F1E7', 'luz', LUZ, 'Texto principal'), ('muted', '#CCD8CF', 'luz', LUZ, 'Texto secundario'),
            ('red', '#FFB4A8', 'luz', LUZ, 'Señal grave sobre el pizarrón'), ('red', '#FFB4A8', 'redTint', mix('#FFB4A8', .14, PANEL), 'Chip grave sobre un panel'),
            ('ochre', '#F6C27A', 'luz', LUZ, 'Hay dudas en texto chico'), ('hiInk', '#F5D96B', 'hiTint', mix('#F5D96B', .14, PANEL), 'Chip leve sobre un panel'),
            ('link', '#A8D4F7', 'surface', PANEL, 'Nombre de repo en una fila'), ('leaf', '#B5E3A0', 'luz', LUZ, 'Sin señales en el título'),
            ('sky', '#A8D4F7', 'luz', LUZ, 'Es el repo oficial en el título'), ('bg', '#1F4A3B', 'ink', '#F3F1E7', 'Botón principal'),
            ('bg', '#1F4A3B', 'red', '#FFB4A8', 'Botón coral'), ('fieldLine', '#9DB8A8', 'luz', LUZ, 'Borde de campo (pide 3:1)'),
            ('placeholder', '#BCCDC2', 'bg', '#1F4A3B', 'Texto de ejemplo en campos')]
    def tr(fn, f, bn, b, where):
        c = cr(f, b); need = 3 if 'Borde' in where else 4.5; ok = c >= need
        chip = ('<span style="display: inline-flex; align-items: center; gap: 4px; height: 26px; box-sizing: border-box; padding: 0 10px 0 8px; border-radius: 999px; background: {{surface}}; color: {{ink}}; border: 1px solid {{line}}; font-size: 13px; font-weight: 700; white-space: nowrap"><span class="ms f" aria-hidden="true" style="font-size: 16px;">'
                + ('verified' if ok else 'error') + f'</span>{"Pasa" if ok else "No pasa"} {str(need).replace(".", ",")}:1</span>')
        sample = (f'<span style="display: inline-flex; align-items: center; justify-content: center; width: 64px; height: 32px; border-radius: 8px; background: {b}; border: 1px solid {{{{line}}}}; color: {f}; font-weight: 700">Aa</span>' if 'Borde' not in where else
                  f'<span style="display: inline-block; width: 64px; height: 32px; box-sizing: border-box; border-radius: 8px; background: {b}; border: 2px solid {f}"></span>')
        td = 'style="font-size: 16px; line-height: 1.45; padding: 10px 16px 10px 0; border-bottom: 1px solid {{line}}; vertical-align: middle"'
        return f'<tr><td class="tnum" {td}>{sample}</td><td class="tnum" {td}>{fn} sobre {bn}</td><td class="tnum" {td}>{where}</td><td class="tnum" {td}>{r(c)}</td><td class="tnum" {td}>{chip}</td></tr>'
    th = 'style="text-align: left; font-size: 14px; font-weight: 700; color: {{muted}}; padding: 0 16px 10px 0; border-bottom: 2px solid {{ink}}"'
    tabla = (f'<section style="display: flex; flex-direction: column; gap: 12px">{h2("Contraste", "Medido con la fórmula de WCAG 2.1 contra la parte más clara del degradé (luz, #275641), que es el peor caso. El texto chico pide 4,5:1; los bordes de campos y los íconos sueltos, 3:1.")}'
             f'<div style="{CARD}; padding: 8px 24px 12px"><table style="width: 100%"><thead><tr><th scope="col" {th}>Muestra</th><th scope="col" {th}>Combinación</th><th scope="col" {th}>Dónde</th><th scope="col" {th}>Contraste</th><th scope="col" {th}>WCAG AA</th></tr></thead><tbody>'
             + ''.join(tr(*x) for x in rows) + '</tbody></table></div></section>')
    reglas = ['El coral es solo para riesgo: No conviene, Parece una copia, señales graves y errores de un campo. Nunca para decorar.',
              'La tiza amarilla es para trazos, tildes y marcas cortas. En texto, solo dentro de un chip leve.',
              'La tiza verde es para lo que salió bien (Sin señales, Guardado) y la celeste para Es el repo oficial. Ninguna de las dos se usa para decorar.',
              'La tarjeta que copia a GitHub queda blanca, con sus propios colores (ghInk #1f2328, ghMuted #59636e, ghLink #0969da, ghLine #d1d9e0, ghSubtle #f6f8fa), pegada con dos cintas.',
              'El fondo es siempre uno de los seis degradés, nunca negro. La luz no pasa de #275641 y el polvo de tiza queda debajo del 20 %.',
              'El grano va en títulos, números, íconos, marcas y dibujos. El texto corrido, los campos y los botones van limpios.']
    reg = f'<section style="display: flex; flex-direction: column; gap: 12px">{h2("Reglas")}<ul style="margin: 0; padding: 0 0 0 20px; display: flex; flex-direction: column; gap: 8px">' + ''.join(f'<li style="font-size: 16px; line-height: 1.5">{x}</li>' for x in reglas) + '</ul></section>'
    body = head('Sistema 01 · Ojito', 'Color', 'La paleta pizarrón con sus usos: verdes de fondo, tizas de color para los veredictos y los estados de botones y campos.') + secs + degr + tabla + reg
    open(SRC + 'Sistema-01-color.dc.html', 'w').write(doc('Sistema 01 · Color', W, H, body))
    return W, H

if __name__ == '__main__':
    out = {'Marca-05-paleta.dc.html': marca05(), 'Sistema-01-color.dc.html': sistema01()}
    P.ORIG = SRC
    for f in out: P.chalkify(f)
    print(out)
