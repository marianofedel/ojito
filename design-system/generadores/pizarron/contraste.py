def L(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    c=[x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
def cr(a,b):
    a,b=L(a),L(b); return (max(a,b)+0.05)/(min(a,b)+0.05)
def mix(fg,a,bg):
    f=[int(fg[i:i+2],16) for i in (1,3,5)]; b=[int(bg[i:i+2],16) for i in (1,3,5)]
    return '#'+''.join('%02X'%round(f[i]*a+b[i]*(1-a)) for i in range(3))
if __name__=='__main__':
    import sys
    fgs={'tiza':'#F3F1E7','gris':'#C8D5CB','coral':'#FF9C8C','naranja':'#F4B860','amarilla':'#F5D96B','disabled':'#93A89B','placeholder':'#A9BCB0','fieldLine':'#9DB8A8'}
    bgs={'luz':'#2A5C48','luz2':'#2F6450','pizarron':'#22513F','bg':'#1F4A3B','panel':'#1A4234','borde':'#183C2F','teal':'#245A52','oliva':'#34573A'}
    for fn,f in fgs.items():
        print(fn.ljust(12),'  '.join(f'{bn}:{cr(f,b):.2f}' for bn,b in bgs.items()))
    print('bg on coral',cr('#1F4A3B','#FF9C8C'),'bg on tiza',cr('#1F4A3B','#F3F1E7'),'bg on naranja',cr('#1F4A3B','#F4B860'))
    print('coral tint on panel', mix('#FF9C8C',.16,'#1A4234'), cr('#FF9C8C',mix('#FF9C8C',.16,'#1A4234')))
    print('amarilla tint', cr('#F5D96B',mix('#F5D96B',.16,'#1A4234')), 'naranja tint',cr('#F4B860',mix('#F4B860',.15,'#1A4234')))
