import json
COLOR = {
 # name: (hex, uso)
 'bg': ('#F5F3EE','Papel: fondo de toda la página'),
 'surface': ('#FFFFFF','Hoja: tarjetas, campos, encabezado y pie'),
 'ink': ('#1C2150','Tinta: texto, botón principal, foco'),
 'muted': ('#5F5E5A','Lápiz: texto secundario, ayudas'),
 'line': ('#DAD6CC','Renglón: bordes de tarjetas y divisores (decorativo)'),
 'fieldLine': ('#8C8A84','Borde de campos y controles: se tiene que ver (3:1)'),
 'red': ('#C2362B','Corrección: veredicto No conviene, señales graves'),
 'redTint': ('#FCEBE8','Fondo de chips y tiles graves'),
 'hi': ('#E9C21C','Resaltador: solo trazos y marcas, nunca texto ni fondo de texto largo'),
 'hiTint': ('#FBEFB8','Fondo de chips y tiles leves'),
 'hiInk': ('#6A4E00','Texto sobre hiTint'),
 'ochre': ('#A06F00','Duda: marca ? y títulos grandes de Hay dudas'),
 'ochreInk': ('#8A6000','Duda en texto chico (menos de 24 px)'),
 'ochreTint': ('#FBF1D6','Fondo de avisos de duda'),
 'inkHover': ('#2E3674','Botón principal al pasar el mouse'),
 'inkPress': ('#11153A','Botón principal al apretar'),
 'redHover': ('#A92E24','Botón rojo al pasar el mouse'),
 'redPress': ('#8F261E','Botón rojo al apretar'),
 'wash': ('#E9E7E4','Fondo de botón secundario y filas al pasar el mouse'),
 'disabledBg': ('#E8E5DD','Fondo de control deshabilitado'),
 'disabledInk': ('#7A7873','Texto de control deshabilitado'),
}
GH = {'ghInk':'#1f2328','ghMuted':'#59636e','ghLink':'#0969da','ghLine':'#d1d9e0','ghSubtle':'#f6f8fa'}
SPACE = {'1':4,'2':8,'3':12,'4':16,'5':20,'6':24,'8':32,'10':40,'12':48,'16':64,'20':80}
RADIUS = {'sm':8,'md':12,'lg':16,'xl':24,'full':999}
# type: name -> (family, weight, desk px, mobile px, line-height, uso)
TYPE = {
 'display': ('Bitter',700,72,40,1.05,'Título de Inicio'),
 'title': ('Bitter',800,56,36,1.05,'Veredicto y título de cada página (h1)'),
 'h2': ('Bitter',800,28,24,1.2,'Título de sección'),
 'h3': ('Bitter',800,22,20,1.25,'Título de panel o tarjeta grande'),
 'grade': ('Bitter',800,32,28,1.0,'Número dentro del círculo dibujado'),
 'lead': ('Chivo',400,20,18,1.5,'Bajada debajo del título'),
 'bodyLg': ('Chivo',400,18,18,1.5,'Título de señal, pasos de Qué hacer'),
 'body': ('Chivo',400,16,16,1.5,'Texto corrido, campos, botones'),
 'small': ('Chivo',400,14,14,1.45,'Datos, pie, ayudas de campo'),
 'label': ('Chivo',700,13,13,1.2,'Chips de gravedad y etiquetas'),
}
ICON = {'sm':16,'md':20,'lg':24,'xl':32}
BREAK = [
 # name, from, to, margin, columns, gutter, nota
 ('celular',0,599,16,4,16,'Una columna. Diseño de referencia: 390.'),
 ('celular grande',600,899,24,8,16,'Una columna; los paneles de la derecha pasan abajo en dos columnas.'),
 ('tablet y notebook chica',900,1199,40,12,24,'Aparecen las dos columnas: contenido 8, panel 4.'),
 ('escritorio',1200,None,72,12,32,'Contenedor de 1136 como máximo, centrado. Diseño de referencia: 1280.'),
]
CONTAINER=1136; READING=680
CONTROL = {'sm':40,'md':44,'lg':52,'field':48}
MOTION = {'fast':'150ms','ui':'250ms','draw':'750ms','ease':'cubic-bezier(.65,.05,.3,1)','easeOut':'cubic-bezier(.2,.7,.2,1)'}
SHADOW = {'overlay':'0 24px 60px rgba(28,33,80,.25)'}

def fluid(mn,mx,vmin=390,vmax=1280):
    if mn==mx: return f'{mx}px'
    slope=(mx-mn)/(vmax-vmin); inter=mn-slope*vmin
    return f'clamp({mn}px, {inter:.2f}px + {slope*100:.3f}vw, {mx}px)'

def css():
    o=[':root {','  /* Color: paleta Corrección */']
    o+= [f'  --oj-{k}: {v[0]};  /* {v[1]} */' for k,v in COLOR.items()]
    o+=['  /* Zona GitHub: solo en la tarjeta del repo */']+[f'  --oj-{k}: {v};' for k,v in GH.items()]
    o+=['  /* Espaciado, base 4 */']+[f'  --oj-space-{k}: {v}px;' for k,v in SPACE.items()]
    o+=['  /* Radios */']+[f'  --oj-radius-{k}: {v}px;' for k,v in RADIUS.items()]
    o+=['  /* Alturas de controles */']+[f'  --oj-control-{k}: {v}px;' for k,v in CONTROL.items()]
    o+=['  /* Íconos (Material Symbols Rounded) */']+[f'  --oj-icon-{k}: {v}px;' for k,v in ICON.items()]
    o+=['  /* Tipografía: Boletín */',"  --oj-font-display: 'Bitter', Georgia, serif;","  --oj-font-text: 'Chivo', system-ui, sans-serif;"]
    for k,(fam,w,d,m,lh,u) in TYPE.items():
        o+=[f'  --oj-text-{k}: {fluid(m,d)};  /* {u} */', f'  --oj-leading-{k}: {lh};']
    o+=['  /* Página */',f'  --oj-container: {CONTAINER}px;',f'  --oj-reading: {READING}px;','  --oj-margin: 16px;','  --oj-gutter: 16px;','  --oj-section-gap: 32px;']
    o+=['  /* Movimiento */']+[f'  --oj-motion-{k}: {v};' for k,v in MOTION.items()]
    o+=[f'  --oj-shadow-overlay: {SHADOW["overlay"]};','  --oj-focus: 2px solid var(--oj-ink);','  --oj-focus-offset: 3px;','}']
    o+=['@media (min-width: 600px) { :root { --oj-margin: 24px; } }',
        '@media (min-width: 900px) { :root { --oj-margin: 40px; --oj-gutter: 24px; --oj-section-gap: 40px; } }',
        '@media (min-width: 1200px) { :root { --oj-margin: 72px; --oj-gutter: 32px; } }',
        '@media (max-width: 899px) { :root { --oj-control-sm: 44px; } }',
        '@media (prefers-reduced-motion: reduce) { :root { --oj-motion-fast: 0ms; --oj-motion-ui: 0ms; --oj-motion-draw: 0ms; } }']
    return '\n'.join(o)+'\n'

def js():
    return dict(color={k:{'value':v[0],'uso':v[1]} for k,v in COLOR.items()}, github=GH, space=SPACE, radius=RADIUS, control=CONTROL, icon=ICON,
        type={k:dict(family=f,weight=w,desktop=d,mobile=m,lineHeight=lh,uso=u,css=fluid(m,d)) for k,(f,w,d,m,lh,u) in TYPE.items()},
        breakpoints=[dict(nombre=n,desde=a,hasta=b,margen=mg,columnas=c,medianil=g,nota=t) for n,a,b,mg,c,g,t in BREAK],
        container=CONTAINER, reading=READING, motion=MOTION, shadow=SHADOW, focus={'outline':'2px solid ink','offset':3})
if __name__=='__main__':
    import sys
    out=sys.argv[1]
    open(out+'/tokens.css','w').write(css())
    json.dump(js(),open(out+'/tokens.json','w'),ensure_ascii=False,indent=2)
