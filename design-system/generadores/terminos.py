import sys,re,html as H
sys.path.insert(0,'/home/user/ds')
import measure as M
P='/home/user/canvas/project/'
import html as _h
def clean(l):
    l=l.replace('\\[','[').replace('\\]',']').replace('&#91;','[')
    return l
t=open('/home/user/ds/voz4.md').read()
a=t.index('## Términos de uso'); b=t.index('## Política de privacidad'); c=min(t.index(x) for x in ('## Qué falta','## Decisiones tomadas') if x in t)
def lines(x): return [clean(l) for l in x.split('\n') if l.strip() and not l.startswith('*Borrador') and not l.startswith('**Términos de uso de') and not l.startswith('**Política de privacidad de') and not l.startswith('Última actualización') and not l.startswith('## ')]
LT=lines(t[a:b]); LP=lines(t[b:c])
def parse(lines):
    secs=[]; cur=None
    for l in lines:
        if l.startswith('### '):
            cur={'title':l[4:].strip(),'items':[]}; secs.append(cur)
        elif cur is not None: cur['items'].append(l)
    return secs
TER_INTRO=LT[0]; TER=parse(LT[1:])
PRI_INTRO=LP[0]; PRI_SHORT=LP[1]; PRI=parse(LP[2:])
assert TER[3]['title'].startswith('4.') and PRI_SHORT.startswith('En pocas palabras') and len(TER)==12 and len(PRI)==11, (len(TER),len(PRI))
LISTS={}
BOLDLEAD=set()

def fmt(x):
    x=H.escape(x,quote=False)
    x=re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', x)
    x=x.replace('[Política de privacidad]','<a href="#privacidad">Política de privacidad</a>')
    x=x.replace('[ojito@marianofedel.com.ar]','<mark style="background: {{hiTint}}; color: {{ink}}; padding: 0 2px">ojito@marianofedel.com.ar</mark>')
    # nested brackets: [Los registros técnicos, [X] días.]
    x=re.sub(r'\[((?:[^\[\]]|\[[^\[\]]*\])*)\]', lambda m:'<mark style="background: {{hiTint}}; color: {{ink}}; padding: 0 2px">['+m.group(1)+']</mark>', x)
    x=x.replace('"','“',1) if False else x
    return x

def secs_html(secs, kind, width, idp):
    out=[]; hh=0
    for i,s in enumerate(secs,1):
        items=s['items']; body=[]; bh=0
        lst=LISTS.get((kind,i))
        j=0
        while j<len(items):
            it=items[j]
            if it.startswith('- '):
                k=j
                while k<len(items) and items[k].startswith('- '): k+=1
                lis=[x[2:] for x in items[j:k]]; lst=(j,k)
                body.append('<ul style="margin: 0; padding: 0 0 0 24px; display: flex; flex-direction: column; gap: 8px">'+''.join(f'<li style="font-size: 16px; line-height: 1.5">{fmt(x)}</li>' for x in lis)+'</ul>')
                bh+=sum(M.h(x,width-24,16,1.5) for x in lis)+8*(len(lis)-1)
                j=lst[1]; continue
            txt=fmt(it)
            if (kind,i) in BOLDLEAD:
                m=re.match(r'^([^.]+\.) (.*)$',txt)
                if m and len(m.group(1))<40: txt=f'<strong>{m.group(1)}</strong> {m.group(2)}'
            body.append(f'<p style="margin: 0; font-size: 16px; line-height: 1.5">{txt}</p>')
            bh+=M.h(it,width,16,1.5); j+=1
        last = i==len(secs)
        border='' if last else ' padding-bottom: 24px; border-bottom: 1px solid {{line}};'
        out.append(f'<section id="{idp}{i}" style="display: flex; flex-direction: column; gap: 12px;{border}"><h3 style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: {{SZ3}}px; line-height: 1.25; font-weight: 800">{H.escape(s["title"])}</h3>{"".join(body)}</section>')
        hh+=M.h(s['title'],width,22,1.25,'Bitter',800)+12*len(body)+bh+(0 if last else 25)
    hh+=24*(len(secs)-1)
    return '<div style="display: flex; flex-direction: column; gap: 24px">'+''.join(out)+'</div>', hh

def part(title, pid, intro, secs, kind, width, sz2, sz3, extra=''):
    sh,shh=secs_html(secs,kind,width,pid[0])
    sh=sh.replace('{SZ3}',str(sz3))
    meta='<p style="margin: 0; font-size: 14px; line-height: 1.45; color: {{muted}}">Última actualización: <mark style="background: {{hiTint}}; color: {{ink}}; padding: 0 2px">[fecha de publicación]</mark></p>'
    hd=f'<div style="display: flex; flex-direction: column; gap: 8px"><h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: {sz2}px; line-height: 1.2; font-weight: 800">{title}</h2>{meta}</div>'
    ip=f'<p style="margin: 0; font-size: 18px; line-height: 1.5">{fmt(intro)}</p>'
    h_=M.h(title,width,sz2,1.2,'Bitter',800)+8+21+24+M.h(intro,width,18,1.5)+24+shh
    ex=''
    if extra:
        ex=('<div style="background: {{surface}}; border: 1px solid {{line}}; border-radius: 16px; padding: 20px 24px; display: flex; gap: 12px; align-items: flex-start">'
            '<span class="ms" aria-hidden="true" style="font-size: 24px; color: {{ink}}">lock</span>'
            f'<p style="margin: 0; font-size: 16px; line-height: 1.5"><strong>En pocas palabras:</strong> {fmt(extra[len("En pocas palabras: "):])}</p></div>')
        h_+=24+40+M.h(extra,width-48-36,16,1.5)
    return (f'<section id="{pid}" aria-labelledby="{pid}-t" style="display: flex; flex-direction: column; gap: 24px">'.replace(f'aria-labelledby="{pid}-t" ','')
            +hd+ip+ex+sh+'</section>'), h_

AVISO=('<div role="note" style="background: {{ochreTint}}; border-radius: 16px; padding: 16px 20px; display: flex; gap: 12px; align-items: flex-start">'
       '<span class="ms f" aria-hidden="true" style="font-size: 24px; color: {{ochre}}">edit_note</span>'
       '<p style="margin: 0; font-size: 16px; line-height: 1.5; color: {{ink}}"><strong style="color: {{ochreInk}}">Borrador.</strong> Falta que lo revise un abogado antes de publicarlo. Lo marcado en amarillo falta completar.</p></div>')
def aviso_h(w): return 32+M.h('Borrador. Falta que lo revise un abogado antes de publicarlo. Lo marcado en amarillo falta completar.',w-40-36,16,1.5)

DUDAS=('<section style="background: {{surface}}; border: 1px solid {{line}}; border-radius: 16px; padding: 20px 24px; display: flex; gap: 12px; align-items: flex-start">'
       '<span class="ms" aria-hidden="true" style="font-size: 24px; color: {{ink}}">mail</span><div style="flex: 1; display: flex; flex-direction: column; gap: 4px">'
       '<h2 style="margin: 0; font-family: {{fDisplay}}; font-size: {SZ}px; line-height: 1.25; font-weight: 800">¿Dudas?</h2>'
       '<p style="margin: 0; font-size: 16px; line-height: 1.5">Escribinos a <mark style="background: {{hiTint}}; color: {{ink}}; padding: 0 2px">ojito@marianofedel.com.ar</mark>.</p></div></section>')

def index_links(secs,p):
    return ''.join(f'<li><a href="#{p}{i}" style="display: flex; align-items: center; min-height: 40px; font-size: 16px; line-height: 1.3; color: {{{{ink}}}}">{H.escape(s["title"])}</a></li>' for i,s in enumerate(secs,1))
def index_block(sz):
    g=lambda t,href,secs,p: (f'<div style="display: flex; flex-direction: column; gap: 4px"><a href="#{href}" style="font-size: 14px; font-weight: 700; letter-spacing: .4px; text-transform: uppercase; color: {{{{muted}}}}; text-decoration: none; min-height: 32px; display: flex; align-items: center">{t}</a>'
                             f'<ul style="margin: 0; padding: 0; list-style: none">{index_links(secs,p)}</ul></div>')
    return g('Términos de uso','terminos',TER,'t')+g('Política de privacidad','privacidad',PRI,'p')

TITLE='Términos y privacidad'
LEAD='En pocas palabras: no te pedimos datos, el resultado es una ayuda y la decisión es tuya.'

def build(f, desk):
    s=open(P+f).read()
    i=s.find('<main'); j=s.find('</main>')+len('</main>')
    if desk:
        W=680
        p1,h1=part('Términos de uso','terminos',TER_INTRO,TER,'T',W,28,22)
        p2,h2=part('Política de privacidad','privacidad',PRI_INTRO,PRI,'P',W,28,22,PRI_SHORT)
        hero=(f'<section aria-labelledby="titulo" style="display: flex; flex-direction: column; gap: 12px; max-width: 680px"><h1 id="titulo" style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 56px; line-height: 1.05; font-weight: 800; letter-spacing: -0.5px">{TITLE}</h1>'
              f'<p style="margin: 0; font-size: 20px; line-height: 1.5; color: {{{{muted}}}}">{LEAD}</p></section>')
        aside=('<aside style="width: 357px; flex: none; display: flex; flex-direction: column; gap: 24px">'
               '<nav aria-label="En esta página" style="background: {{surface}}; border: 1px solid {{line}}; border-radius: 24px; padding: 24px; display: flex; flex-direction: column; gap: 16px">'
               '<h2 style="margin: 0; font-family: {{fDisplay}}; font-size: 22px; line-height: 1.25; font-weight: 800">En esta página</h2>'+index_block(22)+'</nav>'
               +DUDAS.replace('{SZ}','22')+'</aside>')
        col=(f'<div style="flex: 1; min-width: 0; max-width: 680px; display: flex; flex-direction: column; gap: 64px">{p1}{p2}</div>')
        main=(f'<main id="contenido" style="flex: 1; padding: 40px 72px 64px; display: flex; flex-direction: column; gap: 40px">'
              f'{hero}{AVISO}<div style="display: flex; gap: 32px; align-items: flex-start; justify-content: space-between">{col}{aside}</div></main>')
        content=M.h(TITLE,680,56,1.05,'Bitter',800)+12+M.h(LEAD,680,20,1.5)+40+aviso_h(1136)+40+max(h1+64+h2, 0)
        aside_h=48+28+16+2*(32+4)+(len(TER)+len(PRI))*40+16+24+100
        H_=73+40+content+64+66
        H_=max(H_, 73+40+300+aside_h)
    else:
        W=358
        p1,h1=part('Términos de uso','terminos',TER_INTRO,TER,'T',W,24,20)
        p2,h2=part('Política de privacidad','privacidad',PRI_INTRO,PRI,'P',W,24,20,PRI_SHORT)
        hero=(f'<section aria-labelledby="titulo" style="display: flex; flex-direction: column; gap: 12px"><h1 id="titulo" style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 36px; line-height: 1.05; font-weight: 800; letter-spacing: -0.5px">{TITLE}</h1>'
              f'<p style="margin: 0; font-size: 18px; line-height: 1.5; color: {{{{muted}}}}">{LEAD}</p></section>')
        idx=('<details style="background: {{surface}}; border: 1px solid {{line}}; border-radius: 16px; padding: 0 16px">'
             '<summary style="min-height: 48px; display: flex; align-items: center; gap: 8px; font-size: 16px; font-weight: 700; cursor: pointer; list-style: none"><span class="ms" aria-hidden="true" style="font-size: 20px">list</span>En esta página<span class="ms" aria-hidden="true" style="font-size: 20px; margin-left: auto">expand_more</span></summary>'
             '<div style="padding: 4px 0 16px; display: flex; flex-direction: column; gap: 12px">'+index_block(20)+'</div></details>')
        main=(f'<main id="contenido" style="flex: 1; padding: 24px 16px 40px; display: flex; flex-direction: column; gap: 32px">'
              f'{hero}{AVISO}{idx}{p1}{p2}{DUDAS.replace("{SZ}","20")}</main>')
        content=M.h(TITLE,358,36,1.05,'Bitter',800)+12+M.h(LEAD,358,18,1.5)+32+aviso_h(358)+32+50+32+h1+32+h2+32+(40+30+M.h('Escribinos a ojito@marianofedel.com.ar.',358-48-36,16,1.5))
        H_=65+24+content+40+88
    H_=int(H_*1.03)+40
    H_=(H_+19)//20*20
    s=s[:i]+main+s[j:]
    s=re.sub(r'(<div style="position: relative; width: \d+px; height: )\d+(px)', lambda m:m.group(1)+str(H_)+m.group(2), s, count=1)
    s=re.sub(r'("\$preview": \{"width": \d+, "height": )\d+', lambda m:m.group(1)+str(H_), s, count=1)
    # contact line also in footer? no
    open(P+f,'w').write(s)
    return H_
if __name__=='__main__':
    print('esc',build('Terminos-escritorio.dc.html',True))
    print('cel',build('Terminos-celular.dc.html',False))
