import sys,re,html as H,shutil
sys.path.insert(0,'/home/user/ds')
import measure as M
import terminos as T
P='/home/user/canvas/project/'
META='<p style="margin: 0; font-size: 14px; line-height: 1.45; color: {{muted}}">Última actualización: <mark style="background: {{hiTint}}; color: {{ink}}; padding: 0 2px">[fecha de publicación]</mark></p>'

PAGES={
 'terminos':dict(title='Términos de uso',lead='El resultado es una ayuda y la decisión es tuya.',intro=T.TER_INTRO,secs=T.TER,kind='T',p='t',short=None,
                 other=('Política de privacidad','privacidad','Qué datos tratamos y qué podés hacer con ellos.'),doc='Ojito · Términos de uso'),
 'privacidad':dict(title='Política de privacidad',lead='Para revisar un repo no te pedimos ningún dato.',intro=T.PRI_INTRO,secs=T.PRI,kind='P',p='p',short=T.PRI_SHORT,
                 other=('Términos de uso','terminos','Cómo funciona Ojito y qué podés esperar de él.'),doc='Ojito · Política de privacidad'),
}
def short_box(extra):
    return ('<div style="background: {{surface}}; border: 1px solid {{line}}; border-radius: 16px; padding: 20px 24px; display: flex; gap: 12px; align-items: flex-start">'
            '<span class="ms" aria-hidden="true" style="font-size: 24px; color: {{ink}}">lock</span>'
            f'<p style="margin: 0; font-size: 16px; line-height: 1.5"><strong>En pocas palabras:</strong> {T.fmt(extra[len("En pocas palabras: "):])}</p></div>')
def other_box(o,sz):
    t,href,desc=o
    return ('<a href="#'+href+'" style="background: {{surface}}; border: 1px solid {{line}}; border-radius: 16px; padding: 20px 24px; display: flex; gap: 12px; align-items: center; color: {{ink}}; text-decoration: none; min-height: 48px">'
            '<span class="ms" aria-hidden="true" style="font-size: 24px">description</span><span style="flex: 1; display: flex; flex-direction: column; gap: 4px">'
            f'<span style="font-family: {{{{fDisplay}}}}; font-size: {sz}px; line-height: 1.25; font-weight: 800">{t}</span><span style="font-size: 16px; line-height: 1.5; color: {{{{muted}}}}">{desc}</span></span>'
            '<span class="ms" aria-hidden="true" style="font-size: 24px">arrow_forward</span></a>')
def idx(secs,p): return '<ul style="margin: 0; padding: 0; list-style: none">'+T.index_links(secs,p)+'</ul>'

def build(src,dst,key,desk):
    d=PAGES[key]; s=open(P+src).read()
    i=s.find('<main'); j=s.find('</main>')+len('</main>')
    W=680 if desk else 358
    sh,shh=T.secs_html(d['secs'],d['kind'],W,d['p'])
    sh=sh.replace('{SZ3}','22' if desk else '20')
    intro=f'<p style="margin: 0; font-size: 18px; line-height: 1.5">{T.fmt(d["intro"])}</p>'
    ih=M.h(d['intro'],W,18,1.5)
    sb='' ; sbh=0
    if d['short']:
        sb=short_box(d['short']); sbh=40+M.h(d['short'],W-48-36,16,1.5)
    if desk:
        hero=(f'<section aria-labelledby="titulo" style="display: flex; flex-direction: column; gap: 12px; max-width: 680px"><h1 id="titulo" style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 56px; line-height: 1.05; font-weight: 800; letter-spacing: -0.5px">{d["title"]}</h1>'
              f'<p style="margin: 0; font-size: 20px; line-height: 1.5; color: {{{{muted}}}}">{d["lead"]}</p>{META}</section>')
        aside=('<aside style="width: 357px; flex: none; display: flex; flex-direction: column; gap: 24px">'
               '<nav aria-label="En esta página" style="background: {{surface}}; border: 1px solid {{line}}; border-radius: 24px; padding: 24px; display: flex; flex-direction: column; gap: 16px">'
               '<h2 style="margin: 0; font-family: {{fDisplay}}; font-size: 22px; line-height: 1.25; font-weight: 800">En esta página</h2>'+idx(d['secs'],d['p'])+'</nav>'
               +other_box(d['other'],22)+T.DUDAS.replace('{SZ}','22')+'</aside>')
        col=f'<div style="flex: 1; min-width: 0; max-width: 680px; display: flex; flex-direction: column; gap: 24px">{intro}{sb}{sh}</div>'
        main=(f'<main id="contenido" style="flex: 1; padding: 40px 72px 64px; display: flex; flex-direction: column; gap: 40px">'
              f'{hero}{T.AVISO}<div style="display: flex; gap: 32px; align-items: flex-start; justify-content: space-between">{col}{aside}</div></main>')
        hh=M.h(d['title'],680,56,1.05,'Bitter',800)+12+M.h(d['lead'],680,20,1.5)+12+21
        colh=ih+(24+sbh if sbh else 0)+24+shh
        asideh=48+28+16+len(d['secs'])*40+24+110+24+100
        H_=73+40+hh+40+T.aviso_h(1136)+40+max(colh,asideh)+64+66
    else:
        hero=(f'<section aria-labelledby="titulo" style="display: flex; flex-direction: column; gap: 12px"><h1 id="titulo" style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 36px; line-height: 1.05; font-weight: 800; letter-spacing: -0.5px">{d["title"]}</h1>'
              f'<p style="margin: 0; font-size: 18px; line-height: 1.5; color: {{{{muted}}}}">{d["lead"]}</p>{META}</section>')
        nav=('<details style="background: {{surface}}; border: 1px solid {{line}}; border-radius: 16px; padding: 0 16px">'
             '<summary style="min-height: 48px; display: flex; align-items: center; gap: 8px; font-size: 16px; font-weight: 700; cursor: pointer; list-style: none"><span class="ms" aria-hidden="true" style="font-size: 20px">list</span>En esta página<span class="ms" aria-hidden="true" style="font-size: 20px; margin-left: auto">expand_more</span></summary>'
             '<div style="padding: 4px 0 16px">'+idx(d['secs'],d['p'])+'</div></details>')
        main=(f'<main id="contenido" style="flex: 1; padding: 24px 16px 40px; display: flex; flex-direction: column; gap: 32px">'
              f'{hero}{T.AVISO}{nav}{intro}{sb}{sh}{other_box(d["other"],20)}{T.DUDAS.replace("{SZ}","20")}</main>')
        hh=M.h(d['title'],358,36,1.05,'Bitter',800)+12+M.h(d['lead'],358,18,1.5)+12+21
        H_=65+24+hh+32+T.aviso_h(358)+32+50+32+ih+(32+sbh if sbh else 0)+32+shh+32+(40+30+M.h(d['other'][2],358-48-72,16,1.5))+32+(40+30+24)+40+88
    H_=int(H_*1.03)+40; H_=(H_+19)//20*20
    s=s[:i]+main+s[j:]
    s=s.replace('Ojito · Términos y privacidad',d['doc'])
    s=re.sub(r'(<div style="position: relative; width: \d+px; height: )\d+(px)', lambda m:m.group(1)+str(H_)+m.group(2), s, count=1)
    s=re.sub(r'("\$preview": \{"width": \d+, "height": )\d+', lambda m:m.group(1)+str(H_), s, count=1)
    open(P+dst,'w').write(s); return H_
if __name__=='__main__':
    shutil.copy('/home/user/canvas/pre_split_Terminos-escritorio.html','/tmp/Terminos-escritorio.base'); shutil.copy('/home/user/canvas/pre_split_Terminos-celular.html','/tmp/Terminos-celular.base')
    for src,base in [('Terminos-escritorio','/tmp/Terminos-escritorio.base'),('Terminos-celular','/tmp/Terminos-celular.base')]:
        shutil.copy(base,P+src+'.dc.html')
    print('t esc',build('Terminos-escritorio.dc.html','Terminos-escritorio.dc.html','terminos',True))
    shutil.copy('/tmp/Terminos-escritorio.base',P+'tmp.html')
    print('p esc',build('tmp.html','Privacidad-escritorio.dc.html','privacidad',True))
    print('t cel',build('Terminos-celular.dc.html','Terminos-celular.dc.html','terminos',False))
    shutil.copy('/tmp/Terminos-celular.base',P+'tmp.html')
    print('p cel',build('tmp.html','Privacidad-celular.dc.html','privacidad',False))
    import os; os.remove(P+'tmp.html')
