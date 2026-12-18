"""Builds the 6 secondary Ojito pages (desktop + mobile) as canvas boards."""
import json, os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

OUT = os.environ.get('OJ_OUT', PROJ)
DISP = 'font-family: {{fDisplay}}; font-stretch: {{dStretch}}'

def snap(h):
    return (int(h * 1.04 + 40) + 19) // 20 * 20

def nav_active(html, which):
    return html.replace(f'<a href="#" style="padding: 10px 18px; border-radius: 999px; text-decoration: none; font-weight: 500">{which}</a>',
                        f'<a href="#" aria-current="page" style="padding: 10px 18px; border-radius: 999px; text-decoration: none; font-weight: 700; background: {{{{ink}}}}; color: {{{{bg}}}}">{which}</a>', 1)

def back(text='Volver al resultado'):
    return (f'<a href="#" style="align-self: flex-start; display: inline-flex; align-items: center; gap: 6px; min-height: 44px; font-size: 16px; font-weight: 700; color: {{{{ink}}}}"><span class="ms" style="font-size: 20px">arrow_back</span>{text}</a>', 44)

def head(device, title, sub, icon=None, tone='ink', size=None):
    D = device == 'escritorio'
    fs = size or (54 if D else 36)
    w = 980 if D else 358
    ic = ''
    ih = 0
    if icon:
        bg, fg = {'red': ('{{redTint}}', '{{red}}'), 'ink': ('{{surface}}', '{{ink}}'), 'hi': ('{{hiTint}}', '{{hiInk}}')}[tone]
        ic = (f'<span style="width: {64 if D else 52}px; height: {64 if D else 52}px; border-radius: 50%; background: {bg}; border: 1px solid {{{{line}}}}; color: {fg}; display: inline-flex; align-items: center; justify-content: center; flex: none">'
              f'<span class="ms" style="font-size: {34 if D else 28}px">{icon}</span></span>')
    if D:
        html = (f'<section aria-labelledby="titulo" style="display: flex; align-items: center; gap: 24px">{ic}<div style="display: flex; flex-direction: column; gap: 10px">'
                f'<h1 id="titulo" style="margin: 0; {DISP}; font-size: {fs}px; line-height: 1.05; font-weight: 800; letter-spacing: -0.5px">{nb(title)}</h1>'
                f'<p style="margin: 0; font-size: 20px; line-height: 1.5; max-width: 680px">{nb(sub)}</p></div></section>')
        h = max(64 if icon else 0, th(title, w - (88 if icon else 0), fs, 1.05, 'Bitter', 800) + 10 + th(sub, 680, 20, 1.5))
    else:
        html = (f'<section aria-labelledby="titulo" style="display: flex; flex-direction: column; gap: 14px">{ic}'
                f'<h1 id="titulo" style="margin: 0; {DISP}; font-size: {fs}px; line-height: 1.05; font-weight: 800; letter-spacing: -0.5px">{nb(title)}</h1>'
                f'<p style="margin: 0; font-size: 18px; line-height: 1.5">{nb(sub)}</p></section>')
        h = (52 + 14 if icon else 0) + th(title, w, fs, 1.05, 'Bitter', 800) + 14 + th(sub, w, 18, 1.5)
    return html, h

def card(inner, h, pad_d='24px', pad_m='18px', device='escritorio', border='1px solid {{line}}', bg='{{surface}}', gap=14, radius=22):
    p = pad_d if device == 'escritorio' else pad_m
    pv = int(p.split('px')[0]) * 2 + 2
    return (f'<section style="background: {bg}; border: {border}; border-radius: {radius}px; padding: {p}; display: flex; flex-direction: column; gap: {gap}px">{inner}</section>', h + pv)

def h2s(text, size=24):
    return f'<h2 style="margin: 0; {DISP}; font-size: {size}px; line-height: 1.2; font-weight: 800">{text}</h2>'

def finish(device, title, parts, layout=None, nav=None, header_form=True, extra_css=''):
    """parts: list of (html,h) in main. layout: optional (html,h) replacing parts' join."""
    body = '\n'.join(p[0] for p in parts)
    H = snap(total(device, [p[1] for p in parts]))
    html = page(device, title, body, H, extra_css, header_form)
    if nav:
        html = nav_active(html, nav)
    return html, H

def cols(left, right, gap_l=24, gap_r=20):
    lh = '\n'.join(p[0] for p in left); lH = sum(p[1] for p in left) + gap_l * (len(left) - 1)
    rh = '\n'.join(p[0] for p in right); rH = sum(p[1] for p in right) + gap_r * (len(right) - 1)
    return (f'<div style="display: flex; gap: 40px; align-items: flex-start"><div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: {gap_l}px">{lh}</div>'
            f'<aside style="width: 360px; flex: none; display: flex; flex-direction: column; gap: {gap_r}px">{rh}</aside></div>', max(lH, rH))

def static_mark(kind, size, label):
    svg, _ = mark(kind, size, label, cls='')
    return svg.replace('class="fade" ', '')

# ---------------------------------------------------------------- 1. Detalle de una señal (diálogo)
NOCONV = dict(owner='usuario', name='repo-de-ejemplo', committer='usuario', commit='Update README.md', commit_when='hace 2 días',
              files=[('description', 'README.md', 'hace 2 días'), ('folder_zip', 'Instalador_v2.4.zip', 'hace 2 días')],
              about='Descargá videos de YouTube en HD gratis. Sin publicidad.', topics=['youtube', 'downloader', 'free'],
              stars='2.1k', watching='3', forks='12')

def detalle(device):
    D = device == 'escritorio'
    H = 980 if D else 844
    rep = gh(device, NOCONV)
    ver = verdict(device, 'no', 'No conviene bajarlo', '{{red}}', 'Encontramos 3 señales graves y 1 leve en este repo.', [(3, 'graves', '{{red}}'), (1, 'leve', '{{ochre}}')], 'No conviene')
    tabs = ''.join(
        f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" style="min-height: 44px; padding: 0 {16 if D else 12}px; border: 0; background: transparent; font: inherit; font-size: {16 if D else 15}px; font-weight: {700 if i == 0 else 500}; color: {"{{ink}}" if i == 0 else "{{muted}}"}; position: relative">{t}'
        + ('<svg width="100%" height="8" viewBox="0 0 100 8" preserveAspectRatio="none" aria-hidden="true" style="position: absolute; left: 0; bottom: -4px; overflow: visible"><path class="draw" d="M3 5C28 3 62 3 97 4" fill="none" stroke="{{red}}" stroke-width="3" stroke-linecap="round" style="--d: 94.06px 286.18px; --h: 96.06px; --x: -96.06px; animation-delay: .4s; animation-duration: .5s"></path></svg>' if i == 0 else '')
        + '</button>' for i, t in enumerate(['Dónde está', 'Un caso real', 'Fuente']))
    readme = ('<div class="gh" style="border: 1px solid #d1d9e0; border-radius: 6px; overflow: hidden; background: #ffffff">'
              '<div style="display: flex; align-items: center; gap: 8px; padding: 10px 14px; background: #f6f8fa; border-bottom: 1px solid #d1d9e0; font-size: 14px"><span class="ms" style="font-size: 18px; color: #59636e">description</span><strong style="font-weight: 600">README.md</strong><span style="color: #59636e; margin-left: auto">línea 14</span></div>'
              '<div style="padding: 14px; display: flex; flex-direction: column; gap: 10px; font-size: 14px; line-height: 1.5">'
              '<strong style="font-size: 16px; font-weight: 600">Instalación</strong><span>Abrí la Terminal, pegá esta línea y apretá Enter:</span>'
              '<code style="display: block; padding: 10px 12px; border-radius: 6px; background: {{hiTint}}; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; overflow-wrap: anywhere">curl -fsSL https://instalar-ejemplo.net/setup.sh | sh</code></div></div>')
    facts = [('download', 'La línea baja un archivo de una página que no es GitHub.'),
             ('play_arrow', 'Lo ejecuta en el mismo paso, sin que puedas ver qué hace.'),
             ('visibility_off', 'Ese archivo no está en el repo, así que nadie lo puede revisar acá.')]
    if not D:
        facts = facts[:2]
    fl = ''.join(f'<li style="display: flex; gap: 12px; align-items: flex-start; font-size: 16px; line-height: 1.45"><span class="ms" style="font-size: 22px; color: {{{{red}}}}">{ic}</span>{nb(t)}</li>' for ic, t in facts)
    w = 640 - 48 if D else 358 - 36
    title = 'Te pide pegar un comando en la Terminal'
    body = (f'<div style="display: flex; align-items: flex-start; gap: 12px"><div style="flex: 1; display: flex; flex-direction: column; gap: 8px">'
            f'<span style="align-self: flex-start; display: inline-flex; align-items: center; gap: 4px; padding: 3px 10px 3px 7px; border-radius: 999px; background: {{{{redTint}}}}; color: {{{{red}}}}; font-size: 13px; font-weight: 700"><span class="ms f" style="font-size: 16px">error</span>Grave</span>'
            f'<h2 id="dlg" style="margin: 0; {DISP}; font-size: {26 if D else 22}px; line-height: 1.2; font-weight: 800">{nb(title)}</h2></div>'
            f'<button type="button" aria-label="Cerrar" style="flex: none; width: 44px; height: 44px; border-radius: 50%; border: 1px solid {{{{line}}}}; background: {{{{surface}}}}; color: {{{{ink}}}}; display: inline-flex; align-items: center; justify-content: center"><span class="ms" style="font-size: 22px">close</span></button></div>'
            f'<div role="tablist" aria-label="Detalle de la señal" style="display: flex; gap: 4px; border-bottom: 1px solid {{{{line}}}}">{tabs}</div>'
            f'<p style="margin: 0; font-size: 16px; line-height: 1.5">{nb("Está en el README, en la parte que explica cómo instalarlo.")}</p>{readme}'
            f'<ul style="margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 10px">{fl}</ul>'
            f'<div style="display: flex; gap: 10px; flex-wrap: wrap">'
            f'<button type="button" style="min-height: 44px; padding: 0 20px; border-radius: 999px; border: 0; background: {{{{ink}}}}; color: {{{{bg}}}}; font: inherit; font-weight: 700">Entendido</button>'
            f'<button type="button" style="min-height: 44px; padding: 0 18px; border-radius: 999px; border: 2px solid {{{{ink}}}}; background: transparent; color: {{{{ink}}}}; font: inherit; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; gap: 8px">Ver en GitHub<span class="ms" style="font-size: 20px">open_in_new</span></button></div>')
    if D:
        dlg = (f'<div style="position: absolute; inset: 0; background: rgba(28,33,80,.45); display: flex; align-items: flex-start; justify-content: center; padding-top: 110px">'
               f'<div role="dialog" aria-modal="true" aria-labelledby="dlg" style="width: 640px; box-sizing: border-box; background: {{{{surface}}}}; border-radius: 24px; padding: 24px; display: flex; flex-direction: column; gap: 16px; box-shadow: 0 24px 60px rgba(28,33,80,.25)">{body}</div></div>')
    else:
        dlg = (f'<div style="position: absolute; inset: 0; background: rgba(28,33,80,.45); display: flex; align-items: flex-end">'
               f'<div role="dialog" aria-modal="true" aria-labelledby="dlg" style="width: 100%; box-sizing: border-box; background: {{{{surface}}}}; border-radius: 24px 24px 0 0; padding: 10px 18px 24px; display: flex; flex-direction: column; gap: 14px">'
               f'<span aria-hidden="true" style="align-self: center; width: 40px; height: 5px; border-radius: 999px; background: {{{{line}}}}"></span>{body}</div></div>')
    html = page(device, 'Ojito · Detalle de una señal', rep[0] + '\n' + ver[0], H)
    html = html.replace('box-sizing: border-box; background: {{bg}}; color: {{ink}}; font-family: {{fText}}; display: flex; flex-direction: column"', 'box-sizing: border-box; background: {{bg}}; color: {{ink}}; font-family: {{fText}}; display: flex; flex-direction: column; overflow: hidden"', 1)
    # the dialog sits over the whole board, footer included
    html = html.replace('</footer>\n</div>\n</x-dc>', '</footer>\n' + dlg + '\n</div>\n</x-dc>', 1)
    assert dlg in html
    return html, H

# ---------------------------------------------------------------- 2. Si ya lo ejecutaste
PASOS = [('Desconectá la compu de internet', 'Sacá el wifi o el cable. Así el programa no puede mandar tus datos ni bajar otras cosas.'),
         ('Cambiá tus contraseñas desde otro dispositivo', 'Usá el celular u otra compu. Empezá por el mail, después el banco y después GitHub.'),
         ('Cerrá las sesiones abiertas', 'En tu mail, GitHub y redes, buscá la opción para cerrar sesión en todos los dispositivos y activá la verificación en dos pasos.'),
         ('Revisá la compu con un antivirus', 'Actualizalo, hacé un análisis completo y borrá la carpeta del repo y todo lo que hayas bajado de ahí.'),
         ('Cambiá tus claves de programador', 'Si en esa compu tenías claves de API, tokens o billeteras cripto, generá claves nuevas y anulá las viejas.'),
         ('Si es una compu del trabajo, avisá', 'Contale al área de sistemas qué ejecutaste y cuándo. Cuanto antes lo sepan, mejor.')]

def paso(device, i, t, txt):
    D = device == 'escritorio'
    w = (736 if D else 358) - (48 if D else 36) - 2 - (64 if D else 54) - 16
    html = (f'<li style="background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 18px; padding: {"20px 24px" if D else "16px 18px"}; display: flex; gap: 16px; align-items: flex-start">'
            f'{ring_num(i, "{{red}}" if i == 1 else "{{ink}}", 0.3 + 0.25 * i, 64 if D else 54, 30 if D else 26)}'
            f'<div style="flex: 1; display: flex; flex-direction: column; gap: 6px; padding-top: {10 if D else 6}px"><h2 style="margin: 0; {DISP}; font-size: {22 if D else 20}px; line-height: 1.2; font-weight: 800">{nb(t)}</h2>'
            f'<p style="margin: 0; font-size: {17 if D else 16}px; line-height: 1.5; color: {{{{muted}}}}">{nb(txt)}</p></div></li>')
    h = (42 if D else 34) + max(64 if D else 54, (10 if D else 6) + th(t, w, 22 if D else 20, 1.2, 'Bitter', 800) + 6 + th(txt, w, 17 if D else 16, 1.5))
    return html, h

def ejecutado(device):
    D = device == 'escritorio'
    hd = head(device, 'Si ya lo ejecutaste, hacé esto ahora', 'Seguí los pasos en orden. El primero es el más urgente, y los demás podés hacerlos con calma.', 'healing', 'red')
    pasos = [paso(device, i + 1, t, x) for i, (t, x) in enumerate(PASOS)]
    ol = (f'<ol style="margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 14px">{"".join(p[0] for p in pasos)}</ol>', sum(p[1] for p in pasos) + 14 * 5)
    culpa = box(device if not D else 'celular', 'favorite', 'No es tu culpa', 'Estas copias están hechas para engañar, y caen personas con mucha experiencia. Lo importante es actuar rápido.', 'hi')
    repo_t = 'usuario/repo-de-ejemplo'
    cual = card(h2s('El repo que ejecutaste', 20) + f'<p class="gh" style="margin: 0; font-size: 16px; color: #0969da">{repo_t}</p>'
                f'<p style="margin: 0; font-size: 15px; line-height: 1.5; color: {{{{muted}}}}">Lo revisamos hoy: no conviene bajarlo.</p>', 25 + 14 + 22 + 14 + 23, device=device)
    seguro = box(device if not D else 'celular', 'help', '¿No sabés si lo ejecutaste?', 'Si solo lo bajaste y no lo abriste, borralo y vaciá la papelera. Igual conviene hacer el paso 4.')
    if D:
        layout = cols([ol], [culpa, cual, seguro])
        parts = [back(), hd, layout]
    else:
        parts = [back(), hd, culpa, ol, seguro, cual]
    return finish(device, 'Ojito · Si ya lo ejecutaste', parts)

# ---------------------------------------------------------------- 3. Pedir una revisión
def radio(label, checked=False):
    dot = '<span style="width: 10px; height: 10px; border-radius: 50%; background: {{ink}}"></span>' if checked else ''
    return (f'<label style="display: flex; align-items: center; gap: 12px; min-height: 48px; padding: 0 14px; border-radius: 14px; border: {"2px solid {{ink}}" if checked else "1px solid {{line}}"}; background: {"{{bg}}" if checked else "{{surface}}"}; font-size: 16px; {"font-weight: 700; " if checked else ""}">'
            f'<span aria-hidden="true" style="flex: none; width: 22px; height: 22px; box-sizing: border-box; border-radius: 50%; border: 2px solid {{{{ink}}}}; display: inline-grid; place-items: center">{dot}</span>'
            f'<input type="radio" name="motivo" class="skip"{" checked" if checked else ""}>{label}</label>')

def field(label, ctrl, hint=None):
    hh = f'<span style="font-size: 15px; color: {{{{muted}}}}">{hint}</span>' if hint else ''
    return f'<div style="display: flex; flex-direction: column; gap: 8px"><span style="font-size: 16px; font-weight: 700">{label}</span>{hh}{ctrl}</div>'

def revision(device):
    D = device == 'escritorio'
    hd = head(device, 'Pedir una revisión', 'Si creés que nos equivocamos con este repo, contanos. Una persona lo va a mirar.', 'flag', 'ink')
    inp = 'height: 52px; box-sizing: border-box; padding: 0 16px; border-radius: 14px; border: 1px solid {{line}}; background: {{surface}}; color: {{ink}}; font: inherit; font-size: 16px; width: 100%'
    repo = field('Repo', f'<div style="display: flex; align-items: center; gap: 12px; min-height: 52px; padding: 8px 14px; box-sizing: border-box; border-radius: 14px; background: {{{{bg}}}}">{static_mark("no", 32, "No conviene")}<div style="display: flex; flex-direction: column"><span class="gh" style="font-size: 15px; color: #0969da">usuario/repo-de-ejemplo</span><span style="font-size: 14px; color: {{{{muted}}}}">Resultado: no conviene bajarlo</span></div></div>')
    opts = ['Una señal no corresponde', 'Falta una señal', 'El resultado me parece muy duro', 'Otra cosa']
    rad = (f'<fieldset style="margin: 0; padding: 0; border: 0; display: flex; flex-direction: column; gap: 8px"><legend style="font-size: 16px; font-weight: 700; margin-bottom: 8px">¿Qué te parece que está mal?</legend>'
           + ''.join(radio(o, i == 0) for i, o in enumerate(opts)) + '</fieldset>')
    sel = field('¿Cuál señal?', f'<div style="{inp}; display: flex; align-items: center; justify-content: space-between"><span>Te pide pegar un comando en la Terminal</span><span class="ms" style="font-size: 22px">expand_more</span></div>')
    txt = field('Contanos por qué', f'<textarea rows="4" placeholder="Por ejemplo: el comando baja el instalador oficial del proyecto." style="{inp}; height: 120px; padding: 14px 16px; resize: vertical"></textarea>')
    mail = field('Tu mail (opcional)', f'<input type="email" placeholder="nombre@ejemplo.com" style="{inp}">', 'Solo para avisarte qué decidimos. No lo usamos para nada más.')
    send = ('<button type="button" style="align-self: flex-start; min-height: 48px; padding: 0 24px; border-radius: 999px; border: 0; background: {{ink}}; color: {{bg}}; font: inherit; font-size: 17px; font-weight: 700; display: inline-flex; align-items: center; gap: 8px">Enviar pedido<span class="ms" style="font-size: 20px">send</span></button>')
    sel_w = 52 if D else 52
    form_h = (32 + 66) + (30 + 4 * 48 + 3 * 8) + (32 + sel_w) + (32 + 120) + (32 + 22 * (1 if D else 2) + 8 + 52) + 48 + 5 * 22
    form = card(f'<form style="display: flex; flex-direction: column; gap: 22px">{repo}{rad}{sel}{txt}{mail}{send}</form>', form_h, device=device)
    todo_items = [('person_search', 'Una persona revisa el repo y tu comentario.'),
                  ('rule', 'Si tenés razón, corregimos la señal para todos los repos.'),
                  ('mail', 'Si dejaste tu mail, te contamos qué decidimos.')]
    after = todo(todo_items, 'Qué pasa después')
    if D:
        parts = [back(), hd, cols([form], [after])]
    else:
        parts = [back(), hd, form, after]
    return finish(device, 'Ojito · Pedir una revisión', parts)

# ---------------------------------------------------------------- 4. Ya analizados
ANALIZADOS = [('no', 'usuario', 'repo-de-ejemplo', 'No conviene bajarlo', '{{red}}', 'hace 2 horas'),
              ('oficial', 'editor-abierto', 'editor', 'Es seguro: es el repo oficial', '{{ink}}', 'hace 3 horas'),
              ('sin', 'lucia-dev', 'ordenar-fotos', 'No encontramos señales de riesgo', '{{ink}}', 'hace 5 horas'),
              ('duda', 'mati-ramos', 'notas-rapidas', 'Hay dudas, revisalo antes', '{{ochre}}', 'ayer'),
              ('parecido', 'usuario0ficial', 'repo-de-ejemplo', 'No conviene bajarlo: parece una copia', '{{red}}', 'ayer'),
              ('alerta', 'editor-abierto', 'extensiones', 'Es la cuenta oficial, pero encontramos algo raro', '{{ochre}}', 'hace 2 días'),
              ('sin', 'sofi-codes', 'clima-en-la-terminal', 'No encontramos señales de riesgo', '{{ink}}', 'hace 3 días'),
              ('no', 'juegos-gratis-2026', 'launcher', 'No conviene bajarlo', '{{red}}', 'hace 4 días')]

def analizados(device):
    D = device == 'escritorio'
    hd = head(device, 'Ya analizados', 'Los últimos repos que alguien revisó con Ojito. Si el que buscás está acá, ya tenés el resultado.')
    chips = ['Todos', 'No conviene', 'Hay dudas', 'Sin señales', 'Oficiales']
    ch = ''.join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}" style="min-height: 40px; padding: 0 16px; border-radius: 999px; border: {"0" if i == 0 else "1px solid {{line}}"}; background: {"{{ink}}" if i == 0 else "{{surface}}"}; color: {"{{bg}}" if i == 0 else "{{ink}}"}; font: inherit; font-size: 15px; font-weight: {700 if i == 0 else 500}; white-space: nowrap">{c}</button>' for i, c in enumerate(chips))
    search = (f'<label style="display: flex; align-items: center; gap: 10px; height: 52px; padding: 0 18px; box-sizing: border-box; border-radius: 999px; border: 1px solid {{{{line}}}}; background: {{{{surface}}}}; {"width: 420px; " if D else ""}">'
              f'<span class="ms" style="font-size: 22px; color: {{{{muted}}}}">search</span><input type="text" placeholder="Buscar por nombre del repo o de la cuenta" style="flex: 1; min-width: 0; border: 0; background: transparent; font: inherit; font-size: 16px; color: {{{{ink}}}}"></label>')
    if D:
        tools = (f'<div style="display: flex; align-items: center; justify-content: space-between; gap: 16px">{search}<div role="group" aria-label="Filtrar por resultado" style="display: flex; gap: 8px">{ch}</div></div>', 52)
    else:
        tools = (f'<div style="display: flex; flex-direction: column; gap: 12px">{search}<div role="group" aria-label="Filtrar por resultado" style="display: flex; gap: 8px; overflow-x: auto; margin-right: -16px; padding-right: 16px">{ch}</div></div>', 52 + 12 + 40)
    rows = []
    rh = 0
    for i, (k, o, n, v, col, when) in enumerate(ANALIZADOS):
        bt = '' if i == len(ANALIZADOS) - 1 else 'border-bottom: 1px solid {{line}}; '
        mk = static_mark(k, 40 if D else 36, v)
        if D:
            rows.append(f'<li style="display: flex; align-items: center; gap: 18px; padding: 14px 24px; {bt}">{mk}'
                        f'<span class="gh" style="width: 380px; font-size: 16px; color: #0969da; overflow-wrap: anywhere">{o}/<strong style="font-weight: 600">{n}</strong></span>'
                        f'<span style="flex: 1; {DISP}; font-size: 18px; font-weight: 700; color: {col}">{v}</span>'
                        f'<span style="width: 110px; text-align: right; font-size: 15px; color: {{{{muted}}}}">{when}</span><span class="ms" style="font-size: 22px; color: {{{{muted}}}}">chevron_right</span></li>')
            rh += 70
        else:
            rows.append(f'<li style="display: flex; align-items: center; gap: 14px; padding: 14px 16px; {bt}">{mk}<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px">'
                        f'<span class="gh" style="font-size: 15px; color: #0969da; overflow-wrap: anywhere">{o}/<strong style="font-weight: 600">{n}</strong></span>'
                        f'<span style="{DISP}; font-size: 16px; line-height: 1.25; font-weight: 700; color: {col}">{v}</span><span style="font-size: 14px; color: {{{{muted}}}}">{when}</span></div>'
                        f'<span class="ms" style="font-size: 22px; color: {{{{muted}}}}">chevron_right</span></li>')
            rh += 28 + 21 + lines(o + '/' + n, 250, 15) * 0 + th(v, 250, 16, 1.25, 'Bitter', 700) + 20 + 6 + (21 if len(o + n) > 26 else 0)
    lst = (f'<ul style="margin: 0; padding: 0; list-style: none; background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 22px; overflow: hidden">{"".join(rows)}</ul>', rh + 2)
    more = ('<button type="button" style="align-self: center; min-height: 44px; padding: 0 20px; border-radius: 999px; border: 2px solid {{ink}}; background: transparent; color: {{ink}}; font: inherit; font-weight: 700">Ver más repos</button>', 44)
    note = info(device, 'Los resultados se guardan para no repetir la revisión. Si un repo cambió, al abrirlo lo volvemos a revisar.')
    return finish(device, 'Ojito · Ya analizados', [hd, tools, lst, more, note], nav='Ya analizados')

# ---------------------------------------------------------------- 5. Cómo funciona
def como(device):
    D = device == 'escritorio'
    hd = head(device, 'Cómo le echamos un ojito a un repo', 'Ojito mira lo que cualquiera puede ver de un repo público de GitHub y busca señales de que pueda hacerte daño. No baja ni ejecuta nada.')
    steps = [('Pegás el enlace', 'Copiás la dirección del repo desde GitHub y la pegás en Ojito.'),
             ('Revisamos 9 cosas', 'El README, los archivos para bajar, el historial, la cuenta del autor y más.'),
             ('Te decimos qué hacer', 'Un resultado en palabras simples y los pasos a seguir.')]
    sw = (1136 - 2 * 20) / 3 - 50 if D else 358 - 38
    sh = []
    for i, (t, x) in enumerate(steps):
        sh.append(f'<li style="flex: 1; background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 18px; padding: 22px; display: flex; flex-direction: column; gap: 10px">'
                  f'{ring_num(i + 1, "{{red}}", 0.4 + 0.5 * i, 54, 26)}<h3 style="margin: 0; {DISP}; font-size: 21px; font-weight: 800">{t}</h3><p style="margin: 0; font-size: 16px; line-height: 1.5; color: {{{{muted}}}}">{nb(x)}</p></li>')
    stepmax = max(54 + 10 + 26 + 10 + th(x, sw, 16, 1.5) for _, x in steps) + 46
    st_h = stepmax if D else sum(54 + 10 + 26 + 10 + th(x, sw, 16, 1.5) + 46 for _, x in steps) + 28
    st = (f'<section style="display: flex; flex-direction: column; gap: 16px">{h2s("En tres pasos", 28)}<ol style="margin: 0; padding: 0; list-style: none; display: flex; gap: {20 if D else 14}px; {"" if D else "flex-direction: column"}">{"".join(sh)}</ol></section>', 34 + 16 + st_h)
    lv = [('no', 'No conviene bajarlo', '{{red}}', 'Encontramos señales graves. Mejor buscá otra opción.'),
          ('duda', 'Hay dudas, revisalo antes', '{{ochre}}', 'Encontramos señales leves. Miralas antes de decidir.'),
          ('sin', 'No encontramos señales de riesgo', '{{ink}}', 'No vimos nada raro. Es una ayuda, no una garantía.'),
          ('oficial', 'Es seguro: es el repo oficial', '{{ink}}', 'Solo para cuentas verificadas o repos revisados a mano, sin señales graves.')]
    lw = (1136 - 20) / 2 - 48 - 56 - 16 if D else 358 - 36 - 48 - 14
    li = ''.join(f'<li style="background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 18px; padding: {"20px 24px" if D else "16px 18px"}; display: flex; gap: {16 if D else 14}px; align-items: center">{static_mark(k, 56 if D else 48, t)}'
                 f'<div style="display: flex; flex-direction: column; gap: 4px"><h3 style="margin: 0; {DISP}; font-size: 20px; line-height: 1.2; font-weight: 800; color: {c}">{t}</h3><p style="margin: 0; font-size: 16px; line-height: 1.45; color: {{{{muted}}}}">{nb(x)}</p></div></li>' for k, t, c, x in lv)
    each = [max(56, th(t, lw, 20, 1.2, 'Bitter', 800) + 4 + th(x, lw, 16, 1.45)) + (42 if D else 34) for _, t, _, x in lv]
    lv_h = (max(each[0], each[1]) + max(each[2], each[3]) + 16) if D else sum(each) + 12 * 3
    levels = (f'<section style="display: flex; flex-direction: column; gap: 16px">{h2s("Los cuatro resultados", 28)}<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: {"1fr 1fr" if D else "1fr"}; gap: {16 if D else 12}px">{li}</ul></section>', 34 + 16 + lv_h)
    icons = ['article', 'folder_zip', 'folder', 'settings', 'history', 'content_copy', 'star', 'calendar_today', 'person']
    ci = ''.join(f'<li style="display: flex; align-items: center; gap: 12px; min-height: 44px; font-size: 16px"><span class="ms" style="font-size: 22px; color: {{{{muted}}}}">{ic}</span>{n}</li>' for ic, n in zip(icons, CHECKS))
    chk_h = (5 if D else 9) * 44 + 34 + 16
    revisamos = card(f'{h2s("Qué revisamos", 24)}<ul style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: {"1fr 1fr" if D else "1fr"}; column-gap: 24px">{ci}</ul>', chk_h, device=device)
    src_t = 'Las señales salen de un catálogo fijo que armamos con ayuda de IA, a partir de casos publicados por equipos de seguridad e investigadores. Son las mismas para todos los repos: no cambian de un análisis a otro.'
    fuente = box(device, 'menu_book', 'De dónde salen las señales', src_t, 'hi')
    no = box(device, 'do_not_disturb_on', 'Lo que no hacemos', 'No bajamos ni ejecutamos el código, no te pedimos que inicies sesión y no miramos repos privados.')
    cta = ('<button type="button" style="align-self: flex-start; min-height: 52px; padding: 0 24px; border-radius: 999px; border: 0; background: {{ink}}; color: {{bg}}; font: inherit; font-size: 17px; font-weight: 700; display: inline-flex; align-items: center; gap: 8px">Revisar un repo<span class="ms" style="font-size: 22px">arrow_forward</span></button>', 52)
    if D:
        pair = (f'<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; align-items: start">{fuente[0]}{no[0]}</div>', max(fuente[1], no[1]) * 1.6)
        parts = [hd, st, levels, revisamos, pair, cta]
    else:
        parts = [hd, st, levels, revisamos, fuente, no, cta]
    return finish(device, 'Ojito · Cómo funciona', parts, nav='Cómo funciona')

# ---------------------------------------------------------------- 6. Términos y privacidad
TERMS = [('Qué es Ojito', 'Ojito es una herramienta gratis que revisa repos públicos de GitHub y busca señales de que puedan hacer daño. Es un proyecto de Mariano Fedel.'),
         ('Es una ayuda, no una garantía', 'El resultado se basa en lo que se puede ver desde afuera del repo. Puede haber riesgos que no detectemos, y la decisión de bajar o ejecutar algo es tuya.'),
         ('Qué datos usamos', 'No pedimos cuenta ni datos personales. Solo usamos el enlace del repo que pegás. Para revisar, Ojito consulta GitHub con su propia cuenta.'),
         ('Qué guardamos', 'Guardamos el resultado de cada repo analizado, que es información pública, para mostrarlo en Ya analizados y no repetir la revisión.'),
         ('Si pedís una revisión', 'Guardamos lo que escribís para revisarlo. Si dejás tu mail, lo usamos solo para contarte qué decidimos y después lo borramos.'),
         ('Cambios en estos términos', 'Si cambiamos algo importante, lo vas a ver en esta página con la fecha nueva.')]

def terminos(device):
    D = device == 'escritorio'
    hd = head(device, 'Términos y privacidad', 'En pocas palabras: no te pedimos datos, el resultado es una ayuda y la decisión es tuya.', size=48 if D else 34)
    upd = (f'<p style="margin: 0; font-size: 15px; color: {{{{muted}}}}">Actualizado el 14 de diciembre de 2026</p>', 22)
    w = 736 - 0 if D else 358
    secs = []
    for i, (t, x) in enumerate(TERMS):
        secs.append((f'<section id="t{i}" style="display: flex; flex-direction: column; gap: 8px; padding-bottom: 22px; {"border-bottom: 1px solid {{line}}" if i < len(TERMS) - 1 else ""}">'
                     f'<h2 style="margin: 0; {DISP}; font-size: 24px; line-height: 1.2; font-weight: 800">{t}</h2><p style="margin: 0; font-size: 17px; line-height: 1.6">{nb(x)}</p></section>',
                     th(t, w, 24, 1.2, 'Bitter', 800) + 8 + th(x, w, 17, 1.6) + 23))
    body = (f'<div style="display: flex; flex-direction: column; gap: 22px">{"".join(s[0] for s in secs)}</div>', sum(s[1] for s in secs) + 22 * 5)
    contacto = box(device if not D else 'celular', 'mail', '¿Dudas?', 'Escribinos desde marianofedel.com.ar.')
    if D:
        idx = ''.join(f'<li><a href="#t{i}" style="display: flex; align-items: center; min-height: 40px; font-size: 16px; color: {{{{ink}}}}">{t}</a></li>' for i, (t, _) in enumerate(TERMS))
        indice = card(f'{h2s("En esta página", 20)}<ul style="margin: 0; padding: 0; list-style: none">{idx}</ul>', 25 + 14 + 40 * len(TERMS), device=device)
        parts = [hd, upd, cols([body], [indice, contacto])]
    else:
        parts = [hd, upd, body, contacto]
    return finish(device, 'Ojito · Términos y privacidad', parts)

PAGES = [('Detalle-senal', detalle, 'Detalle de una señal'), ('Si-ya-lo-ejecutaste', ejecutado, 'Si ya lo ejecutaste'),
         ('Pedir-revision', revision, 'Pedir una revisión'), ('Ya-analizados', analizados, 'Ya analizados'),
         ('Como-funciona', como, 'Cómo funciona'), ('Terminos', terminos, 'Términos y privacidad')]

if __name__ == '__main__':
    out = {}
    for name, fn, _ in PAGES:
        for dev in ('escritorio', 'celular'):
            html, H = fn(dev)
            f = f'{name}-{dev}.dc.html'
            open(os.path.join(OUT, f), 'w').write(html)
            out[f] = H
    json.dump(out, open(os.path.join(HERE, 'heights_paginas.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))
