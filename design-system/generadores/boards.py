import sys; sys.path.insert(0,'/home/user/ds')
from dslib import *
from contrast import cr
OUT='/home/user/canvas/project/'
def row(*items, gap=24, wrap=True, align='flex-start'):
    return f'<div style="display: flex; gap: {gap}px; align-items: {align};{" flex-wrap: wrap;" if wrap else ""}">' + ''.join(items) + '</div>'
def col(*items, gap=12, w=None, style=''):
    ww = f' width: {w}px;' if w else ''
    return f'<div style="display: flex; flex-direction: column; gap: {gap}px;{ww}{style}">' + ''.join(items) + '</div>'
def card(inner, pad=24, gap=16, w=None):
    ww = f' width: {w}px; box-sizing: border-box;' if w else ''
    return f'<div style="background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 16px; padding: {pad}px; display: flex; flex-direction: column; gap: {gap}px;{ww}">{inner}</div>'
def lbl(t): return f'<span style="font-size: 14px; font-weight: 700; color: {{{{ink}}}}">{t}</span>'
def P(t, size=16, color=None, extra=''):
    c = f' color: {color};' if color else ''
    return f'<p style="margin: 0; font-size: {size}px; line-height: 1.5;{c}{extra}">{t}</p>'
def rules(items):
    return '<ul style="margin: 0; padding: 0 0 0 20px; display: flex; flex-direction: column; gap: 8px">' + ''.join(f'<li style="font-size: 16px; line-height: 1.5">{x}</li>' for x in items) + '</ul>'
boards = {}

# ---------------------------------------------------------------- 01 color
def swatch(k):
    hexv, uso = COLOR[k]
    border = ' border: 1px solid {{line}};' if k in ('surface','bg','wash','disabledBg','redTint','hiTint','ochreTint') else ''
    return (f'<div style="width: 176px; display: flex; flex-direction: column; gap: 8px">'
            f'<div style="height: 80px; border-radius: 12px; background: {{{{{k}}}}};{border}"></div>'
            f'<div style="display: flex; justify-content: space-between; gap: 8px"><span style="font-size: 16px; font-weight: 700">{k}</span><span class="tnum" style="font-size: 14px; color: {{{{muted}}}}">{hexv}</span></div>'
            f'<span style="font-size: 14px; line-height: 1.45; color: {{{{muted}}}}">{uso}</span></div>')
groups = [('Base', ['bg','surface','ink','muted','line','fieldLine']),
          ('Veredictos', ['red','redTint','hi','hiTint','hiInk','ochre']),
          ('Duda y estados', ['ochreInk','ochreTint','inkHover','inkPress','redHover','redPress']),
          ('Controles', ['wash','disabledBg','disabledInk'])]
sw = ''.join(sec(t, row(*[swatch(k) for k in ks], gap=16, wrap=False), gap=12) for t,ks in groups)
H=lambda k: COLOR[k][0]
pairs = [('ink','bg','Texto principal'),('muted','bg','Texto secundario'),('red','surface','Veredicto y señal grave'),('red','redTint','Chip grave'),
         ('hiInk','hiTint','Chip leve'),('ochre','bg','Antes: Hay dudas en texto chico'),('ochreInk','ochreTint','Ahora: texto de duda'),
         ('line','surface','Antes: borde de campo'),('fieldLine','surface','Ahora: borde de campo'),('bg','ink','Botón principal'),('surface','red','Botón rojo')]
def verdict(fg,bg,use):
    r = cr(H(fg),H(bg))
    border = 'fieldLine' in (fg,) or 'line' in (fg,)
    need = 3.0 if fg in ('line','fieldLine') else 4.5
    ok = r >= need
    chipk = 'info' if ok else 'grave'
    lab = ('Pasa' if ok else 'No pasa') + (' 3:1' if need==3.0 else ' 4.5:1')
    sample = (f'<span style="display: inline-flex; align-items: center; justify-content: center; width: 64px; height: 32px; border-radius: 8px; background: {{{{{bg}}}}}; border: 1px solid {{{{line}}}}; color: {{{{{fg}}}}}; font-weight: 700">Aa</span>'
              if fg not in ('line','fieldLine') else
              f'<span style="display: inline-block; width: 64px; height: 32px; box-sizing: border-box; border-radius: 8px; background: {{{{{bg}}}}}; border: 2px solid {{{{{fg}}}}}"></span>')
    return [sample, f'{fg} sobre {bg}', use, f'{r:.2f}:1', chip(chipk, lab) if not ok else chip('oficial', lab)]
ct = table(['', 'Combinación', 'Dónde', 'Contraste', 'WCAG AA'], [verdict(*p) for p in pairs])
b1 = (sw + sec('Contraste', ct, 'Medido con la fórmula de WCAG 2.1. El texto chico pide 4.5:1; los bordes de campos y los íconos sueltos, 3:1. Corregimos dos casos: el ocre en texto chico pasa a ochreInk, y los campos dejan el borde line y usan fieldLine.')
      + sec('Reglas', rules(['El rojo es solo para riesgo: veredicto No conviene, Parece una copia, señales graves y errores de un campo. Nunca para decorar.',
                             'El amarillo hi es solo trazo: subrayados, marcas y resaltados cortos. Nunca como color de texto.',
                             'La tarjeta que copia a GitHub usa sus propios colores (ghInk #1f2328, ghMuted #59636e, ghLink #0969da, ghLine #d1d9e0, ghSubtle #f6f8fa) y no se mezcla con la paleta de Ojito.',
                             'Fondo de página siempre bg. Sin fondos negros ni modo oscuro por ahora.'])))
boards['Sistema-01-color'] = ('01', 'Color', 'La paleta Corrección con sus usos y los colores nuevos para estados de botones, campos y la duda en texto chico.', b1, 2500)

# ---------------------------------------------------------------- 02 espacio y forma
bars = ''.join(f'<div style="display: flex; align-items: center; gap: 16px"><span class="tnum" style="width: 88px; font-size: 14px; font-weight: 700">space-{k}</span><span style="height: 20px; width: {v}px; background: {{{{red}}}}; border-radius: 4px"></span><span class="tnum" style="font-size: 14px; color: {{{{muted}}}}">{v} px</span></div>' for k,v in SPACE.items())
uses = rules(['4 y 8: entre ícono y texto, dentro de chips y entre etiqueta y campo.',
              '12 y 16: entre elementos de una tarjeta y entre campos de un formulario.',
              '20 y 24: relleno de tarjetas y paneles; separación entre tarjetas.',
              '32 y 40: entre secciones (32 en celular, 40 desde 900 px).',
              '48 a 80: arriba y abajo de la página y alrededor del inicio.'])
radii = row(*[col(f'<div style="width: 120px; height: 80px; background: {{{{surface}}}}; border: 2px solid {{{{ink}}}}; border-radius: {v if v<999 else 40}px"></div>', lbl(f'radius-{k} · {v if v<999 else "999"} px'), cap(u), gap=8, w=150) for (k,v),u in zip(RADIUS.items(), ['Chips cuadrados, marcas de texto','Campos, ítems de opción, íconos en cuadro','Tarjetas de señal, avisos, acordeón','Paneles laterales, diálogos, encabezado','Botones, buscador, chips'])], gap=24)
borders = row(*[col(f'<div style="width: 150px; height: 56px; box-sizing: border-box; background: {{{{surface}}}}; border-radius: 12px; border: {b}{";" + x if x else ""}"></div>', lbl(n), cap(u), gap=8, w=170) for n,b,x,u in [
    ('1 px line','1px solid {{line}}','','Tarjetas y divisores'),('1 px fieldLine','1px solid {{fieldLine}}','','Campos y controles'),
    ('2 px ink','2px solid {{ink}}','','Opción elegida, botón secundario'),('2 px red','2px solid {{red}}','','Campo con error'),
    ('Foco','1px solid {{fieldLine}}','outline: 2px solid {{ink}}; outline-offset: 3px','Todo lo que se puede tocar')]], gap=24)
shadow = row(col('<div style="width: 220px; height: 120px; background: {{surface}}; border-radius: 24px; box-shadow: 0 24px 60px rgba(28,33,80,.25)"></div>', lbl('shadow-overlay'), cap('0 24 60 tinta al 25 %. Solo diálogos y la hoja de abajo en celular.'), gap=12, w=260),
             col(P('Las tarjetas no llevan sombra: se separan con el borde line sobre el papel. La única sombra liviana es la del buscador del inicio, para que se vea primero.', 16, '{{muted}}'), gap=8, w=520), gap=40)
mot = table(['Token','Valor','Uso'], [['motion-fast','150 ms','Hover y apretar botones'],['motion-ui','250 ms','Abrir acordeón, pestañas, aviso de enlace copiado'],
                                     ['motion-draw','750 ms por trazo','Marcas dibujadas, un trazo por vez'],['ease','cubic-bezier(.65,.05,.3,1)','Trazos dibujados'],
                                     ['easeOut','cubic-bezier(.2,.7,.2,1)','Lo que entra a la pantalla'],['Movimiento reducido','0 ms','Las marcas aparecen completas, sin dibujarse']])
b2 = (row(sec('Espaciado, base 4', col(bars, gap=8)), sec('Cuándo usar cada uno', uses), gap=80, wrap=False)
      + sec('Radios', radii) + sec('Bordes y foco', borders, 'El anillo de foco es igual en todo el sitio: 2 px de tinta separado 3 px. Nunca se saca.')
      + sec('Sombra', shadow) + sec('Movimiento', mot))
boards['Sistema-02-espacio-y-forma'] = ('02', 'Espacio y forma', 'Una escala de espacios de 4 en 4, cinco radios, los bordes, el foco, la única sombra y los tiempos de movimiento.', b2, 2200)

# ---------------------------------------------------------------- 03 tipografía
samples = {'display':'Antes de bajar un repo','title':'No conviene bajarlo','h2':'Señales que encontramos','h3':'Qué hacer ahora','grade':'3',
           'lead':'Encontramos 3 señales graves y 1 leve en este repo.','bodyLg':'Te pide pegar un comando en la Terminal','body':'El README pide que pegues un comando que baja un programa de otro sitio.',
           'small':'Revisado el 14 de diciembre · 9 revisiones','label':'Grave'}
trs = ''
for k,(fam,w,d,m,lh,u) in TYPE.items():
    ff = '{{fDisplay}}' if fam=='Bitter' else '{{fText}}'
    smp = samples[k]
    st = f'font-family: {ff}; font-size: {d}px; line-height: {lh}; font-weight: {w}'
    if k=='label': smp_html = chip('grave', smp)
    else: smp_html = f'<span class="tnum" style="display: block; {st}">{smp}</span>'
    trs += (f'<tr><td style="padding: 16px 24px 16px 0; border-bottom: 1px solid {{{{line}}}}; vertical-align: top; width: 160px"><span style="display: block; font-size: 16px; font-weight: 700">{k}</span><span style="font-size: 14px; color: {{{{muted}}}}">{u}</span></td>'
            f'<td style="padding: 16px 24px 16px 0; border-bottom: 1px solid {{{{line}}}}; vertical-align: top">{smp_html}</td>'
            f'<td class="tnum" style="padding: 16px 0; border-bottom: 1px solid {{{{line}}}}; vertical-align: top; width: 230px; font-size: 14px; line-height: 1.45; color: {{{{muted}}}}">{fam} {w}<br>{d} px escritorio · {m} px celular<br>interlineado {lh}</td></tr>')
tt = f'<table style="width: 100%"><tbody>{trs}</tbody></table>'
b3 = (sec('Escala', tt, 'Bitter para títulos, Chivo para todo lo demás. Entre 390 y 1280 px de ancho los tamaños crecen de forma continua (clamp en tokens.css).')
      + sec('Reglas', rules(['Títulos siempre derechos, nunca en cursiva, en minúscula salvo la primera letra.',
                             'Números en cifras y de ancho fijo, para que no bailen al cambiar.',
                             'El texto corrido no pasa de 680 px de ancho, unas 75 letras por línea.',
                             'Monoespaciada solo para mostrar un comando o una ruta tal como aparece en el repo, a 15 px. En ningún otro lugar.',
                             'Mínimo 14 px para cualquier texto, y 16 px en campos para que el celular no haga zoom.',
                             'Peso: 400 para leer, 700 para etiquetas y botones, 800 solo en Bitter.'])))
boards['Sistema-03-tipografia'] = ('03', 'Tipografía', 'Diez estilos en lugar de los 18 tamaños que había. Cada pantalla usa solo estos.', b3, 1900)

# ---------------------------------------------------------------- 04 grilla
def bp_diag(name, a, b, margin, cols, gut, note, W):
    scale = 300 / W
    inner = 300 - 2*margin*scale
    cw = (inner - (cols-1)*gut*scale)/cols
    colsv = ''.join(f'<span style="position: absolute; top: 0; bottom: 0; left: {margin*scale + i*(cw+gut*scale):.1f}px; width: {cw:.1f}px; background: {{{{redTint}}}}"></span>' for i in range(cols))
    rng = f'{a} a {b} px' if b else f'{a} px o más'
    return col(f'<div style="position: relative; width: 300px; height: 180px; background: {{{{surface}}}}; border: 1px solid {{{{fieldLine}}}}; border-radius: 12px; overflow: hidden">{colsv}</div>',
               f'<span style="font-family: {{{{fDisplay}}}}; font-size: 22px; font-weight: 800; line-height: 1.25">{name}</span>',
               f'<span class="tnum" style="font-size: 16px; font-weight: 700">{rng}</span>',
               cap(f'Margen {margin} · {cols} columnas · medianil {gut}'), P(note, 16), gap=8, w=300)
diags = row(*[bp_diag(n,a,b,mg,c,g,t,W) for (n,a,b,mg,c,g,t),W in zip(BREAK,[390,744,1024,1280])], gap=48, wrap=False)
bt = table(['','Celular','Celular grande','Tablet y notebook chica','Escritorio'], [
    ['Ancho','0 a 599','600 a 899','900 a 1199','1200 o más'],
    ['Encabezado','Logo y botón buscar; menú en hoja','Igual que celular','Logo, menú y buscador','Logo, menú y buscador'],
    ['Resultado','Una columna: veredicto, Qué hacer, señales','Una columna; los paneles en dos columnas','Contenido 8 + panel 4','Contenido 8 + panel 4'],
    ['Altura mínima para tocar','44 px','44 px','40 px','40 px'],
    ['Entre secciones','32 px','32 px','40 px','40 px'],
    ['Arriba y abajo de main','24 y 40','32 y 48','40 y 64','40 y 64']])
b4 = (sec('Cuatro anchos', diags, 'Se diseña para celular y escritorio, y los dos anchos del medio se resuelven con estas reglas. El contenedor llega a 1136 px y se centra.')
      + sec('Qué cambia en cada ancho', bt)
      + sec('Reglas', rules(['Nada se esconde por ser celular: cambia el orden, no el contenido.',
                             'En celular, Qué hacer va justo debajo del veredicto, antes de la lista de señales.',
                             'El panel lateral ocupa 4 columnas (357 px en 1280). El texto de lectura no pasa de 680 px.',
                             'Las imágenes y tarjetas nunca tienen ancho fijo: llenan sus columnas.'])))
boards['Sistema-04-grilla'] = ('04', 'Grilla y anchos', 'Cuatro anchos de pantalla con sus márgenes y columnas, para que el responsive no se invente en el código.', b4, 1900)

# ---------------------------------------------------------------- 05 botones
states = [('normal','Normal'),('hover','Mouse encima'),('press','Apretado'),('focus','Foco'),('disabled','Deshabilitado'),('loading','Cargando')]
vars_ = [('primary','Principal','Analizar','search'),('secondary','Secundario','Compartir','share'),('danger','Rojo','Ver qué hacer',None),('text','Texto','Ver dónde está','arrow_forward')]
th = '<th style="width: 150px"></th>' + ''.join(f'<th scope="col" style="text-align: left; font-size: 14px; font-weight: 700; color: {{{{muted}}}}; padding: 0 12px 12px 0">{n}</th>' for _,n in states)
trs = ''
for v,n,l,ic in vars_:
    cells = ''.join(f'<td style="padding: 12px 12px 12px 0; vertical-align: middle">{btn(v,"md",s,l if s!="loading" else "Revisando", ic if v!="text" else None) if not (v=="text" and ic and s=="normal") else btn(v,"md",s,l,None)}</td>' for s,_ in states)
    trs += f'<tr><th scope="row" style="text-align: left; font-size: 16px; font-weight: 700; padding: 12px 12px 12px 0; vertical-align: middle; border-top: 1px solid {{{{line}}}}">{n}</th>{cells}</tr>'
matrix = f'<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'
sizes = row(*[col(btn('primary', s, 'normal', 'Revisar', 'search'), lbl(f'{s} · {BTN_SIZE[s][0]} px'), cap(u), gap=12, w=220) for s,u in [('sm','Filtros y acciones dentro de tarjetas. En celular sube a 44.'),('md','Casi todo: encabezado, paneles, formularios.'),('lg','La acción principal de Inicio y Error.')]]
            + [col(row(icon_btn('normal'), icon_btn('hover'), icon_btn('focus'), gap=16), lbl('Ícono solo · 44 px'), cap('Cerrar, copiar. Siempre con aria-label.'), gap=12, w=220)], gap=40)
spec = table(['Tamaño','Alto','Relleno a los lados','Letra','Ícono','Espacio ícono y texto'], [['sm','40 px (44 en celular)','16 px','14 px, 700','16 px','6 px'],['md','44 px','20 px','16 px, 700','20 px','8 px'],['lg','52 px','24 px','18 px, 700','24 px','8 px']])
b5 = (sec('Variantes y estados', matrix, 'Todos son píldoras (radio 999). Al apretar se achican al 98 %. Cargando muestra un círculo que se dibuja en loop y el botón no se puede volver a tocar.')
      + row(sec('Tamaños', sizes), gap=40)
      + sec('Medidas', spec)
      + sec('Reglas', rules(['Un solo botón principal por pantalla o por panel.',
                             'El rojo solo para la acción que responde a un riesgo: Ver qué hacer en un resultado que no conviene.',
                             'Texto en infinitivo y específico: Revisar, Volver a analizar, Enviar pedido. Nunca Aceptar u OK.',
                             'El ícono va antes del texto si nombra la acción (buscar, compartir) y después si indica a dónde lleva (flecha).',
                             'En celular, el botón principal de un formulario ocupa todo el ancho.'])))
boards['Sistema-05-botones'] = ('05', 'Botones', 'Cuatro variantes, tres tamaños y todos sus estados. Reemplazan las cinco alturas y los paddings distintos que había.', b5, 1780)

# ---------------------------------------------------------------- 06 formularios
fst = row(*[col(field('Tu mail (opcional)', v, 'nombre@ejemplo.com', s, h, 'email', f'e{i}'), lbl(n), gap=12, w=320) for i,(s,n,v,h) in enumerate([
          ('normal','Normal','', 'Lo usamos solo para contarte qué decidimos.'),('hover','Mouse encima','', 'Lo usamos solo para contarte qué decidimos.'),
          ('focus','Foco','nombre@', 'Lo usamos solo para contarte qué decidimos.'),('error','Error','nombre@', 'Revisá el mail: parece que le falta algo.'),
          ('disabled','Deshabilitado','', 'Lo usamos solo para contarte qué decidimos.')])], gap=40)
urls = col(row(col(url_field('lg','normal',fid='u1'), lbl('Buscador grande · Inicio y Error · 52 px'), gap=12, w=560), col(url_field('md','normal',fid='u2'), lbl('Buscador del encabezado · 44 px'), gap=12, w=440), gap=48),
           row(col(url_field('lg','focus','github.com/editor-abierto/edit',fid='u3'), lbl('Foco'), gap=12, w=560), col(url_field('lg','error','gitlab.com/algo/repo',fid='u4'), f'<span style="display: flex; align-items: center; gap: 6px; font-size: 14px; color: {{{{red}}}}; font-weight: 700">{icon("error",16,fill=True)}Ojito solo revisa repos públicos de GitHub.</span>', lbl('Error'), gap=12, w=560), gap=48), gap=32)
opts = row(col(option('Una señal no corresponde', False, name='o1'), option('Falta una señal', True, name='o1'), option('El resultado me parece muy duro', False, 'hover', name='o1'), option('Opción con foco', False, 'focus', name='o2'), gap=12, w=420),
           col(field('Contanos por qué', '', 'Ejemplo: el comando baja el instalador oficial del proyecto.', 'normal', None, 'textarea', 'ta'), lbl('Texto largo · 120 px de alto, se puede agrandar'), gap=12, w=480), gap=64)
chks = row(col(checkbox('Acepto que mi mail se guarde en servidores de [proveedor] en Estados Unidos.', False, name='k1'), lbl('Sin marcar · así arranca siempre'), gap=12, w=420),
           col(checkbox('Acepto que mi mail se guarde en servidores de [proveedor] en Estados Unidos.', True, name='k2'), lbl('Marcada'), gap=12, w=420),
           col(checkbox('Casilla con foco', False, 'focus', name='k3'), lbl('Foco'), gap=12, w=300), gap=48)
spec = table(['Parte','Medida'], [['Alto del campo','48 px (buscadores: 52 y 44)'],['Radio','12 px; buscadores en píldora'],['Relleno','16 px a los lados; 14 arriba en texto largo'],
                                  ['Etiqueta','16 px, 700, siempre visible arriba, 8 px de separación'],['Ayuda y error','14 px debajo, 8 px de separación; el error con ícono y en rojo'],
                                  ['Letra adentro','16 px, nunca menos'],['Borde','1 px fieldLine; foco 2 px ink; error 2 px red']])
b6 = (sec('Buscador de repos', urls)
      + sec('Campo de texto', fst, 'El error aparece cuando la persona sale del campo, no mientras escribe. El texto del error dice qué falta, no qué hizo mal.')
      + sec('Opciones y texto largo', opts, 'Las opciones son radios en tarjeta: toda la tarjeta se toca, mínimo 48 px. La elegida lleva borde de 2 px y texto en 700.')
      + sec('Casilla', chks, 'Cuadro de 22 px con borde de 2 px en tinta; marcada, rellena con tilde. Toda la línea se toca. Una casilla de consentimiento siempre arranca sin marcar y solo aparece cuando hace falta.')
      + sec('Medidas', spec)
      + sec('Reglas', rules(['Lo opcional se marca con (opcional); lo obligatorio no lleva asterisco.',
                             'Nunca un placeholder como única etiqueta: el buscador tiene etiqueta para lectores de pantalla.',
                             'El botón de enviar no se deshabilita: si falta algo, se marca el campo y el foco va ahí.'])))
boards['Sistema-06-formularios'] = ('06', 'Formularios', 'Buscador, campos, opciones, casillas y texto largo con sus estados. Un solo alto, un solo radio y un borde que se ve.', b6, 2620)

# ---------------------------------------------------------------- 07 componentes
chips = row(*[chip(k) for k in CHIP], gap=12, align='center')
filters = row(*[f'<button type="button" aria-pressed="{"true" if i==0 else "false"}" style="height: 40px; padding: 0 16px; border-radius: 999px; border: {"2px solid {{ink}}" if i==0 else "1px solid {{fieldLine}}"}; background: {"{{ink}}" if i==0 else "{{surface}}"}; color: {"{{bg}}" if i==0 else "{{ink}}"}; font: inherit; font-size: 14px; font-weight: 700">{t}</button>' for i,t in enumerate(['Todos','No conviene','Hay dudas','Sin señales','Oficiales'])], gap=8)
sig = card(row(f'<span style="width: 44px; height: 44px; border-radius: 12px; background: {{{{redTint}}}}; color: {{{{red}}}}; display: inline-flex; align-items: center; justify-content: center; flex: none">{icon("terminal",24)}</span>',
               col(row(chip('grave'), gap=8), f'<h3 style="margin: 0; font-size: 18px; line-height: 1.5; font-weight: 700">Te pide pegar un comando en la Terminal</h3>', P('El README pide que pegues un comando que baja un programa de otro sitio y lo abre.', 16, '{{muted}}'), btn('text','sm','normal','Ver dónde está','arrow_forward'), gap=8, style=' flex: 1'), gap=16, wrap=False), w=560)
panels = row(
    f'<section style="width: 357px; box-sizing: border-box; background: {{{{ink}}}}; color: {{{{bg}}}}; border-radius: 24px; padding: 24px; display: flex; flex-direction: column; gap: 12px"><h3 style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 22px; line-height: 1.25; font-weight: 800">Qué hacer</h3>{P("No lo bajes. Si querés este programa, buscá el repo oficial.", 16)}</section>',
    f'<section style="width: 357px; box-sizing: border-box; background: {{{{surface}}}}; border: 2px solid {{{{red}}}}; border-radius: 24px; padding: 22px; display: flex; flex-direction: column; gap: 12px"><h3 style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 22px; line-height: 1.25; font-weight: 800">¿Ya lo ejecutaste?</h3>{P("Hacé esto ahora. No es tu culpa.", 16)}{btn("danger","md","normal","Ver los pasos")}</section>',
    f'<section style="width: 357px; box-sizing: border-box; background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 24px; padding: 24px; display: flex; flex-direction: column; gap: 12px"><h3 style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 22px; line-height: 1.25; font-weight: 800">Datos del repo</h3>{P("Creado hace 6 días · cuenta de 9 días", 14, "{{muted}}")}</section>', gap=32, wrap=False)
def notice(kind, title, text):
    bg, fg, ic = {'info':('{{surface}}','{{ink}}','info'),'duda':('{{ochreTint}}','{{ochreInk}}','help'),'grave':('{{redTint}}','{{red}}','error')}[kind]
    b = ' border: 1px solid {{line}};' if kind=='info' else ''
    return f'<div role="note" style="width: 357px; box-sizing: border-box; background: {bg};{b} border-radius: 16px; padding: 16px 20px; display: flex; gap: 12px; align-items: flex-start">{icon(ic,24,fg,True)}<p style="margin: 0; font-size: 16px; line-height: 1.5"><strong style="color: {fg}">{title}</strong> {text}</p></div>'
notices = row(notice('info','Ojito es una ayuda,','no una garantía.'), notice('duda','No pudimos revisar todo.','Falta la parte de Releases.'), notice('grave','No conviene bajarlo.','Encontramos 3 señales graves.'), gap=32, wrap=False)
tabs = ('<div role="tablist" style="display: flex; gap: 24px; border-bottom: 1px solid {{line}}">'
        + ''.join(f'<button type="button" role="tab" aria-selected="{"true" if i==0 else "false"}" style="position: relative; min-height: 44px; padding: 0 4px; border: 0; background: transparent; color: {"{{ink}}" if i==0 else "{{muted}}"}; font: inherit; font-size: 16px; font-weight: {700 if i==0 else 400}">{t}' + ('<svg width="100%" height="8" viewBox="0 0 100 8" preserveAspectRatio="none" aria-hidden="true" style="position: absolute; left: 0; bottom: -4px"><path d="M2 5C20 3 45 6 70 4S95 4 98 3" fill="none" stroke="{{ink}}" stroke-width="3" stroke-linecap="round" vector-effect="non-scaling-stroke"></path></svg>' if i==0 else '') + '</button>' for i,t in enumerate(['Señales (4)','Revisiones (9)','Datos']))
        + '</div>')
acc = ('<details open style="width: 560px; box-sizing: border-box; background: {{surface}}; border: 1px solid {{line}}; border-radius: 16px; padding: 0 24px">'
       '<summary style="min-height: 56px; display: flex; align-items: center; gap: 12px; font-size: 16px; font-weight: 700; list-style: none; cursor: pointer">Qué revisamos<span class="ms" aria-hidden="true" style="font-size: 24px; margin-left: auto">expand_less</span></summary>'
       '<div style="padding: 0 0 20px">' + P('Nueve revisiones sobre el README, los archivos para bajar, el historial y la cuenta.', 16, '{{muted}}') + '</div></details>')
checks = ('<ul style="width: 560px; margin: 0; padding: 0; list-style: none">' + ''.join(
    f'<li style="min-height: 52px; display: flex; align-items: center; gap: 12px; border-bottom: 1px solid {{{{line}}}}; font-size: 16px">{icon(ic,24,c,True)}<span style="flex: 1">{t}</span><span style="font-size: 14px; color: {{{{muted}}}}">{e}</span></li>'
    for ic,c,t,e in [('check_circle','{{ink}}','Archivos para bajar','Sin señales'),('error','{{red}}','Comandos en el README','1 grave'),('help','{{ochre}}','Releases','No se pudo revisar')]) + '</ul>')
dialog = row(
    '<div role="dialog" aria-label="Detalle" style="width: 480px; box-sizing: border-box; background: {{surface}}; border-radius: 24px; padding: 24px; box-shadow: 0 24px 60px rgba(28,33,80,.25); display: flex; flex-direction: column; gap: 16px">'
    + row(f'<h3 style="margin: 0; flex: 1; font-family: {{{{fDisplay}}}}; font-size: 22px; line-height: 1.25; font-weight: 800">Antes de ir a GitHub</h3>', icon_btn(), gap=16, wrap=False, align='center')
    + P('Vas a ir a la página del repo en GitHub. Mirá, pero no bajes ni ejecutes nada desde ahí.', 16) + row(btn('primary','md','normal','Ir a GitHub','open_in_new'), btn('secondary','md','normal','Quedarme'), gap=12) + '</div>',
    '<div style="width: 300px; box-sizing: border-box; background: {{surface}}; border-radius: 24px 24px 0 0; padding: 12px 16px 24px; box-shadow: 0 24px 60px rgba(28,33,80,.25); display: flex; flex-direction: column; gap: 12px"><span style="align-self: center; width: 40px; height: 4px; border-radius: 999px; background: {{fieldLine}}"></span>'
    + P('<strong>En celular, hoja de abajo.</strong> Mismo contenido, radio 24 arriba y una manija para cerrarla.', 16) + '</div>',
    '<div role="status" style="height: 48px; box-sizing: border-box; padding: 0 20px; border-radius: 999px; background: {{ink}}; color: {{bg}}; display: inline-flex; align-items: center; gap: 8px; font-size: 16px; font-weight: 700">' + icon('check',20) + 'Enlace copiado</div>', gap=48, wrap=False, align='flex-start')
b7 = (row(sec('Chips de gravedad', col(chips, cap('26 px de alto, 13 px en 700, ícono relleno de 16. El color nunca va solo: siempre con ícono y palabra.'), gap=12)),
          sec('Filtros', col(filters, cap('40 px (44 en celular). El activo, relleno de tinta.'), gap=12)), gap=80)
      + row(sec('Tarjeta de señal', sig, 'Radio 16, relleno 24, borde line. Ícono en cuadro de 44 con radio 12.'),
            sec('Pestañas', col(tabs, cap('44 px de alto. La activa va en 700 con un subrayado dibujado en tinta.'), gap=12)), gap=64, wrap=False)
      + sec('Paneles laterales', panels, 'Radio 24 y relleno 24. Tres tipos: tinta para Qué hacer, borde rojo para ¿Ya lo ejecutaste? y neutro para datos.')
      + sec('Avisos', notices, 'Radio 16, relleno 16 y 20. La primera frase en negrita dice lo importante.')
      + row(sec('Acordeón', acc), sec('Lista de revisiones', col(checks, cap('Cada fila mínimo 52 px. El resultado se lee con ícono y texto, no solo con color.'), gap=12)), gap=64, wrap=False)
      + sec('Diálogo, hoja y aviso breve', dialog, 'El aviso breve aparece abajo al centro durante 3 segundos y se anuncia a lectores de pantalla.'))
boards['Sistema-07-componentes'] = ('07', 'Componentes', 'Las piezas que se repiten en los resultados y las páginas, con una sola medida para cada cosa.', b7, 2300)

# ---------------------------------------------------------------- 08 encabezado, pie y página
def schematic(w, h, blocks, label):
    inner = ''.join(f'<span style="position: absolute; left: {x}px; top: {y}px; width: {bw}px; height: {bh}px; box-sizing: border-box; border-radius: 8px; background: {bg}; border: 1px solid {{{{line}}}}; font-size: 13px; font-weight: 700; color: {fg}; display: flex; align-items: center; justify-content: center; text-align: center; padding: 4px">{t}</span>' for x,y,bw,bh,t,bg,fg in blocks)
    return col(f'<div style="position: relative; width: {w}px; height: {h}px; background: {{{{bg}}}}; border: 1px solid {{{{fieldLine}}}}; border-radius: 12px; overflow: hidden">{inner}</div>', lbl(label), gap=8)
S='{{surface}}'; I='{{ink}}'; R='{{redTint}}'; B='{{bg}}'
desk = schematic(560, 420, [(20,0,520,36,'Encabezado',S,I),(36,56,488,64,'Veredicto y marca',S,I),(36,136,320,200,'Señales y revisiones · 8 columnas',S,I),
                            (372,136,152,72,'Qué hacer · 4',I,B),(372,216,152,56,'¿Ya lo ejecutaste?',R,I),(372,280,152,56,'Datos del repo',S,I),(20,384,520,36,'Pie',S,I)], 'Escritorio y tablet: contenido 8 + panel 4')
mob = schematic(200, 420, [(8,0,184,32,'Encabezado',S,I),(16,44,168,56,'Veredicto',S,I),(16,108,168,48,'Qué hacer',I,B),(16,164,168,40,'¿Ya lo ejecutaste?',R,I),
                           (16,212,168,108,'Señales y revisiones',S,I),(16,328,168,40,'Datos del repo',S,I),(8,384,184,36,'Pie',S,I)], 'Celular: una columna, Qué hacer arriba')
hd = table(['Parte','Escritorio','Celular'], [['Encabezado','Margen 48 a los lados, relleno 12 y 24, radio 0 0 24 24, logo de 30','Margen 8, relleno 8 y 8, radio 0 0 16 16, logo de 26'],
                                              ['Bordes del contenido','El logo y el texto quedan alineados a 72, igual que main','Alineados a 16, igual que main'],
                                              ['Menú','Dos enlaces en píldora y buscador de 44','Botón de 44 que abre una hoja con el menú y el buscador'],
                                              ['Pie','Igual que el encabezado, radio 24 24 0 0; texto 14','Igual, con los enlaces en dos líneas'],
                                              ['Main','Relleno 40 arriba, 72 a los lados, 64 abajo; secciones cada 40','Relleno 24, 16 y 40; secciones cada 32']])
b8 = (row(sec('Plantilla de resultado', row(desk, mob, gap=40, wrap=False)),
          sec('Orden en celular', rules(['Veredicto con su marca dibujada.','Qué hacer, siempre visible sin bajar mucho.','¿Ya lo ejecutaste?, solo en resultados rojos.','Señales, después revisiones.','Datos del repo y compartir.']), gap=16), gap=64, wrap=False)
      + sec('Encabezado, pie y márgenes', hd, 'Antes el encabezado tenía su texto en 56 y la página en 72, y no quedaban alineados. Ahora todo arranca en el mismo borde.')
      + sec('Archivos para el código', P('Los tokens están en proyectos/ojito/design-system/tokens.css y tokens.json, con los nombres de este sistema (--oj-ink, --oj-space-4, --oj-text-title) y los tamaños fluidos ya calculados.', 16)))
boards['Sistema-08-pagina'] = ('08', 'Encabezado, pie y página', 'Cómo se arma cada página: encabezado, pie, márgenes y el orden de un resultado en cada ancho.', b8, 1700)

if __name__ == '__main__':
    for name,(num,title,desc,body,h) in boards.items():
        open(OUT+name+'.dc.html','w').write(board(num,title,desc,body,h))
        print(name, h, len(body))
