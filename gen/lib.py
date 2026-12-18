"""Shared pieces for the missing Ojito screens.

Takes the approved Resultado boards as the source of truth for header, footer,
styles and logo, and builds new boards from the same parts.
"""
import json, re, os
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.environ.get('OJ_PROJ', '/home/user/canvas/project')
FONTS = os.environ.get('OJ_FONTS', '/tmp/fontdl')

MARKS = json.load(open(os.path.join(HERE, 'marks.json')))
RING = json.load(open(os.path.join(HERE, 'countring.json')))
EYE = json.load(open(os.path.join(HERE, 'eyeseq.json')))

PAL_JS = ("const pal = { bg: '#F5F3EE', surface: '#FFFFFF', ink: '#1C2150', muted: '#5F5E5A', "
          "red: '#C2362B', redTint: '#FCEBE8', hi: '#E9C21C', hiTint: '#FBEFB8', hiInk: '#6A4E00', "
          "ochre: '#A06F00', ochreTint: '#FBF1D6', line: '#DAD6CC' };")
TYPE_JS = ("const type = { fDisplay: \"'Bitter', Georgia, serif\", fText: \"'Chivo', system-ui, sans-serif\", "
           "dItal: 'normal', dStretch: '100%' };")

# ---------------------------------------------------------------- text sizes
_fc = {}
def _font(fam, wght, size):
    k = (fam, wght, size)
    if k not in _fc:
        f = ImageFont.truetype(os.path.join(FONTS, fam + '.ttf'), size)
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
        _fc[k] = f
    return _fc[k]

def lines(text, width, size, fam='Chivo', wght=400):
    """Greedy word wrap count, a little pessimistic (5% wider text)."""
    f = _font(fam, wght, size)
    text = re.sub(r'<[^>]+>', '', text).replace('&nbsp;', ' ').replace(' ', ' ')
    n, cur = 1, ''
    for w in text.split(' '):
        t = (cur + ' ' + w).strip()
        if f.getlength(t) * 1.05 > width and cur:
            n += 1
            cur = w
        else:
            cur = t
    return n

def th(text, width, size, lh, fam='Chivo', wght=400):
    return lines(text, width, size, fam, wght) * size * lh

def nb(text):
    """No widows: join the last two words."""
    p = text.rsplit(' ', 1)
    return p[0] + ' ' + p[1] if len(p) == 2 and len(text.split(' ')) >= 3 else text

# ---------------------------------------------------------------- template
def template(device):
    src = open(os.path.join(PROJ, f'Resultado-{device}.dc.html')).read()
    head = src[:src.find('<main id="contenido"')]
    foot = src[src.find('</main>') + len('</main>'):]
    return head, foot

EXTRA_CSS = """
.loopring{stroke-dasharray:var(--d,none);stroke-dashoffset:var(--h,0px);animation:ojLoopRing 2.4s cubic-bezier(.65,.05,.3,1) infinite}
@keyframes ojLoopRing { 0% { stroke-dashoffset: var(--h,0px) } 55%, 70% { stroke-dashoffset: 0 } 100% { stroke-dashoffset: var(--x,0px) } }
.swapA{animation:ojSwapA 1s ease 4.2s forwards}.swapB{opacity:0;visibility:hidden;animation:ojSwapB .6s ease 4.6s forwards}
@keyframes ojSwapA { to { opacity: 0; visibility: hidden } }
@keyframes ojSwapB { to { opacity: 1; visibility: visible } }
@media (prefers-reduced-motion: reduce){.loopring{animation:none;stroke-dashoffset:0}}
"""

def page(device, title, body, height, extra_css='', header_form=True):
    head, foot = template(device)
    head = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', head)
    head = head.replace('</style>\n</helmet>', EXTRA_CSS + extra_css + '</style>\n</helmet>', 1)
    w = 1280 if device == 'escritorio' else 390
    head = re.sub(r'(<div style="position: relative; width: \d+px; height: )\d+px', rf'\g<1>{height}px', head, 1)
    if not header_form:
        if device == 'escritorio':
            head = re.sub(r'<form style="flex: 1;.*?</form>', '<div style="flex: 1"></div>', head, flags=re.S)
        else:
            head = re.sub(r'<button type="button" style="flex: none; height: 44px;.*?</button>', '', head, flags=re.S)
    foot = re.sub(r'"height": \d+', f'"height": {height}', foot)
    foot = re.sub(r"const pal = \{.*?\};", PAL_JS, foot)
    foot = re.sub(r"const type = \{.*?\};", TYPE_JS, foot)
    pad = '36px 72px 48px' if device == 'escritorio' else '24px 16px 36px'
    gap = 40 if device == 'escritorio' else 28
    main = f'<main id="contenido" style="flex: 1; padding: {pad}; display: flex; flex-direction: column; gap: {gap}px">\n{body}\n'
    return head + main + '</main>' + foot

HEAD_H = {'escritorio': 73, 'celular': 65}
FOOT_H = {'escritorio': 66, 'celular': 88}
PADV = {'escritorio': 84, 'celular': 60}

def total(device, parts, gap=None):
    gap = gap if gap is not None else (40 if device == 'escritorio' else 28)
    return HEAD_H[device] + PADV[device] + FOOT_H[device] + sum(parts) + gap * (len(parts) - 1)

# ---------------------------------------------------------------- marks
def mark(kind, size, label, start=0.25, circle_dur=0.8, sign_dur=0.32, gap=0.12, cls='draw'):
    """A result mark that writes itself: the circle first, then each sign."""
    els, t = [], start
    for i, (tag, attrs) in enumerate(MARKS[kind]):
        attrs = attrs.replace('#A06F00', '{{ochre}}')
        if tag == 'path':
            dur = circle_dur if i == 0 else sign_dur
            attrs = attrs.replace('style="', f'class="{cls}" style="animation-delay: {t:.2f}s; animation-duration: {dur:.2f}s; ', 1)
            els.append(f'<path {attrs}></path>')
            t += dur + gap
        else:
            attrs = attrs + f' class="fade" style="animation-delay: {t:.2f}s; animation-duration: .3s"'
            els.append(f'<circle {attrs}></circle>')
            t += 0.18
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 80 80" role="img" aria-label="{label}" style="flex: none; overflow: visible">'
            + ''.join(els) + '</svg>'), t

TICK = 'd="M25 41L36 52L57 26" fill="none" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" style="--d: 48.98px 156.93px; --h: 52.48px; --x: -52.48px; '
DASH = 'd="M27 40h26" fill="none" stroke-width="7" stroke-linecap="round" style="--d: 26.00px 88.00px; --h: 29.50px; --x: -29.50px; '

def tick(size=26, color='{{ink}}', delay=None, label=None):
    a = f' animation-delay: {delay:.2f}s; animation-duration: .45s' if delay is not None else ''
    c = 'class="draw" ' if delay is not None else ''
    st = '' if delay is not None else ' stroke-dasharray: none'
    role = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg width="{size}" height="{size}" viewBox="14 14 52 52" {role} style="flex: none"><path {c}{TICK}{st}{a}" stroke="{color}"></path></svg>'

def dash(size=26, color='{{muted}}'):
    return f'<svg width="{size}" height="{size}" viewBox="14 14 52 52" aria-hidden="true" style="flex: none"><path {DASH} stroke-dasharray: none" stroke="{color}"></path></svg>'

def ring_num(n, color, delay, size=64, fs=32):
    st = RING['style'] + f'; animation-delay: {delay:.2f}s; animation-duration: .7s'
    return (f'<span style="position: relative; display: inline-grid; place-items: center; width: {size}px; height: {size}px; flex: none">'
            f'<svg width="{size}" height="{size}" viewBox="0 0 64 64" aria-hidden="true" style="position: absolute; inset: 0">'
            f'<path class="draw" {RING["d"]} fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round" style="{st}"></path></svg>'
            f'<span class="num" style="position: relative; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: {fs}px; font-weight: 800; color: {{{{ink}}}}">{n}</span></span>')

# ---------------------------------------------------------------- GitHub-like repo header
def gh(device, r):
    owner, name = r['owner'], r['name']
    ver = ('<span style="display: inline-flex; align-items: center; gap: 3px; border: 1px solid #1a7f37; border-radius: 999px; padding: 0 7px; font-size: 12px; font-weight: 500; line-height: 18px; color: #1a7f37">'
           '<span class="ms f" style="font-size: 14px">verified</span>Verified</span>') if r.get('verified') else ''
    av = '#1f2328' if r.get('verified') else '#8c959f'
    radius = '6px' if r.get('verified') else '50%'
    files = ''.join(
        f'<div style="display: flex; align-items: center; gap: 10px; padding: 10px 16px; {"border-bottom: 1px solid #d1d9e0; " if i < len(r["files"]) - 1 else ""}font-size: 14px">'
        f'<span class="ms" style="font-size: 18px; color: {"#54aeff" if ic == "folder" else "#59636e"}">{ic}</span><span style="flex: 1">{fn}</span><span style="color: #59636e">{when}</span></div>'
        for i, (ic, fn, when) in enumerate(r['files']))
    table = (f'<div style="border: 1px solid #d1d9e0; border-radius: 6px; overflow: hidden; background: #ffffff">'
             f'<div style="display: flex; align-items: center; gap: 8px; padding: 12px 16px; background: #f6f8fa; border-bottom: 1px solid #d1d9e0; font-size: 14px">'
             f'<span style="width: 20px; height: 20px; border-radius: {radius}; background: {av}; flex: none"></span><strong style="font-weight: 600">{r["committer"]}</strong>'
             f'<span style="color: #59636e; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{r["commit"]}</span><span style="color: #59636e; white-space: nowrap">{r["commit_when"]}</span></div>'
             f'{files}</div>')
    topics = ''.join(f'<span class="topic">{t}</span>' for t in r['topics'])
    title = (f'<span style="width: {24 if device == "escritorio" else 20}px; height: {24 if device == "escritorio" else 20}px; border-radius: {radius}; background: {av}; flex: none"></span>'
             f'<span style="font-size: {20 if device == "escritorio" else 17}px; color: #0969da">{owner}</span><span style="font-size: {20 if device == "escritorio" else 17}px; color: #59636e">/</span>'
             f'<strong style="font-size: {20 if device == "escritorio" else 17}px; font-weight: 600; color: #0969da">{name}</strong>'
             f'<span style="border: 1px solid #d1d9e0; border-radius: 999px; padding: 0 7px; font-size: 12px; font-weight: 500; line-height: 18px; color: #59636e">Public</span>{ver}')
    label = (f'<div style="display: flex; align-items: center; justify-content: space-between; gap: 12px"><p style="margin: 0; font-size: 15px; font-weight: 700; color: {{{{muted}}}}; display: flex; align-items: center; gap: 6px">'
             f'<span class="ms" style="font-size: 20px">fact_check</span>{r.get("label", "Repo que revisamos")}</p><a href="#" style="display: inline-flex; align-items: center; gap: 4px; font-size: 15px; font-weight: 700; color: {{{{ink}}}}">Ver en GitHub<span class="ms" style="font-size: 18px">open_in_new</span></a></div>')
    nf = len(r['files'])
    if device == 'escritorio':
        stats = ''.join(f'<span style="display: flex; align-items: center; gap: 8px"><span class="ms" style="font-size: 18px">{ic}</span><strong style="color: #1f2328; font-weight: 600">{v}</strong> {t}</span>'
                        for ic, v, t in [('star', r['stars'], 'stars'), ('visibility', r['watching'], 'watching'), ('fork_right', r['forks'], 'forks')])
        html = (f'<section aria-label="Repo que revisamos" style="display: flex; flex-direction: column; gap: 12px">\n{label}\n'
                f'<div class="gh" style="background: #ffffff; border: 1px solid #d1d9e0; border-radius: 12px; padding: 20px 24px; display: flex; gap: 32px">\n'
                f'<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 16px">\n'
                f'<div style="display: flex; align-items: center; justify-content: space-between; gap: 16px; padding-bottom: 16px; border-bottom: 1px solid #d1d9e0"><div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap">{title}</div>'
                f'<div style="display: flex; gap: 8px; flex-wrap: wrap"><span class="ghbtn"><span class="ms" style="font-size: 16px">notifications</span>Notifications</span><span class="ghbtn"><span class="ms" style="font-size: 16px">fork_right</span>Fork <span class="ghcount">{r["forks"]}</span></span><span class="ghbtn"><span class="ms" style="font-size: 16px">star</span>Star <span class="ghcount">{r["stars"]}</span></span></div></div>\n'
                f'{table}\n</div>\n'
                f'<div style="width: 280px; flex: none"><div style="display: flex; flex-direction: column; gap: 12px">\n<h3 style="margin: 0; font-size: 16px; font-weight: 600">About</h3>\n'
                f'<p style="margin: 0; font-size: 16px; line-height: 1.5">{r["about"]}</p>\n<div style="display: flex; flex-wrap: wrap; gap: 6px">{topics}</div>\n'
                f'<div style="display: flex; flex-direction: column; gap: 8px; font-size: 14px; color: #59636e">{stats}</div>\n</div></div>\n</div>\n</section>')
        left = 63 + 16 + 44 + 40 * nf + 2
        right = 19 + 12 + th(r['about'], 280, 16, 1.5) + 12 + 22 * 2 + 12 + 3 * 18 + 16
        h = 20 + 12 + 40 + 2 + max(left, right)
    else:
        stats = ''.join(f'<span style="display: flex; align-items: center; gap: 4px"><span class="ms" style="font-size: 18px">{ic}</span><strong style="color: #1f2328; font-weight: 600">{v}</strong></span>'
                        for ic, v in [('star', r['stars']), ('fork_right', r['forks']), ('visibility', r['watching'])])
        html = (f'<section aria-label="Repo que revisamos" style="display: flex; flex-direction: column; gap: 10px">\n{label}\n'
                f'<div class="gh" style="background: #ffffff; border: 1px solid #d1d9e0; border-radius: 12px; padding: 16px; display: flex; flex-direction: column; gap: 14px">\n'
                f'<div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap">{title}</div>\n'
                f'<p style="margin: 0; font-size: 15px; line-height: 1.5">{r["about"]}</p>\n<div style="display: flex; flex-wrap: wrap; gap: 6px">{topics}</div>\n'
                f'<div style="display: flex; gap: 16px; font-size: 14px; color: #59636e">{stats}</div>\n{table}\n</div>\n</section>')
        tl = 2 if (len(owner) + len(name)) * 9.5 + 160 + (90 if r.get('verified') else 0) > 320 else 1
        h = 20 + 10 + 32 + 26 * tl + 14 + th(r['about'], 324, 15, 1.5) + 14 + 22 * (2 if len(r['topics']) > 3 else 1) + 14 + 20 + 14 + 44 + 40 * nf + 2
    return html, h

# ---------------------------------------------------------------- verdict
def verdict(device, kind, title, color, sub, counts, label):
    D = device == 'escritorio'
    svg, t = mark(kind, 96 if D else 72, label)
    cnt = ''
    if counts:
        items = []
        for n, word, col in counts:
            items.append(f'<div style="display: flex; align-items: center; gap: 10px">{ring_num(n, col, t, 64 if D else 54, 32 if D else 27)}'
                         f'<span style="font-size: 17px; font-weight: 700; color: {{{{ink}}}}">{word}</span></div>')
            t += 0.8
        if D:
            cnt = f'<div style="flex: none; display: flex; flex-direction: column; gap: 10px; padding-left: 28px; border-left: 1px solid {{{{line}}}}">{"".join(items)}</div>'
        else:
            cnt = f'<div style="display: flex; gap: 24px">{"".join(items)}</div>'
    h1s = 'margin: 0; font-family: {{fDisplay}}; font-stretch: {{dStretch}}; font-style: {{dItal}}; line-height: 1.04; font-weight: 800; letter-spacing: -0.5px; color: ' + color
    if D:
        tw = 1136 - 96 - 28 - (190 if counts else 0)
        html = (f'<section aria-labelledby="veredicto" style="display: flex; align-items: center; gap: 28px; padding: 8px 0">\n{svg}\n'
                f'<div style="flex: 1; display: flex; flex-direction: column; gap: 10px">\n<h1 id="veredicto" style="{h1s}; font-size: 54px">{nb(title)}</h1>\n'
                f'<p style="margin: 0; font-size: 20px; line-height: 1.5; max-width: 640px">{nb(sub)}</p>\n</div>\n{cnt}\n</section>')
        txt = th(title, tw, 54, 1.04, 'Bitter', 800) + 10 + th(sub, min(640, tw), 20, 1.5)
        h = 16 + max(96, txt, 64 * len(counts) + 10 * (len(counts) - 1) if counts else 0)
    else:
        lines_t = lines(title, 390 - 32 - 72 - 16, 36, 'Bitter', 800)
        html = (f'<section aria-labelledby="veredicto" style="display: flex; flex-direction: column; gap: 14px">\n'
                f'<div style="display: flex; align-items: center; gap: 16px">{svg}<h1 id="veredicto" style="{h1s}; font-size: 36px">{nb(title)}</h1></div>\n'
                f'<p style="margin: 0; font-size: 18px; line-height: 1.5">{nb(sub)}</p>\n{cnt}\n</section>')
        h = max(72, lines_t * 36 * 1.04) + 14 + th(sub, 358, 18, 1.5) + (14 + 54 if counts else 0)
    return html, h

def info(device, text='Esto es una ayuda para decidir, no una garantía. Revisamos lo que se puede ver desde afuera del repo.'):
    w = (736 if device == 'escritorio' else 358) - 32
    return (f'<p style="margin: 0; display: flex; gap: 10px; align-items: flex-start; font-size: 16px; line-height: 1.5; color: {{{{muted}}}}"><span class="ms" style="font-size: 22px; color: {{{{ink}}}}">info</span>{nb(text)}</p>',
            th(text, w, 16, 1.5))

def h2(text, device):
    return (f'<h2 style="margin: {"8px 0 0" if device == "escritorio" else "0"}; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: {28 if device == "escritorio" else 26}px; font-weight: 800">{text}</h2>',
            (36 if device == 'escritorio' else 31))

# ---------------------------------------------------------------- signals
SEV = {'Grave': ('{{redTint}}', '{{red}}', 'error'), 'Leve': ('{{hiTint}}', '{{hiInk}}', 'help')}

def signal(device, sev, icon, title, text, btn='Ver dónde está'):
    tint, ink, sym = SEV[sev]
    chip = (f'<span style="display: inline-flex; align-items: center; gap: 4px; padding: 3px 10px 3px 7px; border-radius: 999px; background: {tint}; color: {ink}; font-size: 13px; font-weight: 700">'
            f'<span class="ms f" style="font-size: 16px">{sym}</span>{sev}</span>')
    button = (f'<button type="button" style="{"margin-top: 6px; " if device == "escritorio" else ""}min-height: 44px; padding: 0 18px; border-radius: 999px; border: 2px solid {{{{ink}}}}; background: transparent; color: {{{{ink}}}}; font: inherit; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; gap: 8px">'
              f'{btn}<span class="ms" style="font-size: 20px">arrow_forward</span></button>')
    if device == 'escritorio':
        html = (f'<article style="background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 18px; padding: 22px 24px; display: flex; gap: 18px; align-items: flex-start">\n'
                f'<span style="flex: none; width: 44px; height: 44px; border-radius: 12px; background: {tint}; color: {ink}; display: inline-flex; align-items: center; justify-content: center"><span class="ms" style="font-size: 24px">{icon}</span></span>\n'
                f'<div style="flex: 1; display: flex; flex-direction: column; align-items: flex-start; gap: 8px">{chip}'
                f'<h3 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 22px; line-height: 1.2; font-weight: 700">{nb(title)}</h3>'
                f'<p style="margin: 0; font-size: 17px; line-height: 1.5; color: {{{{muted}}}}">{nb(text)}</p>{button}</div>\n</article>')
        h = 46 + 24 + 8 + th(title, 624, 22, 1.2, 'Bitter', 700) + 8 + th(text, 624, 17, 1.5) + 8 + 50
    else:
        html = (f'<article style="background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 16px; padding: 18px; display: flex; flex-direction: column; gap: 10px">\n'
                f'<div style="display: flex; align-items: center; gap: 12px"><span style="flex: none; width: 40px; height: 40px; border-radius: 12px; background: {tint}; color: {ink}; display: inline-flex; align-items: center; justify-content: center"><span class="ms" style="font-size: 22px">{icon}</span></span>{chip}</div>\n'
                f'<h3 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 20px; line-height: 1.2; font-weight: 700">{nb(title)}</h3><p style="margin: 0; font-size: 16px; line-height: 1.5; color: {{{{muted}}}}">{nb(text)}</p>\n'
                f'{button}\n</article>')
        h = 38 + 40 + 10 + th(title, 320, 20, 1.2, 'Bitter', 700) + 10 + th(text, 320, 16, 1.5) + 10 + 44
    return html, h

# ---------------------------------------------------------------- boxes
def box(device, icon, title, text, tone='plain', extra='', extra_h=0):
    bg, bd, ic = {'plain': ('{{surface}}', '1px solid {{line}}', '{{ink}}'),
                  'hi': ('{{hiTint}}', '1px solid {{hiTint}}', '{{hiInk}}'),
                  'ochre': ('{{ochreTint}}', '1px solid {{ochreTint}}', '{{ochre}}'),
                  'red': ('{{redTint}}', '1px solid {{redTint}}', '{{red}}')}[tone]
    D = device == 'escritorio'
    w = (736 if D else 358) - (48 if D else 36) - 2 - 36
    html = (f'<section style="background: {bg}; border: {bd}; border-radius: 18px; padding: {"22px 24px" if D else "18px"}; display: flex; gap: 14px; align-items: flex-start">'
            f'<span class="ms" style="font-size: 24px; color: {ic}">{icon}</span><div style="flex: 1; display: flex; flex-direction: column; gap: 6px">'
            f'<h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 20px; line-height: 1.25; font-weight: 800">{nb(title)}</h2>'
            f'<p style="margin: 0; font-size: 16px; line-height: 1.5">{nb(text)}</p>{extra}</div></section>')
    h = (44 if D else 36) + 2 + th(title, w, 20, 1.25, 'Bitter', 800) + 6 + th(text, w, 16, 1.5) + extra_h
    return html, h

# ---------------------------------------------------------------- checks list
CHECKS = ['README y sus enlaces', 'Archivos de Releases', 'Lista de archivos del repo', 'Archivos de configuración',
          'Historial de cambios', 'Nombres parecidos a repos conocidos', 'Ritmo de stars', 'Fecha de creación del repo',
          'Antigüedad de la cuenta del autor']

def checks(device, status=None, title='Qué revisamos', delay0=0.6, note=None):
    """status: list of ('ok'|'fail'|'wait'|'now', text)."""
    status = status or [('ok', 'Sin señales')] * len(CHECKS)
    rows = []
    t = delay0
    for i, (name, (st, txt)) in enumerate(zip(CHECKS, status)):
        if st == 'ok':
            ic = tick(26, '{{ink}}', t, None); t += 0.18
            col = '{{muted}}'
        elif st == 'fail':
            ic = dash(26, '{{ochre}}'); col = '{{ochre}}'
        elif st == 'now':
            ring_attrs = MARKS['no'][0][1].replace('stroke="{{red}}"', 'stroke="{{ink}}"').replace('stroke-width="4.5"', 'stroke-width="7"')
            ring_attrs = re.sub(r'stroke="[^"]*"', 'stroke="{{ink}}"', ring_attrs, 1)
            ic = ('<svg width="26" height="26" viewBox="0 0 80 80" aria-hidden="true" style="flex: none; overflow: visible">'
                  f'<path class="loopring" {ring_attrs}></path></svg>')
            col = '{{ink}}'
        else:
            ic = '<span aria-hidden="true" style="flex: none; width: 26px; height: 26px; display: inline-grid; place-items: center"><span style="width: 7px; height: 7px; border-radius: 50%; background: {{line}}"></span></span>'
            col = '{{muted}}'
        bt = '' if i == len(CHECKS) - 1 else 'border-bottom: 1px solid {{line}}; '
        wt = '700' if st in ('now', 'fail') else '400'
        rows.append(f'<li style="display: flex; align-items: center; gap: 14px; min-height: 52px; padding: 6px 0; {bt}">{ic}'
                    f'<span style="flex: 1; font-size: 17px; line-height: 1.35">{name}</span>'
                    f'<span style="font-size: 15px; font-weight: {wt}; color: {col}; text-align: right">{txt}</span></li>')
    D = device == 'escritorio'
    n = (f'<p style="margin: 4px 0 0; font-size: 15px; line-height: 1.5; color: {{{{muted}}}}">{nb(note)}</p>' if note else '')
    html = (f'<section style="background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 18px; padding: {"20px 24px" if D else "16px 18px"}; display: flex; flex-direction: column; gap: 6px">'
            f'<h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 22px; font-weight: 800">{title}</h2>'
            f'<ul style="margin: 0; padding: 0; list-style: none">{"".join(rows)}</ul>{n}</section>')
    rowh = 58 if D else 64 if True else 58
    h = (40 if D else 32) + 2 + 28 + 6 + len(CHECKS) * (58 if D else 62) + (6 + th(note, (690 if D else 320), 15, 1.5) if note else 0)
    return html, h

# ---------------------------------------------------------------- aside
def todo(items, title='Qué hacer ahora'):
    ps = ''.join(f'<p style="margin: 0; display: flex; gap: 12px; align-items: flex-start; font-size: 17px; line-height: 1.45"><span class="ms" style="font-size: 22px">{ic}</span>{nb(t)}</p>' for ic, t in items)
    html = (f'<section style="background: {{{{ink}}}}; color: {{{{bg}}}}; border-radius: 22px; padding: 26px; display: flex; flex-direction: column; gap: 14px">\n'
            f'<h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 24px; font-weight: 800">{title}</h2>\n{ps}\n</section>')
    h = 52 + 29 + sum(14 + th(t, 360 - 52 - 34, 17, 1.45) for _, t in items)
    return html, h

def ran(strong=True):
    bd = '2px solid {{red}}' if strong else '1px solid {{line}}'
    btn = ('background: {{red}}; color: #FFFFFF; border: 0' if strong else 'background: transparent; color: {{ink}}; border: 2px solid {{ink}}')
    html = (f'<section style="background: {{{{surface}}}}; border: {bd}; border-radius: 22px; padding: 24px; display: flex; flex-direction: column; gap: 12px">\n'
            f'<h2 style="margin: 0; display: flex; align-items: center; gap: 10px; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 22px; font-weight: 800"><span class="ms" style="font-size: 26px; color: {"{{red}}" if strong else "{{ink}}"}">healing</span>¿Ya lo ejecutaste?</h2>\n'
            f'<p style="margin: 0; font-size: 16px; line-height: 1.5; color: {{{{muted}}}}">Te decimos qué hacer paso a paso, sin vueltas.</p>\n'
            f'<button type="button" style="align-self: flex-start; min-height: 44px; padding: 0 20px; border-radius: 999px; {btn}; font: inherit; font-weight: 700">Ver qué hacer</button>\n</section>')
    return html, 48 + 30 + 12 + 48 + 12 + 44

CHART_UP = '<path d="M4 68L60 67L120 66L170 64L196 26L230 14L306 12" fill="none" stroke="{{ink}}" stroke-width="2.5" stroke-linejoin="round"></path><path class="draw" d="M214 6c-22-2-38 12-36 30 2 16 22 24 40 16 16-8 18-30 0-42" fill="none" stroke="{{red}}" stroke-width="3" stroke-linecap="round" style="--d: 155.40px 472.20px; --h: 157.90px; --x: -157.90px; animation-delay: 3.4s; animation-duration: .7s"></path>'
CHART_STEADY = '<path d="M4 66C40 62 80 56 120 48S200 34 240 26 290 16 306 12" fill="none" stroke="{{ink}}" stroke-width="2.5" stroke-linejoin="round"></path>'
CHART_SLOW = '<path d="M4 66C60 64 120 60 170 56S260 48 306 44" fill="none" stroke="{{ink}}" stroke-width="2.5" stroke-linejoin="round"></path>'

def data(rows, chart, chart_label, caption, device='escritorio'):
    ps = ''.join(f'<p style="margin: 0; display: flex; align-items: center; gap: 10px; font-size: 16px"><span class="ms" style="font-size: 20px; color: {{{{muted}}}}">{ic}</span><span style="flex: 1; color: {{{{muted}}}}">{k}</span><span>{v}</span></p>' for ic, k, v in rows)
    w = 310 if device == 'escritorio' else 306
    html = (f'<section style="background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 22px; padding: 24px; display: flex; flex-direction: column; gap: 12px">\n'
            f'<h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 22px; font-weight: 800">Datos del repo</h2>\n{ps}\n'
            f'<svg width="{w}" height="78" viewBox="0 0 310 78" role="img" aria-label="{chart_label}"><path d="M4 70H306" stroke="{{{{line}}}}" stroke-width="1"></path>{chart}</svg>\n'
            f'<p style="margin: 0; font-size: 15px; color: {{{{muted}}}}">{caption}</p>\n</section>')
    return html, 50 + 27 + len(rows) * 36 + 12 + 78 + 12 + th(caption, 300, 15, 1.4)

def share():
    return ('<button type="button" style="min-height: 44px; padding: 0 18px; border-radius: 999px; border: 2px solid {{ink}}; background: transparent; color: {{ink}}; font: inherit; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; gap: 8px"><span class="ms" style="font-size: 20px">share</span>Compartir este resultado</button>', 44)

def tech():
    return ('<details style="background: {{surface}}; border: 1px solid {{line}}; border-radius: 18px; padding: 18px 24px"><summary style="font-size: 18px; font-weight: 700; min-height: 28px">Detalle técnico: qué revisamos</summary><p style="margin: 12px 0 0; font-size: 16px; color: {{muted}}">9 revisiones, de README y enlaces a antigüedad de la cuenta del autor.</p></details>', 66)

def review(device):
    return ('<p style="margin: 0; display: flex; align-items: center; flex-wrap: wrap; gap: 8px; font-size: 16px; color: {{muted}}"><span class="ms" style="font-size: 20px">flag</span>¿Creés que nos equivocamos? <a href="#" style="color: {{ink}}; font-weight: 700">Pedir una revisión</a></p>',
            24 if device == 'escritorio' else 48)

def stack(parts, gap):
    return '\n'.join(p[0] for p in parts), sum(p[1] for p in parts) + gap * (len(parts) - 1)

def two_cols(left, right):
    """left, right: lists of (html, h). Desktop only."""
    lh, lH = stack(left, 16)
    rh, rH = stack(right, 20)
    html = (f'<div style="display: flex; gap: 40px; align-items: flex-start">\n<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 16px">\n{lh}\n</div>\n'
            f'<aside aria-label="Qué hacer" style="width: 360px; flex: none; display: flex; flex-direction: column; gap: 20px">\n{rh}\n</aside>\n</div>')
    return html, max(lH, rH)
