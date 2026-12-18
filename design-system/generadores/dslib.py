"""Helpers for the Ojito design-system boards. Everything uses {{token}} holes."""
import sys; sys.path.insert(0,'/home/user/ds')
from tokens import COLOR, GH, SPACE, RADIUS, TYPE, ICON, BREAK, CONTROL, MOTION, CONTAINER, READING
from contrast import cr

HELMET = """<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bitter:ital,wght@0,400..900;1,400..700&amp;family=Chivo:ital,wght@0,400..800;1,400&amp;family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,300..600,0..1,-25..0&amp;display=block">
<style>
body{margin:0}
a{color:inherit}a:hover{opacity:.78}
.ms{font-family:'Material Symbols Rounded';font-weight:400;font-style:normal;line-height:1;letter-spacing:normal;text-transform:none;display:inline-block;white-space:nowrap;word-wrap:normal;direction:ltr;font-feature-settings:'liga';font-variation-settings:'FILL' 0,'wght' 400,'GRAD' 0,'opsz' 24;flex:none}
.ms.f{font-variation-settings:'FILL' 1,'wght' 500,'GRAD' 0,'opsz' 24}
.num{display:block;line-height:1;font-variant-numeric:lining-nums tabular-nums}
.tnum{font-variant-numeric:lining-nums tabular-nums}
table{border-collapse:collapse}
</style>
</helmet>"""

def pal_js():
    items = ', '.join(f"{k}: '{v[0]}'" for k,v in COLOR.items())
    return "const pal = { " + items + " };"
TYPE_JS = "const type = { fDisplay: \"'Bitter', Georgia, serif\", fText: \"'Chivo', system-ui, sans-serif\" };"

def board(num, title, desc, body, h, w=1280):
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Sistema {num} · {title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
{HELMET}
<div style="width: {w}px; height: {h}px; box-sizing: border-box; padding: 56px 72px; background: {{{{bg}}}}; color: {{{{ink}}}}; font-family: {{{{fText}}}}; display: flex; flex-direction: column; gap: 40px">
<div style="display: flex; flex-direction: column; gap: 12px; max-width: 900px">
<span style="font-size: 14px; font-weight: 700; letter-spacing: .6px; text-transform: uppercase; color: {{{{red}}}}">Sistema {num} · Ojito</span>
<h1 style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 56px; line-height: 1.05; font-weight: 800">{title}</h1>
<p style="margin: 0; font-size: 20px; line-height: 1.5; color: {{{{muted}}}}">{desc}</p>
</div>
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview": {{"width": {w}, "height": {h}}}}}'>
class Component extends DCLogic {{
renderVals() {{
{pal_js()}
{TYPE_JS}
return {{ ...pal, ...type }};
}}
}}
</script>
</body>
</html>
"""

def sec(title, body, note=None, gap=20):
    n = f'<p style="margin: 0; font-size: 16px; line-height: 1.5; color: {{{{muted}}}}; max-width: 820px">{note}</p>' if note else ''
    return (f'<section style="display: flex; flex-direction: column; gap: {gap}px">'
            f'<div style="display: flex; flex-direction: column; gap: 8px"><h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 28px; line-height: 1.2; font-weight: 800">{title}</h2>{n}</div>'
            f'{body}</section>')

def cap(text, mono=False):
    """Spec caption under a sample."""
    return f'<span style="font-size: 14px; line-height: 1.45; color: {{{{muted}}}}">{text}</span>'

def tag(text):
    return f'<span class="tnum" style="font-size: 13px; font-weight: 700; color: {{{{ink}}}}; background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 8px; padding: 2px 8px; white-space: nowrap">{text}</span>'

def table(headers, rows, widths=None, fs=15):
    th = ''.join(f'<th scope="col" style="text-align: left; font-size: 14px; font-weight: 700; color: {{{{muted}}}}; padding: 0 16px 10px 0; border-bottom: 2px solid {{{{ink}}}}{";" + " width: " + widths[i] if widths else ""}">{h}</th>' for i,h in enumerate(headers))
    trs = ''
    for r in rows:
        trs += '<tr>' + ''.join(f'<td class="tnum" style="font-size: 16px; line-height: 1.45; padding: 10px 16px 10px 0; border-bottom: 1px solid {{{{line}}}}; vertical-align: top">{c}</td>' for c in r) + '</tr>'
    return f'<table style="width: 100%"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'

def icon(name, size=20, color=None, fill=False):
    c = f' color: {color};' if color else ''
    return f'<span class="ms{" f" if fill else ""}" aria-hidden="true" style="font-size: {size}px;{c}">{name}</span>'

# ------------------------------------------------------------------ buttons
BTN_SIZE = {'sm': (40, 16, 14, 16, 6), 'md': (44, 20, 16, 20, 8), 'lg': (52, 24, 18, 24, 8)}
def btn(variant='primary', size='md', state='normal', label='Analizar', ic=None, full=False):
    h, px, fs, isz, gap = BTN_SIZE[size]
    bg, fg, border = '{{ink}}', '{{bg}}', '0'
    if variant == 'secondary': bg, fg, border = 'transparent', '{{ink}}', '2px solid {{ink}}'
    if variant == 'danger': bg, fg = '{{red}}', '#FFFFFF'
    if variant == 'text': bg, fg = 'transparent', '{{ink}}'
    extra = ''
    if state == 'hover':
        bg = {'primary':'{{inkHover}}','secondary':'{{wash}}','danger':'{{redHover}}','text':'{{wash}}'}[variant]
    if state == 'press':
        bg = {'primary':'{{inkPress}}','secondary':'{{wash}}','danger':'{{redPress}}','text':'{{wash}}'}[variant]
        extra += ' transform: scale(.98);'
    if state == 'focus':
        extra += ' outline: 2px solid {{ink}}; outline-offset: 3px;'
    if state == 'disabled':
        bg, fg = ('{{disabledBg}}', '{{disabledInk}}') if variant in ('primary','danger') else ('transparent','{{disabledInk}}')
        if variant == 'secondary': border = '2px solid {{disabledBg}}'
    pad = px - (2 if variant == 'secondary' else 0)
    if variant == 'text': pad = 4
    deco = ' text-decoration: underline; text-underline-offset: 4px; text-decoration-thickness: 2px;' if variant == 'text' and state != 'disabled' else ''
    inner = ''
    if state == 'loading':
        inner = (f'<svg width="{isz}" height="{isz}" viewBox="0 0 24 24" aria-hidden="true" style="flex: none"><path d="M13 3.2C7.6 2.6 3.2 6.6 3.2 12s4 8.8 8.8 8.8 8.8-4 8.8-8.8" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"></path></svg>')
    elif ic:
        inner = icon(ic, isz)
    dis = ' disabled' if state == 'disabled' else ''
    busy = ' aria-busy="true"' if state == 'loading' else ''
    w = ' width: 100%;' if full else ''
    return (f'<button type="button"{dis}{busy} style="height: {h}px; box-sizing: border-box; padding: 0 {pad}px; border-radius: 999px; border: {border}; background: {bg}; color: {fg}; '
            f'font: inherit; font-size: {fs}px; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; gap: {gap}px;{deco}{extra}{w}">{inner}{label}</button>')

def icon_btn(state='normal', ic='close', label='Cerrar'):
    extra = ''
    bg = '{{surface}}'
    if state == 'hover': bg = '{{wash}}'
    if state == 'focus': extra = ' outline: 2px solid {{ink}}; outline-offset: 3px;'
    return (f'<button type="button" aria-label="{label}" style="width: 44px; height: 44px; border-radius: 50%; border: 1px solid {{{{line}}}}; background: {bg}; color: {{{{ink}}}}; '
            f'display: inline-flex; align-items: center; justify-content: center; padding: 0;{extra}">{icon(ic, 24)}</button>')

# ------------------------------------------------------------------ fields
def field(label, value='', ph='', state='normal', help=None, kind='text', fid='f', h=48):
    border = '1px solid {{fieldLine}}'; bg = '{{surface}}'; color = '{{ink}}'; pad = 16; extra = ''
    if state == 'hover': border = '1px solid {{ink}}'
    if state == 'focus': border = '2px solid {{ink}}'; pad = 15
    if state == 'error': border = '2px solid {{red}}'; pad = 15
    if state == 'disabled': border = '1px solid {{line}}'; bg = '{{disabledBg}}'; color = '{{disabledInk}}'
    dis = ' disabled' if state == 'disabled' else ''
    inv = ' aria-invalid="true"' if state == 'error' else ''
    v = f' value="{value}"' if value else ''
    p = f' placeholder="{ph}"' if ph else ''
    if kind == 'textarea':
        ctl = (f'<textarea id="{fid}"{dis}{inv}{p} rows="4" style="box-sizing: border-box; width: 100%; height: 120px; padding: 14px {pad}px; border-radius: 12px; border: {border}; background: {bg}; color: {color}; font: inherit; font-size: 16px; line-height: 1.5; resize: vertical">{value}</textarea>')
    else:
        ctl = (f'<input id="{fid}" type="{kind}"{v}{p}{dis}{inv} style="box-sizing: border-box; width: 100%; height: {h}px; padding: 0 {pad}px; border-radius: 12px; border: {border}; background: {bg}; color: {color}; font: inherit; font-size: 16px{extra}">')
    msg = ''
    if state == 'error':
        msg = f'<span style="display: flex; align-items: center; gap: 6px; font-size: 14px; line-height: 1.45; color: {{{{red}}}}; font-weight: 700">{icon("error", 16, fill=True)}{help}</span>'
    elif help:
        msg = f'<span style="font-size: 14px; line-height: 1.45; color: {{{{muted}}}}">{help}</span>'
    lc = '{{disabledInk}}' if state == 'disabled' else '{{ink}}'
    return (f'<div style="display: flex; flex-direction: column; gap: 8px"><label for="{fid}" style="font-size: 16px; font-weight: 700; color: {lc}">{label}</label>{ctl}{msg}</div>')

def url_field(size='lg', state='normal', value='', fid='u'):
    h = 52 if size == 'lg' else 44
    fs = 18 if size == 'lg' else 16
    border = '1px solid {{fieldLine}}'; pad = 20 if size == 'lg' else 16; extra = ''
    if state == 'focus': border = '2px solid {{ink}}'; pad -= 1
    if state == 'error': border = '2px solid {{red}}'; pad -= 1
    v = f' value="{value}"' if value else ''
    return (f'<div style="display: flex; gap: 8px; align-items: center"><label for="{fid}" style="position: absolute; left: -9999px">Enlace del repo</label>'
            f'<input id="{fid}" type="url"{v} placeholder="https://github.com/usuario/repo" style="flex: 1; min-width: 0; box-sizing: border-box; height: {h}px; padding: 0 {pad}px; border-radius: 999px; border: {border}; background: {{{{surface}}}}; color: {{{{ink}}}}; font: inherit; font-size: {fs}px{extra}">'
            f'{btn("primary", size, "normal", "Revisar" if size=="lg" else "Analizar", "search")}</div>')

def option(label, selected=False, state='normal', name='m'):
    border = '2px solid {{ink}}' if selected else '1px solid {{fieldLine}}'
    pad = 15 if selected else 16
    extra = ' outline: 2px solid {{ink}}; outline-offset: 3px;' if state == 'focus' else ''
    bg = '{{wash}}' if state == 'hover' else '{{surface}}'
    dot = ('<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true" style="flex: none"><circle cx="11" cy="11" r="9" fill="none" stroke="{{ink}}" stroke-width="2"></circle>'
           + ('<circle cx="11" cy="11" r="5" fill="{{ink}}"></circle>' if selected else '') + '</svg>')
    chk = ' checked' if selected else ''
    return (f'<label style="display: flex; align-items: center; gap: 12px; min-height: 48px; box-sizing: border-box; padding: 10px {pad}px; border-radius: 12px; border: {border}; background: {bg}; font-size: 16px; line-height: 1.4; font-weight: {700 if selected else 400};{extra}">'
            f'<input type="radio" name="{name}"{chk} style="position: absolute; left: -9999px">{dot}{label}</label>')

# ------------------------------------------------------------------ chips
CHIP = {'grave': ('{{redTint}}','{{red}}','error','Grave'),
        'leve': ('{{hiTint}}','{{hiInk}}','warning','Leve'),
        'duda': ('{{ochreTint}}','{{ochreInk}}','help','Duda'),
        'info': ('{{surface}}','{{ink}}','info','Dato'),
        'oficial': ('{{surface}}','{{ink}}','verified','Cuenta oficial')}
def chip(kind, label=None):
    bg, fg, ic, lab = CHIP[kind]
    b = ' border: 1px solid {{line}};' if kind in ('info','oficial') else ''
    return (f'<span style="display: inline-flex; align-items: center; gap: 4px; height: 26px; box-sizing: border-box; padding: 0 10px 0 8px; border-radius: 999px; background: {bg}; color: {fg};{b} font-size: 13px; font-weight: 700; white-space: nowrap">'
            f'{icon(ic, 16, fill=True)}{label or lab}</span>')

# ------------------------------------------------------------------ casilla
def checkbox(label, checked=False, state='normal', name='c'):
    box = ('<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true" style="flex: none; margin-top: 1px">'
           + (f'<rect x="1" y="1" width="20" height="20" rx="5" fill="{{{{ink}}}}"></rect><path d="M6 11.5l3.4 3.4L16.5 7.5" fill="none" stroke="{{{{bg}}}}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"></path>' if checked
              else '<rect x="2" y="2" width="18" height="18" rx="4" fill="{{surface}}" stroke="{{ink}}" stroke-width="2"></rect>')
           + '</svg>')
    extra = ' outline: 2px solid {{ink}}; outline-offset: 3px; border-radius: 8px;' if state == 'focus' else ''
    chk = ' checked' if checked else ''
    return (f'<label style="display: flex; align-items: flex-start; gap: 12px; min-height: 48px; box-sizing: border-box; padding: 12px 0; font-size: 16px; line-height: 1.4;{extra}">'
            f'<input type="checkbox" name="{name}"{chk} style="position: absolute; left: -9999px">{box}<span>{label}</span></label>')
