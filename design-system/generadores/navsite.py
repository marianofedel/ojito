# Arma el design system navegable de Ojito a partir de los tableros del lienzo.
import re, json, html, os, shutil, sys
sys.path.insert(0,'/home/user/ds')
from navcel import celular, CSS as CEL_CSS
SRC = '/home/user/sup/project'
OUT = '/home/user/navsite'
canvas = json.load(open(f'{SRC}/canvas.json'))
B = canvas['boards']

def slug_of(f):
    return re.sub(r'\.dc\.html$', '', f).lower()

def vals(s):
    m = re.search(r'renderVals\(\)\s*\{(.*?)\n\}', s, re.S)
    body = m.group(1) if m else ''
    v = {}
    for k, q, val in re.findall(r"(\w+):\s*(['\"])(.*?)\2", body):
        v[k] = val
    return v

GO = [  # texto del botón o enlace -> pantalla (sin dispositivo)
    (r'^Ojito$', 'inicio'), (r'^Cómo funciona$', 'como-funciona'),
    (r'Términos', 'terminos'), (r'Privacidad|Política de privacidad', 'privacidad'),
    (r'^Ya analizados$|Buscar en Ya analizados', 'ya-analizados'),
    (r'^(search )?Analizar$|^Revisar|Probar con un ejemplo|Probá con un ejemplo|Analizar el original|Volver a analizar|Volver a intentar', 'analizando'),
    (r'^search Otro|Volver al inicio|Ir al inicio', 'inicio'),
    (r'^Pedir una revisión$', 'pedir-revision'),
    (r'Ver dónde está', 'detalle-senal'),
    (r'^(close|Entendido)$', 'resultado'),
    (r'^Ver qué hacer$', 'si-ya-lo-ejecutaste'),
    (r'Volver al resultado', 'resultado'),
    (r'Usar mi GitHub$|Usar mi cuenta de GitHub$|^Ver qué se usa$|^Entrar con GitHub$|^Entrar$', 'github-antes'),
    (r'Ir a GitHub$', 'github-vuelta'),
    (r'^Salir$', 'inicio'),
]

def target(text):
    for pat, t in GO:
        if re.search(pat, text):
            return t
    return None

def link_tags(body):
    def rep(m):
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', inner)).strip()
        t = target(text)
        href = re.search(r'href="([^"]*)"', attrs)
        if t:
            attrs += f' data-go="{t}"'
        elif href and href.group(1).startswith('#') and len(href.group(1)) > 1 and text != 'Saltar al contenido':
            attrs += ' data-jump'
        return f'<{tag}{attrs}>{inner}</{tag}>'
    return re.sub(r'<(a|button)\b([^>]*)>(.*?)</\1>', rep, body, flags=re.S)

CHILD_JS = r"""
(function(){
var root=document.body.firstElementChild;
var last=0;function size(){var h=Math.ceil(Math.max(root.scrollHeight,root.offsetHeight));if(h!==last){last=h;parent.postMessage({ojito:'h',h:h},'*');}}
addEventListener('load',size);if(window.ResizeObserver)new ResizeObserver(size).observe(root);if(document.fonts)document.fonts.ready.then(size);setTimeout(size,600);
addEventListener('click',function(e){
 var a=e.target.closest('a,button');
 if(a&&a.dataset.go){e.preventDefault();parent.postMessage({ojito:'go',to:a.dataset.go},'*');return;}
 if(a&&a.hasAttribute('data-jump')){e.preventDefault();var el=document.getElementById(a.getAttribute('href').slice(1));if(el){var y=el.getBoundingClientRect().top+scrollY;parent.postMessage({ojito:'y',y:y},'*');}return;}
 if(a)e.preventDefault();
 document.documentElement.classList.remove('pista');void document.documentElement.offsetWidth;document.documentElement.classList.add('pista');
 setTimeout(function(){document.documentElement.classList.remove('pista')},900);
});
var tr=document.querySelector('[data-track]');
if(tr&&!(matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)){
 var raf=0,nx=0,ny=0;
 tr.addEventListener('pointermove',function(e){var r=tr.getBoundingClientRect();nx=(e.clientX-r.left)/r.width-.5;ny=(e.clientY-r.top)/r.height-.5;if(!raf)raf=requestAnimationFrame(function(){raf=0;tr.style.setProperty('--mx',nx.toFixed(3));tr.style.setProperty('--my',ny.toFixed(3));});});
 tr.addEventListener('pointerleave',function(){tr.style.setProperty('--mx',0);tr.style.setProperty('--my',0);});
}
})();
"""

DEFAULTS = {'ok': 'false', 'off': 'true', 'toggle': '', 'goBg': 'rgba(243,241,231,.06)', 'goFg': '#93A89B', 'goCur': 'default'}
CHECK_JS = r"""
(function(){var cb=document.querySelector('input[type=checkbox]'),go=document.querySelector('button[disabled]');
if(!cb||!go)return;cb.addEventListener('change',function(){var on=cb.checked;go.disabled=!on;go.style.background=on?'#F3F1E7':'rgba(243,241,231,.06)';go.style.color=on?'#1F4A3B':'#93A89B';go.style.cursor=on?'pointer':'default';});})();
"""

def render(f, cel=False):
    s = open(f'{SRC}/{f}').read()
    v = {**DEFAULTS, **vals(s)}
    helm = re.search(r'<helmet>(.*?)</helmet>', s, re.S).group(1)
    body = re.search(r'</helmet>(.*?)</x-dc>', s, re.S).group(1).strip()
    # fondo vivo del inicio: sigue al puntero con variables de CSS
    body = (body.replace('{{lightX}}px', 'calc(var(--mx,0) * 70px)').replace('{{lightY}}px', 'calc(var(--my,0) * 50px)')
                .replace('{{markX}}px', 'calc(var(--mx,0) * -18px)').replace('{{markY}}px', 'calc(var(--my,0) * -12px)')
                .replace('{{spotX}}%', 'calc((var(--mx,0) + .5) * 100%)').replace('{{spotY}}%', 'calc((var(--my,0) + .5) * 100%)')
                .replace(' onPointerMove="{{move}}"', ' data-track').replace(' onPointerLeave="{{leave}}"', ''))
    def sub(m):
        k = m.group(1)
        if k not in v:
            raise KeyError(f'{f}: {k}')
        return v[k]
    body = re.sub(r'\{\{(\w+)\}\}', sub, body)
    body = body.replace(' checked="false"', '').replace(' onChange=""', '')
    js = CHILD_JS + (CHECK_JS if 'type="checkbox"' in body else '')
    helm = re.sub(r'\{\{(\w+)\}\}', sub, helm)
    if not f.startswith(('Marca', 'Sistema')):
        body = link_tags(body)
    else:
        body = re.sub(r'Marca (\d\d) · Ojito', r'Identidad visual \1 · Ojito', body)
    if cel:
        body = celular(body)
    w = B[f]['w']
    vp, bw, extra = (f'width={w}', f'{w}px', '') if not cel else ('width=device-width, initial-scale=1', 'auto', CEL_CSS)
    title = html.escape(B[f]['title'])
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="{vp}">
<title>{title}</title>
{helm}
<style>html,body{{margin:0;background:transparent}}body{{width:{bw};overflow:hidden}}[data-go]{{cursor:pointer}}
html.pista [data-go]{{outline:3px solid rgba(194,54,43,.55);outline-offset:3px;border-radius:6px;transition:outline-color .3s}}
@media (prefers-reduced-motion: reduce){{html.pista [data-go]{{transition:none}}}}
{extra}</style>
</head><body>{body}<script>{js}</script></body></html>
"""

def name(f):
    t = B[f]['title']
    t = re.sub(r' · (escritorio|celular)$', '', t)
    t = re.sub(r'^(Marca|Sistema) (\d+) · ', '', t)
    return t

SCREEN_GROUPS = [
    ('Recorrido principal', ['Inicio', 'Analizando', 'Resultado', 'Detalle-senal', 'Si-ya-lo-ejecutaste', 'Pedir-revision']),
    ('Otros resultados', ['Hay-dudas', 'Sin-senales', 'Oficial', 'Oficial-con-alerta', 'Parece-copia', 'Parcial', 'Guardado']),
    ('Páginas', ['Ya-analizados', 'Como-funciona', 'Terminos', 'Privacidad']),
    ('Usar mi GitHub', ['Github-limite', 'Github-antes', 'Github-vuelta', 'Github-activo']),
    ('Errores', ['Error', 'Error-cuenta', 'Error-no-existe', 'Error-github', 'Error-limite', 'Error-ojito', 'Error-sin-conexion', 'Pagina-404']),
]
NICE = {'Resultado': 'Resultado: no conviene', 'Error': 'Enlace que no es de GitHub', 'Error-cuenta': 'El enlace lleva a una cuenta',
        'Error-no-existe': 'No encontramos el repo', 'Error-github': 'GitHub no responde', 'Error-limite': 'Ojito descansa',
        'Error-ojito': 'Algo falló de nuestro lado', 'Error-sin-conexion': 'Sin conexión', 'Pagina-404': 'Página 404',
        'Inicio': 'Inicio', 'Oficial': 'Es el repo oficial',
        'Github-limite': 'Límite, con la opción de tu GitHub', 'Github-antes': 'Antes de usar tu GitHub',
        'Github-vuelta': 'Vuelta de GitHub', 'Github-activo': 'Inicio con tu GitHub', 'Github-otros-casos': 'Otros casos de tu GitHub'}

CUANDO = {  # una línea por pantalla: cuándo aparece
    'Inicio': 'La primera pantalla. Pegás el enlace de un repo y Ojito lo revisa.',
    'Analizando': 'Mientras Ojito revisa el repo, con lo que va mirando paso a paso.',
    'Resultado': 'Cuando Ojito encuentra señales graves y no conviene bajar el repo.',
    'Detalle-senal': 'Se abre al tocar Ver dónde está: explica la señal y muestra dónde aparece.',
    'Si-ya-lo-ejecutaste': 'Para quien ya bajó o ejecutó un repo que no convenía.',
    'Pedir-revision': 'Para contarnos que un resultado te parece equivocado. Lo mira una persona.',
    'Hay-dudas': 'Cuando hay señales para mirar antes de bajarlo, pero ninguna grave.',
    'Sin-senales': 'Cuando Ojito no encuentra señales de riesgo.',
    'Oficial': 'Cuando el repo es el de la cuenta oficial del proyecto.',
    'Oficial-con-alerta': 'Cuando es la cuenta oficial, pero aparece algo raro.',
    'Parece-copia': 'Cuando el repo parece una copia de otro más conocido.',
    'Parcial': 'Cuando Ojito no pudo revisar todo el repo.',
    'Guardado': 'Cuando el repo ya se revisó en las últimas 24 horas y se muestra lo guardado.',
    'Ya-analizados': 'La lista de repos que ya revisamos, con su resultado.',
    'Como-funciona': 'Explica cómo revisa Ojito y qué quiere decir cada resultado.',
    'Terminos': 'Los términos de uso del sitio.',
    'Privacidad': 'La política de privacidad del sitio.',
    'Error': 'Cuando el enlace que pegaste no es de GitHub.',
    'Error-cuenta': 'Cuando el enlace lleva a una cuenta y no a un repo.',
    'Error-no-existe': 'Cuando el repo no existe, se borró o es privado.',
    'Error-github': 'Cuando GitHub no responde.',
    'Error-limite': 'Cuando se terminan las consultas a GitHub de esta hora.',
    'Error-ojito': 'Cuando algo falla del lado de Ojito.',
    'Error-sin-conexion': 'Cuando se corta la conexión a internet.',
    'Pagina-404': 'Cuando se abre una dirección del sitio que no existe.',
    'Github-limite': 'Cuando se terminan las consultas de la hora y aparece la opción de seguir con tu cuenta de GitHub.',
    'Github-antes': 'Antes de ir a GitHub: qué usamos de tu cuenta, qué no, y la casilla para aceptar.',
    'Github-vuelta': 'Cuando volvés de GitHub con tu cuenta puesta y Ojito sigue con la revisión.',
    'Github-activo': 'Con tu cuenta puesta, debajo del campo dice cuántas consultas te quedan.',
    'Github-otros-casos': 'Los avisos para cuando no diste acceso, venció, saliste o tu cuenta también llegó al límite.',
}

routes = []
for f in canvas['order']:
    if f.startswith('Marca'):
        routes.append({'id': slug_of(f).split('-')[0] + '-' + slug_of(f).split('-')[1], 'sec': 'Identidad visual', 'grp': '', 'name': name(f),
                       'num': f[6:8], 'fluid': 1, 'files': {'e': 'p/' + slug_of(f) + '.html', 'c': 'p/' + slug_of(f) + '-celular.html'}, 'w': {'e': B[f]['w'], 'c': 430}, 'h': {'e': B[f]['h'], 'c': round(B[f]['h'] * 1.8)}})
for f in canvas['order']:
    if f.startswith('Sistema'):
        routes.append({'id': 'sistema-' + f[8:10], 'sec': 'Sistema', 'grp': '', 'name': name(f), 'num': f[8:10],
                       'fluid': 1, 'files': {'e': 'p/' + slug_of(f) + '.html', 'c': 'p/' + slug_of(f) + '-celular.html'}, 'w': {'e': B[f]['w'], 'c': 430}, 'h': {'e': B[f]['h'], 'c': round(B[f]['h'] * 1.8)}})
for g, items in SCREEN_GROUPS:
    for base in items:
        fe, fc = base + '-escritorio.dc.html', base + '-celular.dc.html'
        routes.append({'id': base.lower(), 'sec': 'Pantallas', 'grp': g, 'name': NICE.get(base, name(fe)), 'num': '', 'cuando': CUANDO[base],
                       'files': {'e': 'p/' + slug_of(fe) + '.html', 'c': 'p/' + slug_of(fc) + '.html'},
                       'w': {'e': B[fe]['w'], 'c': B[fc]['w']}, 'h': {'e': B[fe]['h'], 'c': B[fc]['h']}})

i = max(k for k, r in enumerate(routes) if r['id'].startswith('github-')) + 1
fo = 'Github-otros-casos.dc.html'
routes.insert(i, {'id': 'github-otros-casos', 'sec': 'Pantallas', 'grp': 'Usar mi GitHub', 'name': NICE['Github-otros-casos'], 'num': '', 'cuando': CUANDO['Github-otros-casos'],
                  'fluid': 1, 'files': {'e': 'p/github-otros-casos.html', 'c': 'p/github-otros-casos-celular.html'}, 'w': {'e': B[fo]['w'], 'c': 430}, 'h': {'e': B[fo]['h'], 'c': round(B[fo]['h'] * 1.8)}})

if os.path.isdir(f'{OUT}/p'):
    shutil.rmtree(f'{OUT}/p')
os.makedirs(f'{OUT}/p')
for f in canvas['order']:
    out = render(f)
    assert '{{' not in out, f
    open(f'{OUT}/p/{slug_of(f)}.html', 'w').write(out)
    if f.startswith(('Marca', 'Sistema')) or f == fo:
        out = render(f, True)
        assert '{{' not in out, f
        open(f'{OUT}/p/{slug_of(f)}-celular.html', 'w').write(out)
import sys; sys.path.insert(0,'/home/user/ds')
BLOB={'general':'e199cf61fd080a6c5a1b5fda34f57ee6','no-conviene':'be381ed1942d2607a77a87163d157447','hay-dudas':'a8a1ced4e4ae73d17f9968fdb1b4a88d','sin-senales':'e24d80d9f45f1c373bf0314ddb190299','oficial':'73b909da850194a8552078f3f03ff5fa','oficial-alerta':'c3cc31e9d2379de516198bd425077da7','parece-copia':'14021b93b60c1ebe5eabfe2919c59deb','incompleta':'09d3122f0c83ce739709ea2ccf26afb0'}
os.makedirs(f'{OUT}/compartir', exist_ok=True)
for k, bid in BLOB.items():
    shutil.copy(f'/home/user/sup/iconos/compartir/compartir-{k}.png', f'{OUT}/compartir/{k}.png')
for fn in os.listdir(f'{OUT}/p'):
    t = open(f'{OUT}/p/{fn}').read()
    for k, bid in BLOB.items():
        t = t.replace(f'/_blob/{bid}', f'../compartir/{k}.png')
    assert '/_blob/' not in t, fn
    open(f'{OUT}/p/{fn}', 'w').write(t)
shutil.copy('/home/user/sup/iconos/logo-tiza.svg', f'{OUT}/logo.svg')
shell = open('/home/user/ds/navsite-shell.html').read().replace('/*RUTAS*/[]', json.dumps(routes, ensure_ascii=False))
open(f'{OUT}/index.html', 'w').write(shell)
print(len(routes), 'rutas,', len(canvas['order']), 'tableros')
