import re,glob,sys,json
sys.path.insert(0,'/home/user/ds')
from tokens import COLOR
P='/home/user/canvas/project/'
TAG=re.compile(r'<(/?)([a-zA-Z][a-zA-Z0-9-]*)((?:[^>"\']|"[^"]*"|\'[^\']*\')*)>')
VOID={'meta','link','input','br','img','hr','source','col','area','wbr','base'}
SVGT={'svg','path','circle','g','rect','line','polyline','ellipse','polygon','defs','clippath','mask','use','text','tspan','lineargradient','stop','animate'}
RAD={'6px':'8px','14px':'12px','18px':'16px','22px':'24px'}
ICON={'18px':'20px','22px':'24px','26px':'24px','28px':'32px','34px':'32px'}
def parse(st):
    out=[]
    for kv in st.split(';'):
        if ':' in kv:
            k,v=kv.split(':',1); out.append([k.strip(),v.strip()])
    return out
def ser(d): return '; '.join(f'{k}: {v}' for k,v in d)
def get(d,k):
    for kk,v in d:
        if kk==k: return v
def setv(d,k,v):
    for p in d:
        if p[0]==k: p[1]=v; return
    d.append([k,v])
def norm_style(tag,cls,attrs,st,desk,ctx,fname):
    d=parse(st); ch=[]
    def S(k,v):
        old=get(d,k)
        if old!=v: setv(d,k,v); ch.append(k)
    br=get(d,'border-radius')
    if br and '%' not in br: S('border-radius',' '.join(RAD.get(t,t) for t in br.split()))
    fs=get(d,'font-size'); ff=get(d,'font-family') or ''
    if fs:
        if 'ms' in cls:
            S('font-size',ICON.get(fs,fs))
        elif 'fDisplay' in ff:
            if tag=='h1':
                big = fname.startswith('Inicio')
                S('font-size', ('72px' if big else '56px') if desk else ('40px' if big else '36px'))
            elif 'num' in cls:
                S('font-size','32px' if desk else '28px')
            elif tag in ('h2','h3') and not ctx['header']:
                m={'20px':'22px','21px':'22px','24px':'28px','26px':'28px'} if desk else {'22px':'20px','21px':'20px','26px':'24px','28px':'24px'}
                S('font-size',m.get(fs,fs))
            if tag in ('h2','h3') and get(d,'font-weight')=='700': S('font-weight','800')
        else:
            if tag=='footer' or ctx['footer']:
                if fs=='15px': S('font-size','14px')
            else:
                m={'15px':'16px','17px':'18px','21px':'20px'}
                S('font-size',m.get(fs,fs))
            if get(d,'font-weight')=='500' and tag in ('button','a'): S('font-weight','400' if 'aria-selected="false"' in attrs else '700') if 'role="tab"' in attrs else None
    lh=get(d,'line-height')
    if lh in ('1.04','1.6','1.55'): S('line-height','1.05' if lh=='1.04' else '1.5')
    # ochre small text
    col=get(d,'color')
    if col=='{{ochre}}' and 'ms' not in cls:
        f=get(d,'font-size'); n=int(f[:-2]) if f and f.endswith('px') else ctx['fs']
        if n<24 and 'fDisplay' not in ff: S('color','{{ochreInk}}')
    # fields
    if tag in ('input','textarea') or (tag=='label' and ctx.get('radio_label')):
        b=get(d,'border')
        if b and '{{line}}' in b: S('border',b.replace('{{line}}','{{fieldLine}}'))
    if tag=='input' and get(d,'height')=='52px' and get(d,'border-radius') in ('12px',):
        S('height','48px')
    # buttons
    if tag=='button' or (tag=='a' and get(d,'border-radius')=='999px' and get(d,'height')):
        h=get(d,'height') or get(d,'min-height')
        if h in ('48px','54px'):
            S('height' if get(d,'height') else 'min-height','52px'); h='52px'
        pad=get(d,'padding')
        if pad and pad.startswith('0 ') and len(pad.split())==2 and get(d,'border-radius')=='999px':
            want={'40px':'0 16px','44px':'0 20px','52px':'0 24px'}.get(h)
            if want: S('padding',want)
        if get(d,'border-radius')=='999px' and fs:
            want={'40px':'14px','44px':'16px','52px':'18px'}.get(h)
            if want: S('font-size',want)
    # header / footer / main
    if tag=='header' and ctx['depth_root']:
        if desk: S('margin','0 48px'); S('padding','12px 24px')
        else: S('margin','0 8px'); S('padding','8px')
    if tag=='footer' and ctx['depth_root']:
        S('margin','0 48px' if desk else '0 8px')
    if tag=='main':
        if desk: S('padding','40px 72px 64px'); S('gap','40px')
        else: S('padding','24px 16px 40px'); S('gap','32px')
    return ser(d), ch

def run(f):
    fname=f.split('/')[-1]; desk='escritorio' in fname
    s=open(f).read()
    a=s.find('<x-dc>'); b=s.find('</x-dc>')
    body=s[a:b]
    out=[]; last=0; stack=[]; changes=0
    for m in TAG.finditer(body):
        close,tag,attrs=m.groups(); tag=tag.lower()
        if close:
            while stack and stack[-1]['tag']!=tag: stack.pop()
            if stack: stack.pop()
            continue
        cls=re.search(r'class="([^"]*)"',attrs); cls=cls.group(1).split() if cls else []
        ingh=any(any('gh' in c for c in e['cls']) for e in stack) or any('gh' in c for c in cls)
        insvg=any(e['tag']=='svg' for e in stack) or tag in SVGT
        intab=any(e.get('tab') for e in stack)
        ctx={'header':any(e['tag']=='header' for e in stack),'footer':any(e['tag']=='footer' for e in stack),
             'depth_root': len([e for e in stack if e['tag'] not in ('x-dc',)])<=1, 'fs':16,
             'radio_label': tag=='label' and 'min-height: 48px' in attrs}
        newattrs=attrs
        if intab and tag=='path' and 'stroke="{{red}}"' in attrs:
            newattrs=attrs.replace('stroke="{{red}}"','stroke="{{ink}}"'); changes+=1
        elif not ingh and not insvg:
            sm=re.search(r'style="([^"]*)"',attrs)
            if sm:
                ns,ch=norm_style(tag,cls,attrs,sm.group(1),desk,ctx,fname)
                if ch:
                    newattrs=attrs[:sm.start(1)]+ns+attrs[sm.end(1):]; changes+=len(ch)
        if newattrs!=attrs:
            out.append(body[last:m.start(3)]); out.append(newattrs); last=m.end(3)
        selfc=attrs.rstrip().endswith('/')
        if tag not in VOID and not selfc and tag not in ('helmet','style','script'):
            stack.append({'tag':tag,'cls':cls,'tab':'role="tab"' in attrs})
    out.append(body[last:])
    body2=''.join(out)
    s=s[:a]+body2+s[b:]
    # palette
    pm=re.search(r'const pal = \{([^}]*)\};',s)
    have=dict(re.findall(r"(\w+): '([^']*)'",pm.group(1)))
    for k,(v,_) in COLOR.items(): have[k]=v
    s=s[:pm.start()]+'const pal = { '+', '.join(f"{k}: '{v}'" for k,v in have.items())+' };'+s[pm.end():]
    # bump height
    hm=re.search(r'(<div style="position: relative; width: (\d+)px; height: )(\d+)(px)',s)
    if not hm:
        open(f,'w').write(s); return fname,changes,0,0
    H=int(hm.group(3))
    newH=H if fname.startswith(('Terminos','Inicio')) and False else (int(H*(1.04 if desk else 1.06))+19)//20*20
    if fname.startswith('Terminos'): newH=H
    if fname.startswith(('Inicio-','Detalle-senal-celular')) : newH=H  # viewport-sized screens
    s=s[:hm.start(3)]+str(newH)+s[hm.end(3):]
    s=re.sub(r'("\$preview": \{"width": \d+, "height": )\d+', lambda m:m.group(1)+str(newH), s, count=1)
    open(f,'w').write(s)
    return fname,changes,H,newH
if __name__=='__main__':
    res={}
    for f in sorted(glob.glob(P+'*.dc.html')):
        n=f.split('/')[-1]
        if n.startswith(('Marca','Sistema')): continue
        fn,c,H,nH=run(f); res[fn]=nH; print(fn,c,H,'->',nH)
    json.dump(res,open('/home/user/ds/heights.json','w'),indent=1)
