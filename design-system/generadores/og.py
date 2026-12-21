import sys,io,json,re;sys.path.insert(0,'/home/user/iconos')
from eye import full,svg
import cairosvg
from PIL import Image,ImageDraw,ImageFont
INK=(28,33,80);RED=(194,54,43);MUTED=(95,94,90);PAPER=(245,243,238);LINE=(218,214,204)
F=lambda f,s:ImageFont.truetype(f'/tmp/fontdl/{f}.ttf',s)
B7=lambda s:F('Bitter700',s); C4=lambda s:F('Chivo',s); C7=lambda s:F('Chivo700',s)
def rast(s,w,h): return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode(),output_width=w,output_height=h))).convert('RGBA')
EYE=svg(full(),(2,4,110,64))   # tight around the eye, ratio 110:64
def eye(w): return rast(EYE,w,round(w*64/110))
def wrap(d,text,font,maxw):
    out=[];cur=''
    for wd in text.split(' '):
        t=(cur+' '+wd).strip()
        if d.textlength(t,font=font)>maxw and cur: out.append(cur);cur=wd
        else: cur=t
    out.append(cur);return out
def lockup(im,x,y,ew=84,fs=40):
    e=eye(ew);im.alpha_composite(e,(x,y))
    d=ImageDraw.Draw(im);d.text((x+ew+14,y+e.height/2),'Ojito',font=B7(fs),fill=INK,anchor='lm')
DOM='ojito.marianofedel.com.ar'
def general(path):
    im=Image.new('RGBA',(1200,630),PAPER+(255,));d=ImageDraw.Draw(im)
    lockup(im,80,64)
    f=B7(86);d.text((76,196),'Antes de bajar un repo,',font=f,fill=INK)
    d.text((76,292),'echale un ojito.',font=f,fill=RED)
    y=430
    for l in wrap(d,'Pegá el enlace de GitHub y te decimos, en palabras simples, si tiene señales de esconder algo dañino.',C4(30),980):
        d.text((80,y),l,font=C4(30),fill=MUTED);y+=44
    d.text((80,560),DOM,font=C7(24),fill=INK)
    im.convert('RGB').save(path,optimize=True);return im
VERD=[('no-conviene','No conviene bajarlo','Encontramos señales graves en este repo. Mirá cuáles antes de bajarlo.'),
('hay-dudas','Hay dudas, revisalo antes','Encontramos señales leves. Conviene mirarlas antes de bajarlo.'),
('sin-senales','No encontramos señales de riesgo','Ojito es una ayuda para decidir, no una garantía.'),
('oficial','Es el repo oficial','Es de la cuenta verificada de la organización que lo publica, y no encontramos señales graves.'),
('oficial-alerta','Es la cuenta oficial, pero encontramos algo raro','Los repos oficiales también pueden ser atacados. Mirá la señal antes de bajarlo.'),
('parece-copia','No conviene bajarlo: parece una copia','El nombre imita a un repo muy conocido y la cuenta es otra.'),
('incompleta','No pudimos revisar todo','Mirá qué parte falta antes de decidir.')]
def verdict(key,title,sub,path):
    im=Image.new('RGBA',(1200,630),PAPER+(255,));d=ImageDraw.Draw(im)
    mk=open(f'/home/user/iconos/mark-{key}.svg').read()
    m=rast(mk,236,236)
    tx=388;maxw=1200-tx-80
    fs=72
    while True:
        lines=wrap(d,title,B7(fs),maxw)
        if len(lines)<=2 or fs<=54: break
        fs-=4
    sl=wrap(d,sub,C4(28),maxw)
    th=len(lines)*fs*1.08+24+len(sl)*40
    top=round((520-th)/2)+20
    im.alpha_composite(m,(96,round(top+th/2-118)))
    y=top
    for l in lines: d.text((tx,y),l,font=B7(fs),fill=INK);y+=round(fs*1.08)
    y+=24
    for l in sl: d.text((tx,y),l,font=C4(28),fill=MUTED);y+=40
    d.line((80,532,1120,532),fill=LINE,width=2)
    lockup(im,80,556,ew=56,fs=28)
    d.text((1120,556+16),DOM,font=C7(22),fill=MUTED,anchor='rm')
    im.convert('RGB').save(path,optimize=True);return im
if __name__=='__main__':
    o='/home/user/iconos/out/compartir/'
    general(o+'compartir-general.png')
    for k,t,s in VERD: verdict(k,t,s,o+f'compartir-{k}.png')
