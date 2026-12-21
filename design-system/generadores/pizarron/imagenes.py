# Íconos del sitio e imágenes para compartir de Ojito, en pizarrón.
import re, io, json, os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import cairosvg
sys.path.insert(0, os.path.dirname(__file__))
import pizarron as P

OUT = '/home/user/sup/iconos/'
os.makedirs(OUT + 'compartir', exist_ok=True)
SRC_ICONS = '/mnt/project-files/proyectos/ojito/design-system/iconos/'
TIZA = (243, 241, 231); GRIS = (204, 216, 207); BG = '#1F4A3B'
FB = '/home/user/fonts/Bitter.ttf'; FC = '/home/user/fonts/Chivo.ttf'
def font(path, size, w):
    f = ImageFont.truetype(path, size); f.set_variation_by_axes([w]); return f
def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def strip_meta(s): return re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S).replace(' xmlns:c2pa="http://c2pa.org/manifest"', '')
APP = strip_meta(open(SRC_ICONS + 'icono-app.svg').read())
FAV = strip_meta(open(SRC_ICONS + 'favicon.svg').read())
EYE_FULL = re.search(r'</rect>|<rect[^>]*/>', APP); EYE_FULL = APP[EYE_FULL.end():APP.rfind('</svg>')]   # trazos del ojo completo
EYE_SMALL = re.sub(r'<style>.*?</style>', '', FAV[FAV.find('>') + 1:FAV.rfind('</svg>')], flags=re.S)

def rast(svg, w, h):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=w, output_height=h))).convert('RGBA')

rng = np.random.default_rng(7)
def noise(w, h, scale, seed):
    r = np.random.default_rng(seed)
    small = Image.fromarray((r.random((max(2, h // scale), max(2, w // scale))) * 255).astype('uint8'))
    return np.asarray(small.resize((w, h), Image.BICUBIC), dtype=np.float32) / 255

def chalk(im, seed=3, amount=1.0, k=1):
    """Grano de tiza: agujeros en el trazo y borde que tiembla apenas."""
    a = np.asarray(im, dtype=np.float32).copy()
    w, h = im.size
    g = 0.55 * noise(w, h, k, seed) + 0.30 * noise(w, h, 3 * k, seed + 1) + 0.15 * noise(w, h, 9 * k, seed + 2)
    m = np.clip((g - 0.22) * 2.6, 0, 1) ** 0.8
    m = 1 - amount * (1 - m)
    a[..., 3] *= m
    out = Image.fromarray(a.astype('uint8'), 'RGBA')
    halo = im.filter(ImageFilter.GaussianBlur(1.6)); ha = np.asarray(halo, dtype=np.float32).copy(); ha[..., 3] *= 0.22
    base = Image.fromarray(ha.astype('uint8'), 'RGBA'); base.alpha_composite(out)
    return base

def board(w, h, v, dust=True, smudge=True, seed=1):
    """El degradé de la variante v, con polvo y manchas de borrador."""
    css = P.VAR[v][2]
    rad = re.findall(r'radial-gradient\(([^ ]+) ([^ ]+) at ([^ ,]+) ([^ ,]+), (#\w{6}) 0%, rgba\([^)]*\) (\d+)%\)', css)
    lin = re.search(r'linear-gradient\((\d+)deg, (#\w{6}) 0%, (#\w{6}) 52%, (#\w{6}) 100%\)', css)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ang = math.radians(int(lin.group(1))); L = abs(w * math.sin(ang)) + abs(h * math.cos(ang))
    t = np.clip(((xx - w / 2) * math.sin(ang) - (yy - h / 2) * math.cos(ang)) / L + 0.5, 0, 1)
    c1, c2, c3 = [np.array(hexrgb(lin.group(i)), np.float32) for i in (2, 3, 4)]
    img = np.where(t[..., None] < .52, c1 + (c2 - c1) * (t[..., None] / .52), c2 + (c3 - c2) * ((t[..., None] - .52) / .48))
    def dim(s, full, ref):
        return float(s[:-1]) / 100 * full if s.endswith('%') else float(s[:-2]) * ref / 1000
    for sx, sy, px, py, col, stop in reversed(rad):
        rx = dim(sx, w, w) * .6 if not sx.endswith('px') else dim(sx, w, w)
        ry = dim(sy, h, h) if sy.endswith('%') else float(sy[:-2]) / 1000 * h * 1.1
        rx = max(rx, w * .55)
        cx = (float(px[:-1]) / 100 * w) if px.endswith('%') else float(px)
        cy = (float(py[:-1]) / 100 * h) if py.endswith('%') else float(py)
        d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        al = np.clip(1 - d / (int(stop) / 100), 0, 1)[..., None]
        img = img * (1 - al) + np.array(hexrgb(col), np.float32) * al
    if smudge:
        cl = noise(w, h, 90, seed + 9) * 0.6 + noise(w, h, 40, seed + 10) * 0.4
        al = np.clip((cl - .5) * 1.6, 0, 1)[..., None] * 0.06
        img = img * (1 - al) + np.array(TIZA, np.float32) * al
    if dust:
        r = np.random.default_rng(seed)
        sp = (r.random((h, w)) > 0.9965).astype(np.float32) * r.random((h, w)) * 0.35
        sp = np.asarray(Image.fromarray((sp * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.5)), np.float32)[..., None] / 255 * 2
        img = img * (1 - sp) + np.array(TIZA, np.float32) * sp
    return Image.fromarray(np.clip(img, 0, 255).astype('uint8'), 'RGB').convert('RGBA')

def colorize(inner, ink, hl):
    s = re.sub(r'stroke="#[0-9A-Fa-f]{6}"', f'stroke="{ink}"', inner)
    s = s.replace('stroke="currentColor"', f'stroke="{ink}"').replace('fill="currentColor"', f'fill="{ink}"')
    s = re.sub(r'(<circle cx="6[34]\.\d" cy="3\d\.\d" r="[34]\.\d") (?:fill="[^"]*"|style="fill:var\(--h\)")', rf'\1 fill="{hl}"', s)
    s = re.sub(r'(<circle cx="60\.2" cy="42\.6" r="13\.5") fill="[^"]*"', rf'\1 fill="{ink}"', s)
    return s

def eye_png(w, inner, vb, ink='#F3F1E7', hl=BG, grain=True, seed=4, k=1):
    x, y, ww, hh = vb
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {ww} {hh}">{colorize(inner, ink, hl)}</svg>'
    im = rast(svg, w, round(w * hh / ww))
    return chalk(im, seed, k=k) if grain else im

# ---------- íconos ----------
def iconos():
    fav = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="1 -16 112 112"><style>svg{{color:#1F4A3B;--h:#FFFFFF}}@media (prefers-color-scheme:dark){{svg{{color:#F3F1E7;--h:#1F4A3B}}}}</style>'
           + EYE_SMALL + '</svg>')
    open(OUT + 'favicon.svg', 'w').write(fav)
    def favpng(n):
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="1 -16 112 112">{colorize(EYE_SMALL, "#1F4A3B", "#FFFFFF")}</svg>'
        return rast(svg, n, n)
    f16, f32, f48 = favpng(16), favpng(32), favpng(48)
    f16.save(OUT + 'favicon-16.png'); f32.save(OUT + 'favicon-32.png')
    f48.save(OUT + 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)], append_images=[f16, f32])
    vbA = (-18, -39.5, 150, 150); vbM = (-35, -56.5, 184, 184)
    def app(n, vb, name, rounded=False):
        b = board(n, n, 1, dust=n >= 180, smudge=True, seed=n)
        e = eye_png(n, EYE_FULL, vb, seed=n + 1, k=max(1, round(n / 200)))
        b.alpha_composite(e)
        b.convert('RGB').save(OUT + name, optimize=True)
    app(180, vbA, 'apple-touch-icon.png'); app(192, vbA, 'icon-192.png'); app(512, vbA, 'icon-512.png'); app(512, vbM, 'icon-maskable-512.png')
    grad = ('<defs><radialGradient id="l" cx="16%" cy="0%" r="95%"><stop offset="0" stop-color="#275641"/><stop offset=".6" stop-color="#275641" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="b" x1="0" y1="0" x2=".2" y2="1"><stop offset="0" stop-color="#21503E"/><stop offset=".52" stop-color="#1D4636"/><stop offset="1" stop-color="#183C2F"/></linearGradient></defs>')
    x, y, w, h = vbA
    open(OUT + 'icono-app.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}">{grad}<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#b)"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#l)"/>{colorize(EYE_FULL, "#F3F1E7", "#1F4A3B")}</svg>')
    man = json.load(open(SRC_ICONS + 'site.webmanifest')); man['background_color'] = BG; man['theme_color'] = BG
    json.dump(man, open(OUT + 'site.webmanifest', 'w'), ensure_ascii=False, indent=2)

# ---------- imágenes para compartir ----------
MARCAS = json.load(open('/home/user/sup/meta/marcas.json'))
MK = {'no-conviene': 0, 'hay-dudas': 1, 'sin-senales': 2, 'oficial': 3, 'oficial-alerta': 4, 'parece-copia': 5, 'incompleta': 6}
VARIANTE = {'general': 1, 'no-conviene': 2, 'hay-dudas': 4, 'sin-senales': 5, 'oficial': 3, 'oficial-alerta': 6, 'parece-copia': 2, 'incompleta': 4}
COL = {'{{red}}': P.PAL['red'], '#A06F00': P.PAL['ochre'], '{{ink}}': P.PAL['ink'], '{{muted}}': P.PAL['muted'], '{{surface}}': '#1A4234', '{{bg}}': BG, '{{hi}}': P.PAL['hi']}
TINTA = {'sin-senales': P.PAL['leaf'], 'oficial': P.PAL['sky']}
def mark_png(key, size):
    s = MARCAS[MK[key]][1]
    col = dict(COL)
    if key in TINTA: col['{{ink}}'] = TINTA[key]
    s = re.sub(r'\{\{\w+\}\}|#A06F00', lambda m: col.get(m.group(0), '#F3F1E7'), s)
    s = re.sub(r'<svg[^>]*viewBox="0 0 80 80"[^>]*>', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80">', s, count=1)
    s = re.sub(r' (class|style|role|aria-[a-z]+)="[^"]*"', '', s)
    return chalk(rast(s, size, size), seed=size + MK[key])

def wrap(d, text, f, maxw):
    out, cur = [], ''
    for wd in text.split(' '):
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f) > maxw and cur: out.append(cur); cur = wd
        else: cur = t
    out.append(cur); return out

def chalk_text(im, xy, text, f, fill, seed, anchor='la'):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text(xy, text, font=f, fill=fill, anchor=anchor)
    im.alpha_composite(chalk(lay, seed, amount=.75))

DOM = 'ojito.marianofedel.com.ar'
def lockup(im, x, y, ew, fs, seed):
    e = eye_png(ew, EYE_FULL, (2, 4 - 39.5 + 39.5, 110, 64), seed=seed) if False else eye_png(ew, EYE_FULL, (2, 4, 110, 64), seed=seed)
    im.alpha_composite(e, (x, y))
    chalk_text(im, (x + ew + 14, y + e.height / 2), 'Ojito', font(FB, fs, 800), TIZA, seed + 1, anchor='lm')

def general(path):
    im = board(1200, 630, VARIANTE['general'], seed=11); d = ImageDraw.Draw(im)
    lockup(im, 80, 64, 84, 40, 21)
    f = font(FB, 86, 800)
    chalk_text(im, (76, 196), 'Antes de bajar un repo,', f, TIZA, 31)
    chalk_text(im, (76, 292), 'echale un ojito.', f, hexrgb(P.PAL['red']), 32)
    y = 430
    for l in wrap(d, 'Pegá el enlace de GitHub y te decimos, en palabras simples, si tiene señales de esconder algo dañino.', font(FC, 30, 400), 980):
        d.text((80, y), l, font=font(FC, 30, 400), fill=GRIS); y += 44
    d.text((80, 560), DOM, font=font(FC, 24, 700), fill=TIZA)
    im.convert('RGB').save(path, optimize=True)

VERD = [('no-conviene', 'No conviene bajarlo', 'Encontramos señales graves en este repo. Mirá cuáles antes de bajarlo.'),
        ('hay-dudas', 'Hay dudas, revisalo antes', 'Encontramos señales leves. Conviene mirarlas antes de bajarlo.'),
        ('sin-senales', 'Sin señales de riesgo', 'Ojito es una ayuda para decidir, no una garantía.'),
        ('oficial', 'Es el repo oficial', 'Es de la cuenta verificada de la organización que lo publica, y no encontramos señales graves.'),
        ('oficial-alerta', 'Oficial, pero con algo raro', 'Los repos oficiales también pueden ser atacados. Mirá la señal antes de bajarlo.'),
        ('parece-copia', 'No conviene bajarlo: parece una copia', 'El nombre imita a un repo muy conocido y la cuenta es otra.'),
        ('incompleta', 'No pudimos revisar todo', 'Mirá qué parte falta antes de decidir.')]
def verdict(key, title, sub, path):
    im = board(1200, 630, VARIANTE[key], seed=40 + MK[key]); d = ImageDraw.Draw(im, 'RGBA')
    tx = 388; maxw = 1200 - tx - 80; fs = 72
    while True:
        lines = wrap(d, title, font(FB, fs, 800), maxw)
        if len(lines) <= 2 or fs <= 54: break
        fs -= 4
    sl = wrap(d, sub, font(FC, 28, 400), maxw)
    th = len(lines) * fs * 1.08 + 24 + len(sl) * 40
    top = round((520 - th) / 2) + 20
    im.alpha_composite(mark_png(key, 236), (96, round(top + th / 2 - 118)))
    y = top
    for i, l in enumerate(lines):
        chalk_text(im, (tx, y), l, font(FB, fs, 800), hexrgb(TINTA[key]) if key in TINTA else TIZA, 50 + i); y += round(fs * 1.08)
    y += 24
    for l in sl: d.text((tx, y), l, font=font(FC, 28, 400), fill=GRIS); y += 40
    d.line((80, 532, 1120, 532), fill=(243, 241, 231, 55), width=2)
    lockup(im, 80, 556, 56, 28, 60)
    d.text((1120, 556 + 16), DOM, font=font(FC, 22, 700), fill=GRIS, anchor='rm')
    im.convert('RGB').save(path, optimize=True)

if __name__ == '__main__':
    iconos()
    general(OUT + 'compartir/compartir-general.png')
    for k, t, s in VERD: verdict(k, t, s, OUT + f'compartir/compartir-{k}.png')
    print(sorted(os.listdir(OUT)), sorted(os.listdir(OUT + 'compartir')))
