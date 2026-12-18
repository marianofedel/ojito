import re, math
from PIL import ImageFont
_fc={}
FILES={('Chivo',400):'/tmp/fontdl/Chivo.ttf',('Chivo',700):'/tmp/fontdl/Chivo700.ttf',('Bitter',800):'/tmp/fontdl/Bitter.ttf'}
def font(fam,w,size):
    k=(fam,w,size)
    if k not in _fc: _fc[k]=ImageFont.truetype(FILES[(fam,w)],size)
    return _fc[k]
def nlines(text,width,size,fam='Chivo',w=400,slack=1.05):
    f=font(fam,w,size)
    text=re.sub(r'<[^>]+>','',text).replace('\xa0',' ').replace('&amp;','&')
    words=text.split(' '); n=1; cur=''
    for wd in words:
        t=(cur+' '+wd).strip()
        if f.getlength(t)*slack>width and cur:
            n+=1; cur=wd
        else: cur=t
    return n
def h(text,width,size,lh,fam='Chivo',w=400):
    return math.ceil(nlines(text,width,size,fam,w)*size*lh)
