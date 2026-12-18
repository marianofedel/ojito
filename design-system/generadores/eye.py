import re
v=open('/home/user/ds/eye_raw.svg').read()
P=re.findall(r'<path d="([^"]+)"[^>]*stroke-width="([\d.]+)"',v)
OUT,IRIS,ZZ=P[0],P[1],P[2]
LASH=P[3:8]
INK='#1C2150'; PAPER='#F5F3EE'; WHITE='#FFFFFF'
def full(ink=INK, hl=WHITE, k=1.0):
    s=[f'<path d="{OUT[0]}" fill="none" stroke="{ink}" stroke-width="{float(OUT[1])*k:.2f}" stroke-linecap="round" stroke-linejoin="round"/>',
       f'<path d="{IRIS[0]}" fill="none" stroke="{ink}" stroke-width="{float(IRIS[1])*k:.2f}" stroke-linecap="round" stroke-linejoin="round"/>',
       f'<path d="{ZZ[0]}" fill="none" stroke="{ink}" stroke-width="{float(ZZ[1])*k:.2f}" stroke-linecap="round" stroke-linejoin="round"/>',
       f'<circle cx="63.8" cy="38.8" r="3.9" fill="{hl}"/>']
    s+= [f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{float(w)*k:.2f}" stroke-linecap="round" stroke-linejoin="round"/>' for d,w in LASH]
    return ''.join(s)
def small(ink=INK, hl=WHITE, lashes=(1,2,3), k=1.45, pupil_r=13.5):
    s=[f'<path d="{OUT[0]}" fill="none" stroke="{ink}" stroke-width="{float(OUT[1])*k:.2f}" stroke-linecap="round" stroke-linejoin="round"/>',
       f'<circle cx="60.2" cy="42.6" r="{pupil_r}" fill="{ink}"/>',
       f'<circle cx="64.2" cy="38.4" r="4.6" fill="{hl}"/>']
    s+= [f'<path d="{LASH[i][0]}" fill="none" stroke="{ink}" stroke-width="{float(LASH[i][1])*k:.2f}" stroke-linecap="round" stroke-linejoin="round"/>' for i in lashes]
    return ''.join(s)
def svg(inner, vb, size=None, bg=None, rx=0, extra=''):
    x,y,w,h=vb
    wh=f' width="{size}" height="{size}"' if size else ''
    b=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{bg}"/>' if bg else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}"{wh}>{extra}{b}{inner}</svg>'
