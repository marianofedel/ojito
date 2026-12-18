"""Builds the missing Ojito screens (9 states, desktop + mobile) as canvas boards."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

OUT = os.environ.get('OJ_OUT', PROJ)

# ---------------------------------------------------------------- example repos
FOTOS = dict(owner='lucia-dev', name='ordenar-fotos', committer='lucia-dev', commit='Mejora la lectura de fechas de las fotos',
             commit_when='hace 5 días', files=[('folder', 'src', 'hace 5 días'), ('description', 'README.md', 'hace 3 semanas'), ('description', 'requirements.txt', 'hace 2 meses')],
             about='Ordena tus fotos en carpetas por fecha y lugar. Funciona sin conexión.', topics=['fotos', 'python', 'cli'],
             stars='214', watching='6', forks='31')
NOTAS = dict(owner='mati-ramos', name='notas-rapidas', committer='mati-ramos', commit='Fix typo',
             commit_when='hace 1 día', files=[('folder', 'app', 'hace 1 día'), ('description', 'README.md', 'hace 1 mes'), ('description', 'package.json', 'hace 1 día')],
             about='Una app chiquita para tomar notas desde la terminal.', topics=['notas', 'terminal', 'javascript'],
             stars='87', watching='3', forks='9')
EDITOR = dict(owner='editor-abierto', name='editor', verified=True, committer='editor-abierto-bot', commit='Merge pull request #48211 from editor-abierto/release',
              commit_when='hace 3 horas', files=[('folder', '.github', 'hace 2 días'), ('folder', 'src', 'hace 3 horas'), ('description', 'README.md', 'hace 4 meses')],
              about='Editor de código abierto y gratuito, para Windows, Mac y Linux.', topics=['editor', 'open-source', 'typescript'],
              stars='168k', watching='3.2k', forks='29.4k')
EDITOR_ALERTA = dict(EDITOR, commit='Agrega configuración para asistentes de IA', commit_when='hace 6 horas',
                     files=[('folder', '.github', 'hace 2 días'), ('description', '.ai-config.json', 'hace 6 horas'), ('folder', 'src', 'hace 6 horas')])
COPIA = dict(owner='usuario0ficial', name='repo-de-ejemplo', committer='usuario0ficial', commit='Update README.md',
             commit_when='hace 2 días', files=[('description', 'README.md', 'hace 2 días'), ('folder_zip', 'Instalador_v3.1.zip', 'hace 2 días')],
             about='Versión oficial con todas las funciones desbloqueadas. Descargá el instalador.', topics=['oficial', 'free', 'windows'],
             stars='1.4k', watching='2', forks='4')

TODO_DUDA = [('visibility', 'Mirá la señal leve y fijate si tiene una explicación razonable.'),
             ('schedule', 'Si no te convence, esperá unos días y volvé a analizarlo.'),
             ('forum', 'Si conocés a alguien que use este repo, preguntale.')]
TODO_SIN = [('check_circle', 'Podés seguir, con el cuidado de siempre.'),
            ('download', 'Bajalo desde la página del repo, no desde enlaces de otros lados.'),
            ('update', 'Si el repo cambia mucho, volvé a analizarlo.')]
TODO_OFICIAL = [('check_circle', 'Podés bajarlo desde la página oficial.'),
                ('badge', 'Fijate que el nombre de la cuenta sea exactamente este.'),
                ('update', 'Actualizalo desde la app o desde esta misma página.')]
TODO_ALERTA = [('pause_circle', 'Esperá antes de actualizar a la versión de hoy.'),
               ('campaign', 'Mirá si la organización avisó algo en su sitio o sus redes.'),
               ('smart_toy', 'Si lo abriste con un asistente de IA, revisá qué ejecutó.')]
TODO_COPIA = [('block', 'No lo bajes y no lo ejecutes.'),
              ('travel_explore', 'Buscá el repo original y analizalo.'),
              ('flag', 'Si querés, reportalo en GitHub con el botón Report.')]
TODO_PARCIAL = [('refresh', 'Volvé a analizarlo en unos minutos para completar la revisión.'),
                ('visibility', 'Mientras tanto, mirá lo que sí revisamos.'),
                ('download', 'Si lo vas a bajar ya, hacelo desde la página del repo.')]

DATOS_TRANQUI = ([('calendar_today', 'Creado', 'marzo de 2024'), ('person', 'Cuenta del autor', '6 años'), ('star', 'Stars', '214')],
                 CHART_STEADY, 'Las stars crecieron de a poco', 'Las stars crecieron de a poco, como es normal.')
DATOS_NOTAS = ([('calendar_today', 'Creado', 'enero de 2025'), ('person', 'Cuenta del autor', '3 años'), ('star', 'Stars', '87')],
               CHART_SLOW, 'Las stars crecieron de a poco', 'Las stars crecieron de a poco, como es normal.')
DATOS_EDITOR = ([('calendar_today', 'Creado', 'septiembre de 2015'), ('verified', 'Organización', 'verificada'), ('star', 'Stars', '168k')],
                CHART_STEADY, 'Las stars crecieron parejo durante años', 'Las stars crecieron parejo durante años.')
DATOS_COPIA = ([('calendar_today', 'Creado', 'hace 9 días'), ('person', 'Cuenta del autor', '12 días'), ('star', 'Stars', '1.4k')],
               CHART_UP, 'Las stars subieron de golpe en un día', 'Las stars subieron de golpe en un día.')

# ---------------------------------------------------------------- page assembly helpers
def result_page(device, *, repo, verdict_args, left, aside, mobile_order=None, title='', extra_css='', header_form=True, before_verdict=None):
    rep = gh(device, repo)
    ver = verdict(device, *verdict_args)
    top = [rep] + ([before_verdict] if before_verdict else []) + [ver]
    if device == 'escritorio':
        cols = two_cols(left, aside)
        parts = top + [cols]
    else:
        parts = top + (mobile_order if mobile_order is not None else left + aside)
    body = '\n'.join(p[0] for p in parts)
    H = int(total(device, [p[1] for p in parts]) * 1.04 + 40)
    H = (H + 19) // 20 * 20
    return page(device, title, body, H, extra_css, header_form), H

def btn_primary(text, icon='arrow_forward', color='{{ink}}'):
    return (f'<button type="button" style="align-self: flex-start; margin-top: 8px; min-height: 44px; padding: 0 20px; border-radius: 999px; border: 0; background: {color}; color: #FFFFFF; font: inherit; font-weight: 700; display: inline-flex; align-items: center; gap: 8px">'
            f'<span class="ms" style="font-size: 20px">{icon}</span>{text}</button>', 52)

# ---------------------------------------------------------------- 1. Analizando
def analizando(device):
    D = device == 'escritorio'
    kf = '\n'.join(EYE['kf'])
    eye = EYE['svg'].replace('width="166" height="111"', 'width="120" height="80"' if D else 'width="96" height="64"', 1)
    eye = eye.replace('aria-label="El ojo de Ojito se dibuja trazo por trazo y cambia de gesto: guiña, levanta la ceja, mira de reojo"',
                      'aria-label="El ojo de Ojito se dibuja mientras revisamos el repo"', 1)
    h1s = 'margin: 0; font-family: {{fDisplay}}; font-stretch: {{dStretch}}; line-height: 1.05; font-weight: 800; letter-spacing: -0.5px; color: {{ink}}'
    title, sub = 'Le estamos echando un ojito', 'Revisamos el repo sin bajarlo ni ejecutarlo. Tarda unos segundos; podés quedarte en esta página.'
    if D:
        ver = (f'<section aria-labelledby="veredicto" aria-live="polite" style="display: flex; align-items: center; gap: 28px; padding: 8px 0">{eye}'
               f'<div style="flex: 1; display: flex; flex-direction: column; gap: 10px"><h1 id="veredicto" style="{h1s}; font-size: 54px">{nb(title)}</h1>'
               f'<p style="margin: 0; font-size: 20px; line-height: 1.5; max-width: 640px">{nb(sub)}</p></div></section>')
        vh = 16 + max(80, th(title, 980, 54, 1.05, 'Bitter', 800) + 10 + th(sub, 640, 20, 1.5))
    else:
        ver = (f'<section aria-labelledby="veredicto" aria-live="polite" style="display: flex; flex-direction: column; gap: 14px">{eye}'
               f'<h1 id="veredicto" style="{h1s}; font-size: 36px">{nb(title)}</h1><p style="margin: 0; font-size: 18px; line-height: 1.5">{nb(sub)}</p></section>')
        vh = 64 + 14 + th(title, 358, 36, 1.05, 'Bitter', 800) + 14 + th(sub, 358, 18, 1.5)
    st = [('ok', 'Listo')] * 3 + [('now', 'Revisando')] + [('wait', 'En espera')] * 5
    chk = checks(device, st, 'Lo que estamos revisando', 0.4, None)
    hold_t = 'El veredicto y qué hacer aparecen acá cuando terminemos.'
    hold = (f'<section style="border: 2px dashed {{{{line}}}}; border-radius: 22px; padding: 26px; display: flex; flex-direction: column; gap: 10px">'
            f'<h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 24px; font-weight: 800; color: {{{{muted}}}}">Qué hacer ahora</h2>'
            f'<p style="margin: 0; font-size: 17px; line-height: 1.45; color: {{{{muted}}}}">{nb(hold_t)}</p></section>', 52 + 29 + 10 + th(hold_t, 300, 17, 1.45))
    tip = box(device, 'lightbulb', 'Mientras esperás', 'No hace falta bajar nada ni darnos acceso a tu cuenta. Miramos lo mismo que cualquiera puede ver en GitHub.', 'hi')
    rep = gh(device, FOTOS)
    if D:
        cols = two_cols([chk], [hold, tip if False else box('celular', 'lightbulb', 'Mientras esperás', 'No hace falta bajar nada ni darnos acceso a tu cuenta.', 'hi')])
        parts = [rep, (ver, vh), cols]
    else:
        parts = [rep, (ver, vh), chk, tip]
    body = '\n'.join(p[0] for p in parts)
    H = (int(total(device, [p[1] for p in parts]) * 1.04 + 40) + 19) // 20 * 20
    return page(device, 'Ojito · Analizando', body, H, kf + '\n'), H

# ---------------------------------------------------------------- 2. Error
def error(device):
    D = device == 'escritorio'
    svg, t = mark('error', 96 if D else 72, 'No pudimos analizar')
    title = 'No pudimos revisar este enlace'
    sub = 'Ojito solo revisa repos públicos de GitHub. Este enlace no lleva a uno.'
    h1s = 'margin: 0; font-family: {{fDisplay}}; font-stretch: {{dStretch}}; line-height: 1.05; font-weight: 800; letter-spacing: -0.5px; color: {{ink}}'
    w = 736 if D else 358
    form = (f'<form style="display: flex; flex-direction: column; gap: 8px; max-width: {w}px">'
            f'<label for="u2" style="font-size: 16px; font-weight: 700">Enlace del repo</label>'
            f'<div style="display: flex; gap: 8px; {"" if D else "flex-direction: column; "}">'
            f'<input id="u2" type="text" value="gitlab.com/usuario/repo-de-ejemplo" aria-invalid="true" aria-describedby="u2e" style="flex: 1; height: 52px; box-sizing: border-box; padding: 0 18px; border-radius: 999px; border: 2px solid {{{{red}}}}; background: {{{{surface}}}}; color: {{{{ink}}}}; font: inherit; font-size: 17px">'
            f'<button type="button" style="height: 52px; padding: 0 24px; border-radius: 999px; border: 0; background: {{{{ink}}}}; color: {{{{bg}}}}; font: inherit; font-size: 17px; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; gap: 8px">Revisar<span class="ms" style="font-size: 22px">arrow_forward</span></button></div>'
            f'<p id="u2e" style="margin: 0; display: flex; gap: 8px; align-items: flex-start; font-size: 16px; line-height: 1.45; color: {{{{red}}}}"><span class="ms f" style="font-size: 20px">error</span>Es un enlace de GitLab. Pegá uno que empiece con github.com.</p></form>')
    fh = 24 + 8 + (52 if D else 112) + 8 + th('Es un enlace de GitLab. Pegá uno que empiece con github.com.', w - 28, 16, 1.45)
    if D:
        ver = (f'<section aria-labelledby="veredicto" style="display: flex; align-items: flex-start; gap: 28px; padding: 8px 0">{svg}'
               f'<div style="flex: 1; display: flex; flex-direction: column; gap: 14px"><h1 id="veredicto" style="{h1s}; font-size: 54px">{nb(title)}</h1>'
               f'<p style="margin: 0; font-size: 20px; line-height: 1.5; max-width: 640px">{nb(sub)}</p>{form}</div></section>')
        vh = 16 + th(title, 980, 54, 1.05, 'Bitter', 800) + 14 + th(sub, 640, 20, 1.5) + 14 + fh
    else:
        ver = (f'<section aria-labelledby="veredicto" style="display: flex; flex-direction: column; gap: 14px"><div style="display: flex; align-items: center; gap: 16px">{svg}'
               f'<h1 id="veredicto" style="{h1s}; font-size: 36px">{nb(title)}</h1></div><p style="margin: 0; font-size: 18px; line-height: 1.5">{nb(sub)}</p>{form}</section>')
        vh = max(72, lines(title, 270, 36, 'Bitter', 800) * 38) + 14 + th(sub, 358, 18, 1.5) + 14 + fh
    ej_t = 'github.com/nombre-de-la-cuenta/nombre-del-repo'
    ejemplo = (f'<section style="background: {{{{surface}}}}; border: 1px solid {{{{line}}}}; border-radius: 18px; padding: {"22px 24px" if D else "18px"}; display: flex; flex-direction: column; gap: 10px">'
               f'<h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 20px; font-weight: 800">Así se ve un enlace que funciona</h2>'
               f'<p style="margin: 0; font-size: 17px; line-height: 1.5; overflow-wrap: anywhere"><span style="background: {{{{hiTint}}}}; padding: 2px 6px; border-radius: 6px">github.com</span>/nombre-de-la-cuenta/nombre-del-repo</p>'
               f'<p style="margin: 0; font-size: 16px; line-height: 1.5; color: {{{{muted}}}}">{nb("Lo encontrás arriba de todo en la página del repo, en la barra del navegador.")}</p>'
               f'<button type="button" style="align-self: flex-start; min-height: 44px; padding: 0 18px; border-radius: 999px; border: 2px solid {{{{ink}}}}; background: transparent; color: {{{{ink}}}}; font: inherit; font-weight: 700; display: inline-flex; align-items: center; gap: 8px">Probar con un ejemplo<span class="ms" style="font-size: 20px">arrow_forward</span></button></section>',
               (44 if D else 36) + 2 + 25 + 10 + th(ej_t, w - 48, 17, 1.5) + 10 + th('Lo encontrás arriba de todo en la página del repo, en la barra del navegador.', w - 48, 16, 1.5) + 10 + 44)
    otros = box(device, 'cloud_off', 'Si el enlace está bien', 'Puede que GitHub no esté respondiendo o que el repo sea privado. Esperá unos minutos y probá de nuevo.')
    parts = [(ver, vh), ejemplo, otros]
    body = '\n'.join(p[0] for p in parts)
    if D:
        body = f'<div style="max-width: 980px; display: flex; flex-direction: column; gap: 32px">{body}</div>'
        hsum = sum(p[1] for p in parts) + 32 * 2
        H = HEAD_H[device] + PADV[device] + FOOT_H[device] + hsum
    else:
        H = total(device, [p[1] for p in parts])
    H = (int(H * 1.04 + 40) + 19) // 20 * 20
    return page(device, 'Ojito · No pudimos analizar', body, H, header_form=False), H

# ---------------------------------------------------------------- 3. Hay dudas
def hay_dudas(device):
    D = device == 'escritorio'
    sig = signal(device, 'Leve', 'history', 'Muchos cambios que solo tocan un archivo',
                 'En la última semana hubo 40 cambios seguidos sobre el mismo archivo. A veces es alguien probando, y a veces es una forma de esconder un cambio entre muchos.')
    hdr = h2('Qué encontramos', device)
    inf = info(device)
    left = [inf, hdr, sig, tech(), review(device)]
    aside = [todo(TODO_DUDA), ran(False), data(*DATOS_NOTAS, device=device), share()]
    mob = [inf, hdr, sig, todo(TODO_DUDA), ran(False), data(*DATOS_NOTAS, device=device), share(), tech(), review(device)]
    return result_page(device, repo=NOTAS, verdict_args=('duda', 'Hay dudas, revisalo antes', '{{ochre}}', 'Encontramos 1 señal leve. Mirala antes de bajarlo.', [(1, 'leve', '{{ochre}}')], 'Hay dudas'),
                       left=left, aside=aside, mobile_order=mob, title='Ojito · Hay dudas')

# ---------------------------------------------------------------- 4. Sin señales
def sin_senales(device):
    hdr = h2('Qué revisamos', device)
    chk = checks(device, None, 'Las 9 revisiones', 3.0)
    inf = info(device, 'El auditor es una ayuda para decidir, no una garantía. Si algo cambia en el repo, el resultado también puede cambiar.')
    no = box(device, 'do_not_disturb_on', 'Lo que no hacemos', 'No bajamos ni ejecutamos el código, y no abrimos los archivos para ver si funcionan. Por eso no podemos asegurar que sea seguro.')
    left = [inf, chk, no, review(device)]
    aside = [todo(TODO_SIN), data(*DATOS_TRANQUI, device=device), share()]
    mob = [inf, todo(TODO_SIN), chk, no, data(*DATOS_TRANQUI, device=device), share(), review(device)]
    return result_page(device, repo=FOTOS, verdict_args=('sin', 'No encontramos señales de riesgo', '{{ink}}', 'El auditor es una ayuda para decidir, no una garantía.', [], 'Sin señales de riesgo'),
                       left=left, aside=aside, mobile_order=mob, title='Ojito · Sin señales')

# ---------------------------------------------------------------- 5. Oficial
def oficial(device):
    why = box(device, 'verified', 'Por qué decimos que es seguro',
              'Es de la cuenta verificada de la organización que hace este editor, y no encontramos señales graves en lo que revisamos.', 'plain')
    ojo = box(device, 'badge', 'Ojo con los nombres parecidos',
              'Hay copias que usan un nombre casi igual, con un cero en lugar de una o, o un guion de más. Fijate que la cuenta sea exactamente editor-abierto.', 'hi')
    chk = checks(device, None, 'Las 9 revisiones', 3.0)
    left = [why, ojo, chk, review(device)]
    aside = [todo(TODO_OFICIAL), data(*DATOS_EDITOR, device=device), share()]
    mob = [why, ojo, todo(TODO_OFICIAL), chk, data(*DATOS_EDITOR, device=device), share(), review(device)]
    return result_page(device, repo=EDITOR, verdict_args=('oficial', 'Es seguro: es el repo oficial', '{{ink}}', 'Es de la cuenta verificada de la organización que lo publica.', [], 'Es el repo oficial'),
                       left=left, aside=aside, mobile_order=mob, title='Ojito · Repo oficial')

# ---------------------------------------------------------------- 6. Oficial con alerta
def oficial_alerta(device):
    why = box(device, 'gpp_maybe', 'Por qué no decimos que es seguro',
              'La cuenta es la oficial, pero hoy apareció un archivo que ejecuta un script cuando abrís el repo con un asistente de IA. Puede ser un cambio legítimo o un ataque a la organización.', 'ochre')
    hdr = h2('Qué encontramos', '' if device == 'celular' else device) if device == 'escritorio' else h2('Qué encontramos', device)
    sig = signal(device, 'Grave', 'smart_toy', 'Un archivo nuevo ejecuta un script al abrir el repo con un asistente de IA',
                 'El archivo .ai-config.json se agregó hace 6 horas y le pide al asistente que corra un script que baja otro programa de internet.')
    left = [why, hdr, sig, tech(), review(device)]
    aside = [todo(TODO_ALERTA), ran(True), data(*DATOS_EDITOR, device=device), share()]
    mob = [why, hdr, sig, todo(TODO_ALERTA), ran(True), data(*DATOS_EDITOR, device=device), share(), tech(), review(device)]
    return result_page(device, repo=EDITOR_ALERTA, verdict_args=('alerta', 'Es la cuenta oficial, pero encontramos algo raro', '{{ochre}}',
                                                                 'Los repos oficiales también pueden ser atacados. Revisá la señal antes de bajarlo.', [(1, 'grave', '{{red}}')], 'Oficial con una alerta'),
                       left=left, aside=aside, mobile_order=mob, title='Ojito · Oficial con alerta')

# ---------------------------------------------------------------- 7. Parecido (copia)
def comparar(device):
    D = device == 'escritorio'
    def side(label, owner, note, good):
        col = '{{ink}}' if good else '{{red}}'
        hl = 'usuario<span style="background: {{hiTint}}; color: {{red}}; padding: 0 2px; border-radius: 4px">0</span>ficial' if not good else 'usuario-oficial'
        return (f'<div style="flex: 1; min-width: 0; border: 1px solid {{{{line}}}}; border-radius: 14px; padding: 16px; display: flex; flex-direction: column; gap: 6px; background: {"{{bg}}" if good else "{{surface}}"}">'
                f'<span style="font-size: 14px; font-weight: 700; color: {col}; display: flex; align-items: center; gap: 6px"><span class="ms f" style="font-size: 18px">{"verified" if good else "error"}</span>{label}</span>'
                f'<span class="gh" style="font-size: 17px; color: #0969da; overflow-wrap: anywhere">{hl}/<strong style="font-weight: 600">repo-de-ejemplo</strong></span>'
                f'<span style="font-size: 15px; color: {{{{muted}}}}">{note}</span></div>')
    pair = side('El original', 'usuario-oficial', '48k stars · cuenta de 2016', True) + side('Este repo', 'usuario0ficial', '1.4k stars · cuenta de hace 12 días', False)
    html = (f'<section style="background: {{{{surface}}}}; border: 2px solid {{{{red}}}}; border-radius: 22px; padding: {"24px" if D else "18px"}; display: flex; flex-direction: column; gap: 14px">'
            f'<h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-stretch: {{{{dStretch}}}}; font-size: 24px; font-weight: 800">¿Buscabas el original?</h2>'
            f'<p style="margin: 0; font-size: 17px; line-height: 1.5; color: {{{{muted}}}}">{nb("Los nombres se ven iguales, pero en este repo la o es un cero.")}</p>'
            f'<div style="display: flex; gap: 12px; {"" if D else "flex-direction: column"}">{pair}</div>'
            f'<button type="button" style="align-self: flex-start; min-height: 44px; padding: 0 20px; border-radius: 999px; border: 0; background: {{{{ink}}}}; color: {{{{bg}}}}; font: inherit; font-weight: 700; display: inline-flex; align-items: center; gap: 8px"><span class="ms" style="font-size: 20px">search</span>Analizar el original</button></section>')
    h = (52 if D else 40) + 30 + 14 + 26 * (1 if D else 2) + 14 + (100 if D else 212) + 14 + 44
    return html, h

def parecido(device):
    cmp_ = comparar(device)
    hdr = h2('Qué encontramos', device)
    s1 = signal(device, 'Grave', 'content_copy', 'El nombre es casi igual al de un repo muy conocido',
                'usuario0ficial imita a usuario-oficial, que tiene 48 mil stars. La cuenta se creó hace 12 días.')
    s2 = signal(device, 'Grave', 'folder_zip', 'Lo que hay para bajar es un ejecutable',
                'El repo original se instala desde el código. Este ofrece un .zip con un programa para Windows que no está en el original.')
    left = [cmp_, hdr, s1, s2, tech(), review(device)]
    aside = [todo(TODO_COPIA), ran(True), data(*DATOS_COPIA, device=device), share()]
    mob = [cmp_, hdr, s1, s2, todo(TODO_COPIA), ran(True), data(*DATOS_COPIA, device=device), share(), tech(), review(device)]
    return result_page(device, repo=COPIA, verdict_args=('parecido', 'No conviene bajarlo: parece una copia', '{{red}}', 'El nombre imita a un repo muy conocido y la cuenta es otra.', [(2, 'graves', '{{red}}')], 'Parece una copia'),
                       left=left, aside=aside, mobile_order=mob, title='Ojito · Parece una copia')

# ---------------------------------------------------------------- 8. Guardado (revisando cambios)
def guardado(device):
    D = device == 'escritorio'
    a_t, b_t = 'Este resultado es del 2 de diciembre. Estamos viendo si el repo cambió desde entonces.', 'El repo cambió desde el 2 de diciembre. Ya tenemos el resultado nuevo.'
    ring = MARKS['no'][0][1]
    ring = re.sub(r'stroke="[^"]*"', 'stroke="{{ink}}"', ring, 1).replace('stroke-width="4.5"', 'stroke-width="7"')
    spin = f'<svg width="26" height="26" viewBox="0 0 80 80" aria-hidden="true" style="flex: none; overflow: visible"><path class="loopring" {ring}></path></svg>'
    w = (1136 if D else 358) - 48 - 40
    banner = (f'<section aria-live="polite" style="display: grid; background: {{{{hiTint}}}}; border-radius: 18px; padding: {"18px 24px" if D else "16px 18px"}">'
              f'<div class="swapA" style="grid-area: 1 / 1; display: flex; align-items: center; gap: 14px">{spin}<p style="margin: 0; font-size: 17px; line-height: 1.45">{nb(a_t)}</p></div>'
              f'<div class="swapB" style="grid-area: 1 / 1; display: flex; align-items: center; gap: 14px; {"" if D else "flex-wrap: wrap; "}"><span class="ms f" style="font-size: 26px; color: {{{{hiInk}}}}">update</span>'
              f'<p style="margin: 0; flex: 1; min-width: 200px; font-size: 17px; line-height: 1.45; font-weight: 700">{nb(b_t)}</p>'
              f'<button type="button" style="min-height: 44px; padding: 0 20px; border-radius: 999px; border: 0; background: {{{{ink}}}}; color: {{{{bg}}}}; font: inherit; font-weight: 700; display: inline-flex; align-items: center; gap: 8px">Ver el resultado nuevo<span class="ms" style="font-size: 20px">arrow_forward</span></button></div></section>')
    bh = (36 if D else 32) + (max(th(a_t, w, 17, 1.45), 44) if D else th(b_t, 290, 17, 1.45) + 12 + 44)
    chk = checks(device, None, 'Las 9 revisiones', 3.0)
    inf = info(device, 'Guardamos los resultados para no repetir la revisión cada vez. Si el repo cambia, lo volvemos a revisar.')
    left = [inf, chk, review(device)]
    aside = [todo(TODO_SIN), data(*DATOS_TRANQUI, device=device), share()]
    mob = [inf, todo(TODO_SIN), chk, data(*DATOS_TRANQUI, device=device), share(), review(device)]
    return result_page(device, repo=dict(FOTOS, label='Repo que revisamos el 2 de diciembre'), before_verdict=(banner, bh),
                       verdict_args=('sin', 'No encontramos señales de riesgo', '{{ink}}', 'El auditor es una ayuda para decidir, no una garantía.', [], 'Sin señales de riesgo'),
                       left=left, aside=aside, mobile_order=mob, title='Ojito · Resultado guardado')

# ---------------------------------------------------------------- 9. Parcial
def parcial(device):
    D = device == 'escritorio'
    st = [('ok', 'Sin señales'), ('fail', 'No se pudo revisar')] + [('ok', 'Sin señales')] * 7
    falta = box(device, 'hourglass_empty', 'Lo que falta revisar',
                'No pudimos revisar los archivos de Releases porque GitHub no respondió a tiempo. Es justo donde suelen estar los instaladores, así que conviene completarlo.', 'ochre',
                extra=btn_primary('Volver a analizar', 'refresh')[0], extra_h=60)
    chk = checks(device, st, 'Las 9 revisiones', 3.0)
    left = [falta, chk, review(device)]
    aside = [todo(TODO_PARCIAL), data(*DATOS_TRANQUI, device=device), share()]
    mob = [falta, todo(TODO_PARCIAL), chk, data(*DATOS_TRANQUI, device=device), share(), review(device)]
    return result_page(device, repo=FOTOS, verdict_args=('parcial', 'No pudimos revisar todo', '{{ink}}', 'En lo que revisamos no hay señales de riesgo, pero falta una parte.', [], 'Revisión incompleta'),
                       left=left, aside=aside, mobile_order=mob, title='Ojito · Revisión incompleta')

SCREENS = [('Analizando', analizando), ('Error', error), ('Hay-dudas', hay_dudas), ('Sin-senales', sin_senales), ('Oficial', oficial),
           ('Oficial-con-alerta', oficial_alerta), ('Parece-copia', parecido), ('Guardado', guardado), ('Parcial', parcial)]

if __name__ == '__main__':
    out = {}
    for name, fn in SCREENS:
        for dev in ('escritorio', 'celular'):
            html, H = fn(dev)
            fn_ = f'{name}-{dev}.dc.html'
            open(os.path.join(OUT, fn_), 'w').write(html)
            out[fn_] = H
    json.dump(out, open(os.path.join(HERE, 'heights.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))
