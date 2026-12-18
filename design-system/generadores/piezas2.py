import sys,re;sys.path.insert(0,'/home/user/ds');sys.path.insert(0,'/home/user/iconos')
import dslib as D
from piezas import P,BLOB,ICON,B,fix_void
from eye import full, small
I=D.icon
def panel(inner,w=None,pad=24,bg='{{bg}}'):
    ww=f' width: {w}px;' if w else ''
    return f'<div style="box-sizing: border-box;{ww} background: {bg}; border: 1px solid {{{{line}}}}; border-radius: 24px; padding: {pad}px; display: flex; flex-direction: column; gap: 20px">{inner}</div>'
def row(*cols,gap=24,align='flex-start'):
    return f'<div style="display: flex; gap: {gap}px; align-items: {align}; flex-wrap: wrap">'+''.join(cols)+'</div>'
def col(*items,gap=10,w=None):
    ww=f' width: {w}px;' if w else ' flex: 1; min-width: 0;'
    return f'<div style="display: flex; flex-direction: column; gap: {gap}px;{ww}">'+''.join(items)+'</div>'
# ----------------------------------------------------------- avisos
AV={'info':('{{surface}}','1px solid {{line}}','{{ink}}'),'espera':('{{hiTint}}','0','{{hiInk}}'),'problema':('{{redTint}}','0','{{red}}'),'duda':('{{ochreTint}}','0','{{ochreInk}}')}
def aviso(kind,ic,body,title=None,action='',size='md'):
    bg,bd,icc=AV[kind]; pad='16px 18px' if size=='sm' else '18px 24px'
    t=f'<p style="margin: 0; font-size: 18px; line-height: 1.45; font-weight: 700">{title}</p>' if title else ''
    fs=16 if title or size=='sm' else 18
    return (f'<div role="status" style="background: {bg}; border: {bd}; border-radius: 16px; padding: {pad}; display: flex; gap: 14px; align-items: flex-start">'
            f'<span class="ms" aria-hidden="true" style="font-size: 24px; color: {icc}; margin-top: 1px">{ic}</span>'
            f'<div style="flex: 1; display: flex; flex-direction: column; gap: 8px">{t}<p style="margin: 0; font-size: {fs}px; line-height: 1.5">{body}</p>{action}</div></div>')
def small_btn(label,kind='secondary',ic=None):
    st={'primary':'border: 0; background: {{ink}}; color: {{bg}}','secondary':'border: 2px solid {{ink}}; background: transparent; color: {{ink}}'}[kind]
    r=f'<span class="ms" aria-hidden="true" style="font-size: 20px">{ic}</span>' if ic else ''
    return f'<button type="button" style="align-self: flex-start; min-height: 44px; padding: 0 20px; border-radius: 999px; {st}; font: inherit; font-size: 16px; font-weight: 700; display: inline-flex; align-items: center; gap: 8px">{r}{label}</button>'
# ----------------------------------------------------------- vacíos
def search(value='',w=420):
    v=f' value="{value}"' if value else ''
    return (f'<label style="display: flex; align-items: center; gap: 10px; height: 52px; padding: 0 18px; box-sizing: border-box; border-radius: 999px; border: {"2px solid {{ink}}" if value else "1px solid {{line}}"}; background: {{{{surface}}}}; width: {w}px; max-width: 100%"><span class="ms" style="font-size: 24px; color: {{{{muted}}}}">search</span>'
            f'<input type="text"{v} placeholder="Buscar por nombre del repo o de la cuenta" style="flex: 1; min-width: 0; border: 0; background: transparent; font: inherit; font-size: 16px; color: {{{{ink}}}}"></label>')
def filters(active='Todos',labels=('Todos','No conviene','Hay dudas','Sin señales','Oficiales')):
    out=[]
    for l in labels:
        on=l==active
        st='border: 0; background: {{ink}}; color: {{bg}}; font-weight: 700' if on else 'border: 1px solid {{line}}; background: {{surface}}; color: {{ink}}; font-weight: 500'
        out.append(f'<button type="button" aria-pressed="{"true" if on else "false"}" style="min-height: 40px; padding: 0 16px; border-radius: 999px; {st}; font: inherit; font-size: 14px; white-space: nowrap">{l}</button>')
    return '<div role="group" aria-label="Filtrar por resultado" style="display: flex; gap: 8px; flex-wrap: wrap">'+''.join(out)+'</div>'
def empty(ic,text,btn,mobile=False,eye=False):
    pic=(fix_void(f'<svg width="96" height="56" viewBox="2 4 110 64" aria-hidden="true" style="overflow: visible">{full(ink="{{ink}}",hl="{{surface}}")}</svg>') if eye
         else f'<span style="width: 64px; height: 64px; border-radius: 50%; background: {{{{bg}}}}; display: inline-flex; align-items: center; justify-content: center"><span class="ms" aria-hidden="true" style="font-size: 32px; color: {{{{ink}}}}">{ic}</span></span>')
    pad='32px 20px' if mobile else '48px 40px'
    return (f'<div style="background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 24px; padding: {pad}; display: flex; flex-direction: column; align-items: center; gap: 16px; text-align: center">'
            f'{pic}<p style="margin: 0; max-width: 520px; font-size: {18 if mobile else 20}px; line-height: 1.5">{text}</p>{btn}</div>')
VAC=[('Buscaste un repo que todavía no está','usuario/mi-repo','Todos','search_off','Todavía no revisamos ese repo. ¿Querés que le echemos un ojito?',('Revisar ahora','primary','arrow_forward'),False),
     ('Elegiste un filtro sin repos','', 'Oficiales','filter_alt_off','No hay repos con este resultado todavía.',('Ver todos','secondary',None),False),
     ('El día del lanzamiento, sin repos todavía','', None,'', 'Acá van a aparecer los repos que la gente revise con Ojito. Podés ser la primera persona.',('Revisar un repo','primary','arrow_forward'),True)]
def sistema09():
    secs=[]
    for t,val,flt,ic,txt,(bl,bk,bi),eye in VAC:
        ctr='' if flt is None else f'<div style="display: flex; align-items: center; justify-content: space-between; gap: 16px">{search(val)}{filters(flt)}</div>'
        secs.append(D.sec(t,ctr+empty(ic,txt,small_btn(bl,bk,bi),eye=eye),gap=16))
    mob=[]
    for t,val,flt,ic,txt,(bl,bk,bi),eye in VAC:
        ctr='' if flt is None else f'{search(val,326)}{filters(flt,("Todos","No conviene","Hay dudas","Sin señales","Oficiales"))}'
        mob.append(col(D.cap(t),panel(ctr+empty(ic,txt,small_btn(bl,bk,bi),mobile=True,eye=eye),w=358,pad=16),w=358))
    secs.append(D.sec('En el celular',row(*mob,gap=31),'El mismo vacío en columna. El botón queda debajo del texto y la lista no deja un hueco arriba.'))
    return D.board('09','Estados vacíos','Lo que ve la persona en Ya analizados cuando no hay nada para mostrar. Siempre hay un paso siguiente.',''.join(secs),2780)
# ----------------------------------------------------------- pedir revisión
def radio(label,sel=False,err=False):
    bd='2px solid {{ink}}' if sel else ('1px solid {{red}}' if err else '1px solid {{fieldLine}}')
    dot='<span style="width: 10px; height: 10px; border-radius: 50%; background: {{ink}}"></span>' if sel else ''
    return (f'<label style="display: flex; align-items: center; gap: 12px; min-height: 48px; padding: 0 14px; border-radius: 12px; border: {bd}; background: {"{{bg}}" if sel else "{{surface}}"}; font-size: 16px; font-weight: {700 if sel else 400}">'
            f'<span aria-hidden="true" style="flex: none; width: 22px; height: 22px; box-sizing: border-box; border-radius: 50%; border: 2px solid {{{{ink}}}}; display: inline-grid; place-items: center">{dot}</span>{label}</label>')
def errmsg(t,i): return f'<p id="{i}" style="margin: 0; display: flex; gap: 8px; align-items: flex-start; font-size: 14px; line-height: 1.45; font-weight: 700; color: {{{{red}}}}"><span class="ms f" style="font-size: 18px">error</span>{t}</p>'
OPTS=('Una señal no corresponde','Falta una señal','El resultado me parece muy duro','Otra cosa')
def rform(state):
    e=state=='errores'
    fs=('<fieldset style="margin: 0; padding: 0; border: 0; display: flex; flex-direction: column; gap: 8px"'+(' aria-describedby="e1"' if e else '')+'><legend style="font-size: 16px; font-weight: 700; margin-bottom: 8px">¿Qué te parece que está mal?</legend>'
        +(errmsg('Elegí qué te parece que está mal.','e1') if e else '')+''.join(radio(o,sel=(not e and i==0),err=e) for i,o in enumerate(OPTS))+'</fieldset>')
    ta=('<div style="display: flex; flex-direction: column; gap: 8px"><label for="ta" style="font-size: 16px; font-weight: 700">Contanos por qué</label>'
        f'<textarea id="ta" rows="3"{" aria-invalid=\"true\" aria-describedby=\"e2\"" if e else ""} placeholder="Por ejemplo: el comando baja el instalador oficial del proyecto." style="box-sizing: border-box; width: 100%; height: 104px; padding: 14px {15 if e else 16}px; border-radius: 12px; border: {"2px solid {{red}}" if e else "1px solid {{fieldLine}}"}; background: {{{{surface}}}}; color: {{{{ink}}}}; font: inherit; font-size: 16px; line-height: 1.5; resize: vertical">{"" if e else "El comando baja el instalador oficial, está en la documentación del proyecto."}</textarea>'
        +(errmsg('Contanos en una o dos oraciones por qué.','e2') if e else '')+'</div>')
    mv='lucia.paz@ejemplo' if e else 'lucia.paz@ejemplo.com'
    ml=('<div style="display: flex; flex-direction: column; gap: 8px"><label for="ml" style="font-size: 16px; font-weight: 700">Tu mail (opcional)</label>'
        f'<input id="ml" type="email" value="{mv}"{" aria-invalid=\"true\" aria-describedby=\"e3\"" if e else ""} style="box-sizing: border-box; width: 100%; height: 48px; padding: 0 {15 if e else 16}px; border-radius: 12px; border: {"2px solid {{red}}" if e else "1px solid {{fieldLine}}"}; background: {{{{surface}}}}; color: {{{{ink}}}}; font: inherit; font-size: 16px">'
        +(errmsg('Revisá el mail: parece que le falta algo.','e3') if e else '')+'</div>')
    send=B('Enviar pedido','primary',ic='send')
    return f'<form style="display: flex; flex-direction: column; gap: 22px">{fs}{ta}{ml}<div>{send}</div></form>'
def sistema10():
    a=col(D.cap('Al tocar Enviar con lo obligatorio vacío o el mail incompleto. Cada mensaje queda debajo de su campo, y el foco va al primero.'),panel(rform('errores'),pad=24,bg='{{surface}}'),w=540)
    fail=col(D.cap('Si el envío falla. El aviso queda arriba del formulario y lo escrito no se borra.'),
             panel(aviso('problema','error','Lo que escribiste sigue acá; probá de nuevo en un rato.',title='No pudimos enviar tu pedido')+rform('lleno'),pad=24,bg='{{surface}}'),w=540)
    ok_mark=open('/home/user/iconos/mark-sin-senales.svg').read()
    ok_mark=re.sub(r'<svg[^>]*>','<svg width="72" height="72" viewBox="0 0 80 80" aria-hidden="true" style="flex: none; overflow: visible">',ok_mark).replace('#1C2150','{{ink}}')
    ok_mark=fix_void(ok_mark)
    sent=col(D.cap('Después de enviar. Reemplaza al formulario en la misma página.'),
             panel(f'<div style="display: flex; flex-direction: column; gap: 16px; align-items: flex-start">{ok_mark}<h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 32px; line-height: 1.15; font-weight: 800">Gracias, ya lo recibimos</h2>'
                   '<p style="margin: 0; font-size: 18px; line-height: 1.5">Una persona lo va a revisar. Si dejaste tu mail, te contamos qué decidimos.</p>'+small_btn('Volver al resultado','secondary','arrow_back')+'</div>',pad=32,bg='{{surface}}'),w=540)
    body=D.sec('Cuando falta algo',row(a,sent,gap=56))+D.sec('Cuando no se pudo enviar',row(fail,gap=56))
    return D.board('10','Estados del formulario','Pedir una revisión con errores, enviado y con falla al enviar. Los textos salen de la guía de voz.',body,3060)
# ----------------------------------------------------------- avisos
def item(where,comp,w=None):
    return col(D.cap(where),comp,gap=10,w=w)
def sistema11():
    loop='autorenew'
    s1=D.sec('Mientras revisamos',row(
        item('Analizando, después de 20 segundos. Va arriba de la lista de pasos.',aviso('espera','hourglass_top','Está tardando más de lo normal. GitHub a veces responde lento; seguimos revisando.'),w=540),
        item('Inicio, sitio publicado, antes de revisar. Va debajo del campo, en gris.',
             '<p style="margin: 0; display: flex; gap: 8px; align-items: flex-start; font-size: 16px; line-height: 1.5; color: {{muted}}"><span class="ms" aria-hidden="true" style="font-size: 20px; margin-top: 1px">info</span>Primero usamos las consultas a GitHub de tu conexión. Si se terminan, la revisión la hace el servidor de Ojito.</p>'
             '<p style="margin: 0; display: flex; gap: 8px; align-items: flex-start; font-size: 16px; line-height: 1.5; color: {{muted}}"><span class="ms" aria-hidden="true" style="font-size: 20px; margin-top: 1px">info</span>Desde tu conexión alcanzan para 3 revisiones más. Después las hace el servidor de Ojito.</p>'
             '<p style="margin: 0; display: flex; gap: 8px; align-items: flex-start; font-size: 16px; line-height: 1.5; color: {{muted}}"><span class="ms" aria-hidden="true" style="font-size: 20px; margin-top: 1px">info</span>A tu conexión ya no le alcanzan las consultas a GitHub, así que la revisión la hace el servidor de Ojito.</p>',w=540),gap=56))
    s2=D.sec('En el resultado',row(
        item('Resultado guardado. Va arriba del resultado.',aviso('espera','history','Te mostramos lo que encontramos ese día, así no hace falta volver a consultar GitHub. Pasadas 24 horas, lo revisamos de nuevo.',title='Revisado el 17 de diciembre'),w=540),
        item('Resultado guardado de más de un día. Se suma una oración.',aviso('espera','history','Te mostramos lo que encontramos ese día, así no hace falta volver a consultar GitHub. Pasadas 24 horas, lo revisamos de nuevo. Tiene más de un día porque por esta hora Ojito ya no tiene consultas a GitHub. Volvé más tarde para ver uno nuevo.',title='Revisado el 16 de diciembre'),w=540),
        item('Revisado desde el navegador. Aviso chico arriba del pie del resultado.',aviso('info','computer','Lo revisamos desde tu navegador, así que este resultado no se guarda en Ya analizados.',size='sm'),w=540),
        item('Revisión incompleta, con 4 de 9 revisiones o menos. Es la bajada del título.',
             '<div style="display: flex; flex-direction: column; gap: 10px"><p style="margin: 0; font-family: {{fDisplay}}; font-size: 32px; line-height: 1.1; font-weight: 800">No pudimos revisar todo</p><p style="margin: 0; font-size: 18px; line-height: 1.5">Solo pudimos hacer 3 de las 9 revisiones. En esas no hay señales de riesgo, pero son muy pocas para sacar una conclusión.</p></div>',w=540),
        item('Detalle técnico, al final del resultado.','<p style="margin: 0; font-size: 14px; line-height: 1.45; color: {{muted}}">Esta revisión usó 7 consultas a GitHub y leyó 3 archivos como texto.</p>',w=540),
        gap=56))
    s3=D.sec('Cuando algo frena la revisión',row(
        item('Límite en la versión sin servidor. Reemplaza al resultado.',aviso('duda','schedule','GitHub deja hacer pocas revisiones por hora desde cada conexión a internet, y desde la tuya ya no quedan. Podés volver a probar después de las 15:40.',title='GitHub nos frenó por un rato'),w=540),
        item('Falló el control de Cloudflare antes de usar el servidor.',aviso('problema','gpp_maybe','No pudimos confirmar que sos una persona. Es un control para que nadie use Ojito de forma automática. Recargá la página y probá de nuevo.',action=small_btn('Recargar la página','secondary','refresh')),w=540),
        gap=56),'La hora de renovación se escribe siempre igual: “Podés volver a probar después de las 15:40.”')
    leg=D.sec('Cuatro tonos de aviso',row(
        item('Información: borde y fondo blanco.',aviso('info','info','Un dato que conviene saber.',size='sm'),w=252),
        item('Espera o resultado guardado: amarillo.',aviso('espera','history','Algo que pasa con el tiempo.',size='sm'),w=252),
        item('Duda o freno pasajero: ocre.',aviso('duda','schedule','Hay que esperar un rato.',size='sm'),w=252),
        item('Problema: rojo suave.',aviso('problema','error','Algo no funcionó.',size='sm'),w=252),gap=24),'El ícono va siempre a la izquierda en 24 px y el texto en 16 o 18 px. No usamos color solo: cada aviso tiene ícono y texto.')
    return D.board('11','Avisos','Los mensajes cortos que acompañan una revisión: cuando tarda, cuando se guarda, cuando se frena. Textos finales de la guía de voz.',leg+s1+s2+s3,3000)
# ----------------------------------------------------------- marca 09 / 10
def mboard(num,title,desc,body,h):
    return D.board(num,title,desc,body,h).replace(f'Sistema {num} · Ojito',f'{num} · Ojito').replace(f'<title>Sistema {num} · {title}</title>',f'<title>{num} · {title}</title>')
def fav(px,ink='#1C2150',hl='#FFFFFF',lashes=(0,1,2,3,4),k=1.4):
    return fix_void(f'<svg width="{px}" height="{px}" viewBox="1 -16 112 112" aria-hidden="true" style="flex: none">{small(ink=ink,hl=hl,lashes=lashes,k=k)}</svg>')
def appicon(px,rx,side=150,label=''):
    vb=f'{57-side/2} {35.5-side/2} {side} {side}'
    return fix_void(f'<svg width="{px}" height="{px}" viewBox="{vb}" aria-hidden="true" style="flex: none; border-radius: {rx}; box-shadow: 0 1px 0 rgba(28,33,80,.08), 0 8px 24px rgba(28,33,80,.10)"><rect x="{57-side/2}" y="{35.5-side/2}" width="{side}" height="{side}" fill="#F5F3EE"></rect>{full()}</svg>')
def tab(dark):
    bg='#202124' if dark else '#DEE1E6'; tb='#35363A' if dark else '#FFFFFF'; fg='#E8EAED' if dark else '#1F1F1F'
    ic=fav(16,ink='#F5F3EE',hl='#1C2150') if dark else fav(16)
    return (f'<div style="width: 520px; background: {bg}; border-radius: 12px; padding: 8px 8px 0; box-sizing: border-box">'
            f'<div style="width: 260px; height: 36px; background: {tb}; border-radius: 10px 10px 0 0; display: flex; align-items: center; gap: 10px; padding: 0 12px; box-sizing: border-box; font-family: system-ui, sans-serif; font-size: 13px; color: {fg}; white-space: nowrap; overflow: hidden">{ic}<span style="overflow: hidden; text-overflow: ellipsis">Ojito · Antes de bajar un repo, echale un ojito</span></div></div>')
def marca09():
    tabs=D.sec('En la pestaña',row(col(tab(False),D.cap('Navegador claro: ojo azul tinta.'),w=520),col(tab(True),D.cap('Navegador oscuro: el mismo dibujo pasa a color papel. Lo resuelve el SVG solo.'),w=520),gap=56),
               'Es el mismo ojo del logo, simplificado: la pupila rellena en lugar del garabato y el trazo un 40 % más grueso, para que se lea a 16 px.')
    sizes=''.join(col(f'<div style="height: 64px; display: flex; align-items: flex-end">{fav(n, lashes=(1,2,3), k=1.6) if n==16 else fav(n)}</div>',D.tag(f'{n} px'),gap=10,w=88) for n in (16,32,48,64))
    s2=D.sec('Tamaños chicos',row(sizes,gap=24,align='flex-end'),'A 16 px quedan tres pestañas en lugar de cinco, así no se empastan.')
    apps=row(col(appicon(180,'40px'),D.tag('180 px'),D.cap('Ícono de iPhone y iPad. El sistema le redondea las puntas.'),w=220),
             col(appicon(192,'50%',side=184),D.tag('512 px · se recorta en círculo'),D.cap('Ícono de Android. El ojo queda dentro de la zona segura.'),w=220),
             col(appicon(192,'24px'),D.tag('192 y 512 px'),D.cap('Ícono común para el acceso directo.'),w=220),gap=56)
    s3=D.sec('En la pantalla de inicio del teléfono',apps,'Fondo papel y ojo completo, con el garabato de la pupila y el brillo, como en el logo.')
    files=D.table(['Archivo','Para qué'],[
        ['favicon.svg','Pestaña en navegadores actuales, con modo oscuro'],['favicon.ico','Navegadores viejos (16, 32 y 48 px)'],
        ['apple-touch-icon.png','iPhone y iPad, 180 px'],['icon-192.png y icon-512.png','Android y acceso directo'],
        ['icon-maskable-512.png','Android, versión que se recorta'],['site.webmanifest','Nombre, colores e íconos del sitio']],widths=['360px','auto'])
    s4=D.sec('Archivos listos para el código',files,'Están en la carpeta del proyecto, en design-system/iconos. Van en la raíz del sitio.')
    return mboard('09','Íconos del sitio','El ojo de Ojito en la pestaña del navegador y en la pantalla de inicio del teléfono.',tabs+s2+s3+s4,2360)
def marca10():
    g=f'<img src="/_blob/{BLOB["general"]}" alt="Imagen general para compartir: logo de Ojito y la frase Antes de bajar un repo, echale un ojito." width="1136" height="596" style="display: block; width: 1136px; height: 596px; border-radius: 16px; border: 1px solid {{{{line}}}}">'
    s1=D.sec('Imagen general',g,'Para el inicio y cualquier página que no sea un resultado. Mide 1200 × 630 px, el tamaño que usan WhatsApp, LinkedIn, X y Facebook.')
    V=[('no-conviene','No conviene bajarlo'),('hay-dudas','Hay dudas'),('sin-senales','No encontramos señales'),('oficial','Es el repo oficial'),('oficial-alerta','Oficial, pero con algo raro'),('parece-copia','Parece una copia'),('incompleta','Revisión incompleta')]
    cards=''.join(col(f'<img src="/_blob/{BLOB[k]}" alt="Imagen para compartir: {t}" width="556" height="292" style="display: block; width: 556px; height: 292px; border-radius: 12px; border: 1px solid {{{{line}}}}">',D.cap(t),gap=8,w=556) for k,t in V)
    s2=D.sec('Una por resultado',row(cards,gap=24),'Cuando alguien comparte un resultado, la imagen muestra la marca y el título de ese resultado. El nombre del repo va en el texto que acompaña la imagen, así hay siete imágenes fijas y no hace falta armar una por repo.')
    tx=D.table(['Etiqueta','Qué dice'],[
        ['Título de la página','Ojito · usuario/repo: No conviene bajarlo'],['Descripción','Encontramos señales que se usan para instalar programas que roban datos.'],['Imagen','La del resultado, 1200 × 630 px'],['Sitio','Ojito']],widths=['300px','auto'])
    s3=D.sec('El texto que acompaña',tx,'Ejemplo para un resultado. En el inicio va el título del sitio y la frase de la imagen general.')
    return mboard('10','Imagen para compartir','Lo que aparece cuando alguien pega un enlace de Ojito en un chat o una red.',s1+s2+s3,2760)
def build():
    out={}
    for name,fn in (('Marca-09-iconos-del-sitio',marca09),('Marca-10-imagen-para-compartir',marca10),('Sistema-09-estados-vacios',sistema09),('Sistema-10-estados-formulario',sistema10),('Sistema-11-avisos',sistema11)):
        s=fn(); open(P+name+'.dc.html','w').write(s)
        out[name+'.dc.html']=int(re.search(r'"height": (\d+)',s).group(1))
    return out
if __name__=='__main__': print(build())
