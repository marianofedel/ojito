import sys,re,json;sys.path.insert(0,'/home/user/ds');sys.path.insert(0,'/home/user/iconos')
import dslib as D
from eye import full, small, svg as esvg
P='/home/user/canvas/project/'
BLOB={'general':'72d74574606e2f905d59acc0f829b381','no-conviene':'5ce22cfe27c48ea7c3f31d60cf5a59c7','hay-dudas':'059c2d1fa18c43f1e0bd5b9fdefdb3ac','sin-senales':'66c19cc52cef4ca1a64f889f604121ed','oficial':'4ef632e454b6603b1d20d2f5dd8a7ed6','oficial-alerta':'56b5b1b7ab6d0e03e606e836031290f8','parece-copia':'f8cfb77bc65135ea930129c3a3f197ae','incompleta':'d9ae75721f55b8b692eb9df793aeda66'}
ICON=lambda n,sz=24,c='{{ink}}',f=False: f'<span class="ms{" f" if f else ""}" aria-hidden="true" style="font-size: {sz}px; color: {c}">{n}</span>'
# ------------------------------------------------------------ page chrome from Error-*
def chrome(dev):
    s=open(P+f'Error-{dev}.dc.html').read()
    i=s.find('<main'); j=s.find('</main>')+7
    mk=re.search(r'<svg width="96" height="96".*?</svg>' if dev=='escritorio' else r'<svg width="72" height="72".*?</svg>',s,re.S).group(0)
    return s[:i],s[j:],mk
def page(dev,doc_title,main,h,out):
    a,b,_=chrome(dev)
    s=a+main+b
    s=s.replace('<title>Ojito · No pudimos analizar</title>',f'<title>{doc_title}</title>')
    s=re.sub(r'(<div style="position: relative; width: \d+px; height: )\d+(px)',lambda m:m.group(1)+str(h)+m.group(2),s,count=1)
    s=re.sub(r'("\$preview": \{"width": \d+, "height": )\d+',lambda m:m.group(1)+str(h),s,count=1)
    open(P+out,'w').write(s)
def mark(dev,label):
    return chrome(dev)[2].replace('aria-label="No pudimos analizar"',f'aria-label="{label}"')
H1=lambda t,sz: f'<h1 id="veredicto" style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; line-height: 1.05; font-weight: 800; letter-spacing: -0.5px; color: {{{{ink}}}}; font-size: {sz}px">{t}</h1>'
def B(label,kind='primary',ic=None,lead=None,full=False):
    st={'primary':'border: 0; background: {{ink}}; color: {{bg}}','secondary':'border: 2px solid {{ink}}; background: transparent; color: {{ink}}','text':'border: 0; background: transparent; color: {{ink}}; text-decoration: underline; text-underline-offset: 4px; text-decoration-thickness: 2px; padding: 0 4px'}[kind]
    pad='' if kind=='text' else ' padding: 0 24px;'
    l=f'<span class="ms" aria-hidden="true" style="font-size: 22px">{lead}</span>' if lead else ''
    r=f'<span class="ms" aria-hidden="true" style="font-size: 22px">{ic}</span>' if ic else ''
    w=' width: 100%;' if full else ''
    return f'<button type="button" style="min-height: 52px;{pad} border-radius: 999px; {st}; font: inherit; font-size: 18px; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; gap: 8px;{w}">{l}{label}{r}</button>'
def actions(btns,dev):
    if dev=='celular': return '<div style="display: flex; flex-direction: column; gap: 12px; align-items: stretch">'+''.join(btns)+'</div>'
    return '<div style="display: flex; flex-wrap: wrap; gap: 12px; align-items: center">'+''.join(btns)+'</div>'
def form(dev,value,err=None):
    inv=' aria-invalid="true" aria-describedby="u2e"' if err else ''
    bd='2px solid {{red}}' if err else '1px solid {{fieldLine}}'
    pad='18px' if err else '19px'
    col='flex-direction: column; ' if dev=='celular' else ''
    mx='358px' if dev=='celular' else '736px'
    e=(f'<p id="u2e" style="margin: 0; display: flex; gap: 8px; align-items: flex-start; font-size: 16px; line-height: 1.45; color: {{{{red}}}}"><span class="ms f" style="font-size: 20px">error</span>{err}</p>') if err else ''
    return (f'<form style="display: flex; flex-direction: column; gap: 8px; max-width: {mx}"><label for="u2" style="font-size: 16px; font-weight: 700">Enlace del repo</label><div style="display: flex; gap: 8px; {col}">'
            f'<input id="u2" type="text" value="{value}"{inv} style="flex: 1; height: 52px; box-sizing: border-box; padding: 0 {pad}; border-radius: 999px; border: {bd}; background: {{{{surface}}}}; color: {{{{ink}}}}; font: inherit; font-size: 18px">'
            f'<button type="button" style="height: 52px; padding: 0 24px; border-radius: 999px; border: 0; background: {{{{ink}}}}; color: {{{{bg}}}}; font: inherit; font-size: 18px; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; gap: 8px">Revisar<span class="ms" style="font-size: 24px">arrow_forward</span></button></div>{e}</form>')
def box(dev,ic,title,body,extra=''):
    pad='18px' if dev=='celular' else '22px 24px'; sz=20 if dev=='celular' else 22
    return (f'<section style="background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 16px; padding: {pad}; display: flex; gap: 14px; align-items: flex-start">{ICON(ic)}'
            f'<div style="flex: 1; display: flex; flex-direction: column; gap: 8px"><h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: {sz}px; line-height: 1.25; font-weight: 800">{title}</h2><p style="margin: 0; font-size: 16px; line-height: 1.5">{body}</p>{extra}</div></section>')
def linkbox(dev):
    pad='18px' if dev=='celular' else '22px 24px'; sz=20 if dev=='celular' else 22
    return (f'<section style="background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 16px; padding: {pad}; display: flex; flex-direction: column; gap: 10px"><h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: {sz}px; font-weight: 800">Así se ve un enlace que funciona</h2>'
            '<p style="margin: 0; font-size: 18px; line-height: 1.5; overflow-wrap: anywhere"><span style="background: {{hiTint}}; padding: 2px 6px; border-radius: 8px">github.com</span>/nombre-de-la-cuenta/nombre-del-repo</p>'
            '<p style="margin: 0; font-size: 16px; line-height: 1.5; color: {{muted}}">Lo encontrás arriba de todo en la página del repo, en la barra del navegador.</p></section>')
def screen(dev,label,title,lead,inner_after='',boxes=''):
    if dev=='escritorio':
        top=(f'<section aria-labelledby="veredicto" style="display: flex; align-items: flex-start; gap: 28px; padding: 8px 0">{mark(dev,label)}'
             f'<div style="flex: 1; display: flex; flex-direction: column; gap: 16px">{H1(title,56)}<p style="margin: 0; font-size: 20px; line-height: 1.5; max-width: 640px">{lead}</p>{inner_after}</div></section>')
        return (f'<main id="contenido" style="flex: 1; padding: 40px 72px 64px; display: flex; flex-direction: column; gap: 40px">\n'
                f'<div style="max-width: 980px; display: flex; flex-direction: column; gap: 32px">{top}{boxes}</div>\n</main>')
    top=(f'<section aria-labelledby="veredicto" style="display: flex; flex-direction: column; gap: 16px"><div style="display: flex; align-items: center; gap: 16px">{mark(dev,label)}{H1(title,36)}</div>'
         f'<p style="margin: 0; font-size: 18px; line-height: 1.5">{lead}</p>{inner_after}</section>')
    return f'<main id="contenido" style="flex: 1; padding: 24px 16px 40px; display: flex; flex-direction: column; gap: 32px">\n{top}{boxes}\n</main>'
LIM_HORA='Podés volver a probar después de las 15:40.'
ERR=[
 ('Error-cuenta','Falta el nombre del repo','Este enlace lleva a una cuenta. Abrí el repo que querés revisar y copiá el enlace de esa página.',
   lambda d: form(d,'github.com/usuario','Al enlace le falta el nombre del repo.'), lambda d: linkbox(d), (960,1240), 'Error: el enlace lleva a una cuenta'),
 ('Error-no-existe','No encontramos este repo','Puede que el nombre esté mal escrito, que lo hayan borrado o que sea privado. Ojito solo ve repos públicos.',
   lambda d: form(d,'github.com/usuario/repo-que-no-existe'), lambda d: linkbox(d), (960,1200), 'Error: no encontramos el repo'),
 ('Error-github','GitHub no nos está respondiendo','Pasa cuando hay muchas consultas a la vez. Probá de nuevo en unos minutos.',
   lambda d: actions([B('Volver a intentar','primary',lead='refresh',full=d=='celular'),B('Buscar en Ya analizados','secondary',full=d=='celular')],d),
   lambda d: box(d,'history','Puede que ya lo hayamos revisado','Si alguien revisó este repo en las últimas 24 horas, el resultado está en Ya analizados.'), (860,1080), 'Error: GitHub no responde'),
 ('Error-limite','Ojito descansa un rato','Por esta hora ya no quedan consultas a GitHub, ni desde tu conexión ni desde Ojito. Podés buscar el repo en Ya analizados o volver después de las 15:40.',
   lambda d: actions([B('Buscar en Ya analizados','primary',full=d=='celular'),B('Volver al inicio','secondary',full=d=='celular')],d),
   lambda d: box(d,'schedule','¿Por qué pasa?','GitHub deja hacer pocas consultas por hora. Primero usamos las de tu conexión y después las de Ojito. Cuando se terminan las dos, hay que esperar a que se renueven.'), (880,1160), 'Error: Ojito descansa (límite de consultas)'),
 ('Error-ojito','Algo falló de nuestro lado','No es por el repo ni por vos. Probá de nuevo en un rato; si sigue pasando, avisanos.',
   lambda d: actions([B('Volver a intentar','primary',lead='refresh',full=d=='celular'),B('Avisarnos','text',ic='mail')],d), lambda d:'', (720,900), 'Error: falló Ojito'),
 ('Error-sin-conexion','Parece que no hay conexión','Revisá tu wifi o tus datos y probá de nuevo.',
   lambda d: actions([B('Volver a intentar','primary',lead='refresh',full=d=='celular')],d),
   lambda d: box(d,'wifi_off','Lo que pegaste queda guardado','Cuando vuelva la conexión, tocá Volver a intentar y seguimos con el mismo enlace.'), (760,980), 'Error: sin conexión'),
]
def build_errors():
    made=[]
    for key,t,lead,inner,boxes,(he,hc),btitle in ERR:
        for d,h in (('escritorio',he),('celular',hc)):
            page(d,f'Ojito · {t}',screen(d,t,t,lead,inner(d),boxes(d)),h,f'{key}-{d}.dc.html')
            made.append((f'{key}-{d}.dc.html',h,f'{btitle} · {d}'))
    return made
# ------------------------------------------------------------ 404
def eye_inline(w,label='Ojito'):
    inner=full(ink='{{ink}}',hl='{{surface}}')
    return f'<svg width="{w}" height="{round(w*64/110)}" viewBox="2 4 110 64" role="img" aria-label="{label}" style="flex: none; overflow: visible">{inner.replace("/>","></path>").replace("<circle","<circle").replace("></path>","></path>")}</svg>'
def fix_void(s):  # close tags for x-dc parser friendliness
    s=re.sub(r'<path ([^>]*?)/>',r'<path \1></path>',s); s=re.sub(r'<circle ([^>]*?)/>',r'<circle \1></circle>',s); return s
def build_404():
    out=[]
    for d,h in (('escritorio',800),('celular',900)):
        eye=fix_void(f'<svg width="{220 if d=="escritorio" else 150}" height="{round((220 if d=="escritorio" else 150)*64/110)}" viewBox="2 4 110 64" aria-hidden="true" style="flex: none; overflow: visible">{full(ink="{{ink}}",hl="{{surface}}")}</svg>')
        cap='<span style="font-size: 14px; font-weight: 700; letter-spacing: .6px; text-transform: uppercase; color: {{muted}}">Error 404</span>'
        if d=='escritorio':
            main=(f'<main id="contenido" style="flex: 1; padding: 64px 72px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 24px; text-align: center">'
                  f'{eye}{cap}<h1 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 56px; line-height: 1.05; font-weight: 800; letter-spacing: -0.5px">Esta página no existe</h1>'
                  f'<p style="margin: 0; font-size: 20px; line-height: 1.5; max-width: 560px">Le echamos un ojito y no la encontramos.</p><div style="margin-top: 8px">{B("Ir al inicio","primary",ic="arrow_forward")}</div></main>')
        else:
            main=(f'<main id="contenido" style="flex: 1; padding: 48px 16px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 20px; text-align: center">'
                  f'{eye}{cap}<h1 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 36px; line-height: 1.05; font-weight: 800; letter-spacing: -0.5px">Esta página no existe</h1>'
                  f'<p style="margin: 0; font-size: 18px; line-height: 1.5">Le echamos un ojito y no la encontramos.</p><div style="margin-top: 8px; width: 100%">{B("Ir al inicio","primary",ic="arrow_forward",full=True)}</div></main>')
        page(d,'Ojito · Esta página no existe',main,h,f'Pagina-404-{d}.dc.html'); out.append((f'Pagina-404-{d}.dc.html',h,f'Página 404 · {d}'))
    return out
