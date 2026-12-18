def L(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    c=[x/12.92 if x<=0.03928 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
def cr(a,b):
    a,b=L(a),L(b); return (max(a,b)+0.05)/(min(a,b)+0.05)
P=dict(bg='#F5F3EE',surface='#FFFFFF',ink='#1C2150',muted='#5F5E5A',line='#DAD6CC',red='#C2362B',redTint='#FCEBE8',hi='#E9C21C',hiTint='#FBEFB8',hiInk='#6A4E00',ochre='#A06F00',ochreTint='#FBF1D6',inkHover='#2E3674',inkPress='#11153A',redHover='#A92E24',fieldBorder='#8C8A84',disBg='#E8E5DD',disInk='#7A7873')
pairs=[('ink','bg'),('ink','surface'),('muted','bg'),('muted','surface'),('red','bg'),('red','surface'),('red','redTint'),('hiInk','hiTint'),('ochre','bg'),('ochre','ochreTint'),('ochre','surface'),('bg','ink'),('surface','red'),('line','bg'),('fieldBorder','surface'),('fieldBorder','bg'),('hi','bg'),('bg','inkHover'),('surface','redHover'),('disInk','disBg'),('ink','hiTint'),('ink','redTint'),('ink','ochreTint')]
for a,b in pairs: print(f'{a} on {b}: {cr(P[a],P[b]):.2f}')
