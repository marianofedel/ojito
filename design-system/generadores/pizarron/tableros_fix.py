# Correcciones de tableros de marca y sistema (21/12)
import re
import correcciones as C

def marca01(s):
    return s.replace('<div style="font-size: 16px; color: {{muted}}">Mariano Fedel · marianofedel.com.ar</div>',
                     '<div style="margin-top: 48px; padding-top: 20px; border-top: 1px solid {{line}}; align-self: center; text-align: center; font-size: 16px; line-height: 1.5; color: {{muted}}">Diseño de <strong style="color: {{ink}}">Mariano Fedel</strong><br><a href="#" style="color: {{ink}}">marianofedel.com.ar</a></div>')

def marca05(s):
    # el garabato de cada tiza no se sale de la tarjeta en celular
    return s.replace('<svg width="178" height="53" viewBox="0 0 216 64" aria-hidden="true" style="overflow: visible">',
                     '<svg width="178" height="53" viewBox="0 0 216 64" aria-hidden="true" style="display: block; width: 100%; max-width: 178px; height: auto">')

def marca07(s):
    s = s.replace('<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px 12px">',
                  '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 24px 16px">')
    s = s.replace('<div style="grid-column: span 3; display: flex; flex-direction: column; align-items: center; gap: 10px"><div style="min-height: 96px; display: flex; align-items: center; justify-content: center; gap: 24px">',
                  '<div style="grid-column: 1 / -1; display: flex; flex-direction: column; align-items: center; gap: 10px"><div style="min-height: 96px; display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 16px 24px">')
    s = s.replace('<div style="grid-column: span 1; display: flex; flex-direction: column; align-items: center; gap: 10px">',
                  '<div style="min-width: 0; display: flex; flex-direction: column; align-items: center; gap: 10px">')
    for lab in ('Rodear lo importante: el círculo se estira con el texto', 'Subrayar', 'Tildar lo que está bien', 'Señalar'):
        s = s.replace(f'<span style="font-size: 16px; color: {{{{muted}}}}">{lab}</span>',
                      f'<span style="display: block; max-width: 100%; text-align: center; font-size: 16px; line-height: 1.4; color: {{{{muted}}}}">{lab}</span>')
    return s

def marca08(s):
    arts = list(re.finditer(r'<article.*?</article>', s, re.S))
    rep = {2: 'leaf', 3: 'sky'}
    out, pos = [], 0
    for i, m in enumerate(arts):
        out.append(s[pos:m.start()]); a = m.group(0)
        if i in rep:
            a = re.sub(r'(<svg.*?</svg>)', lambda x: x.group(1).replace('{{ink}}', '{{' + rep[i] + '}}'), a, count=1, flags=re.S)
        out.append(a); pos = m.end()
    out.append(s[pos:]); s = ''.join(out)
    s = s.replace('El tilde de “bien” en tiza blanca.', 'El tilde de “bien” en tiza verde.')
    s = s.replace('Tilde dentro de un sello de dos', 'Tilde en tiza celeste dentro de un sello de dos')
    s = s.replace('>No encontramos señales<', '>Sin señales de riesgo<')
    return s

TAB = ('<div class="ghx" style="width: 520px; max-width: 100%; border-radius: 12px; overflow: hidden; border: 1px solid {{line}}; font-family: system-ui, sans-serif; font-size: 13px">'
       '<div style="background: BAR; padding: 8px 8px 0; display: flex; gap: 4px; align-items: flex-end">'
       '<div style="width: 220px; height: 34px; background: TAB; border-radius: 10px 10px 0 0; display: flex; align-items: center; gap: 8px; padding: 0 12px; box-sizing: border-box; color: TXT; white-space: nowrap; overflow: hidden">EYE<span style="overflow: hidden; text-overflow: ellipsis">Ojito · Antes de bajar un repo</span></div>'
       '<div style="width: 150px; height: 30px; border-radius: 10px 10px 0 0; display: flex; align-items: center; gap: 8px; padding: 0 12px; box-sizing: border-box; color: DIM; white-space: nowrap; overflow: hidden"><span class="ms" style="font-size: 16px; filter: none">public</span>Otra pestaña</div></div>'
       '<div style="background: TAB; padding: 8px 12px; display: flex; align-items: center; gap: 8px; color: DIM"><span class="ms" style="font-size: 16px; filter: none">lock</span><span style="flex: 1; height: 26px; border-radius: 999px; background: ADDR; color: TXT; display: flex; align-items: center; padding: 0 12px">ojito.marianofedel.com.ar</span></div></div>')

def marca09(s):
    s = s.replace('width: 1280px; height: 2360px', 'width: 1280px; height: 2480px', 1)
    for bar, tab, txt, dim, addr, cap in (('#DEE1E6', '#FFFFFF', '#1F1F1F', '#5F6368', '#F1F3F4', 'Navegador claro'), ('#202124', '#35363A', '#E8EAED', '#9AA0A6', '#202124', 'Navegador oscuro')):
        m = re.search(r'<div class="ghx" style="width: 520px; background: ' + bar + r'.*?</div></div>', s, re.S)
        if not m: continue
        eye = re.search(r'<svg width="16".*?</svg>', m.group(0), re.S).group(0)
        new = TAB.replace('BAR', bar).replace('TAB', tab).replace('TXT', txt).replace('DIM', dim).replace('ADDR', addr).replace('EYE', eye)
        s = s[:m.start()] + new + s[m.end():]
    s = s.replace('Navegador claro: ojo verde pizarrón.', 'Así se ve la pestaña en un navegador claro: el ojo va en verde pizarrón, al lado del nombre del sitio.')
    s = s.replace('Navegador oscuro: el mismo dibujo pasa a tiza blanca. Lo resuelve el SVG solo.', 'En un navegador oscuro el mismo ojo pasa a tiza blanca. Lo cambia el archivo solo, sin hacer nada.')
    # tamaños chicos en una sola fila, también en celular
    s = s.replace('<div style="display: flex; gap: 24px; align-items: flex-end; flex-wrap: wrap"><div style="display: flex; flex-direction: column; gap: 10px; width: 88px;">',
                  '<div style="display: flex; gap: 12px; align-items: flex-end; flex-wrap: nowrap"><div style="display: flex; flex-direction: column; gap: 10px; width: 76px;">')
    s = s.replace('<div style="display: flex; flex-direction: column; gap: 10px; width: 88px;">', '<div style="display: flex; flex-direction: column; gap: 10px; width: 76px;">')
    return s

def sistema05(s):
    return s.replace('<table><thead>', '<div style="overflow-x: auto"><table style="min-width: 1080px"><thead>', 1).replace('</tbody></table></section>', '</tbody></table></div></section>', 1)

S08 = [('Margen 48 a los lados, relleno 12 y 24, radio 0 0 24 24, logo de 30', 'Margen 48 a los lados, relleno 10 y 24, radio 0 0 24 24. Tres partes: menú, ojo animado de 66 al centro, buscador y GitHub'),
       ('Margen 8, relleno 8 y 8, radio 0 0 16 16, logo de 26', 'Margen 8, relleno 8, radio 0 0 16 16. Menú y lupa, ojo animado de 54 al centro, GitHub'),
       ('El logo y el texto quedan alineados a 72, igual que main', 'El menú y los botones quedan alineados a 72, igual que main'),
       ('Dos enlaces en píldora y buscador de 44', 'Dos enlaces en píldora a la izquierda; a la derecha, buscador de 44 con la lupa sola'),
       ('Botón de 44 que abre una hoja con el menú y el buscador', 'Menú hamburguesa de 44 a la izquierda y, en los resultados, la lupa al lado'),
       ('Al final, botón de 44 con borde gris de 1,5 y texto 14', 'Al final, botón de 44 con el logo de GitHub: Entrar con GitHub'),
       ('Antes de Otro o del menú, sin ícono, relleno 12', 'A la derecha, logo de GitHub y Entrar'),
       ('Igual que el encabezado, radio 24 24 0 0; texto 14', 'Centrado en tres líneas: el ojo chico, el © con el portfolio y los enlaces Cómo funciona, Términos y Privacidad; texto 14'),
       ('Igual, con los enlaces en dos líneas', 'Igual, centrado'),
       ('Relleno 40 arriba, 72 a los lados, 64 abajo; secciones cada 40', 'Relleno 40 arriba, 72 a los lados, 40 abajo; secciones cada 40'),
       ('Relleno 24, 16 y 40; secciones cada 32', 'Relleno 24, 16 y 24; secciones cada 32'),
       ('Está en todas las pantallas, al final del encabezado. Sin la cuenta puesta es un botón con borde gris.', 'Está en todas las pantallas, a la derecha del encabezado, con el logo de GitHub. Sin la cuenta puesta es un botón con borde gris.'),
       ('Escritorio, sin la cuenta: Usar mi GitHub, con el ícono de entrar.', 'Escritorio, sin la cuenta: Entrar con GitHub.'),
       ('Celular, sin la cuenta: el botón va sin ícono para que entre junto a Otro.', 'Celular, sin la cuenta: logo de GitHub y Entrar.')]
def sistema08(s):
    for a, b in S08:
        if a in s: s = s.replace(a, b)
        else: print('S08 falta:', a[:40])
    hs = list(re.finditer(r'<header.*?</header>', s, re.S))
    specs = [(False, False, False), (False, False, True), (True, True, False), (True, True, True)]
    for m, sp in reversed(list(zip(hs, specs))):
        s = s[:m.start()] + C.header(*sp) + s[m.end():]
    if '@keyframes ojk' not in s:
        s = s.replace('</helmet>', C.KEYFR + '\n' + C.EYE_CSS + '\n</helmet>', 1)
    return s

FIX = {'Marca-01-portada.dc.html': marca01, 'Marca-05-paleta.dc.html': marca05, 'Marca-07-iconos-y-gestos.dc.html': marca07,
       'Marca-08-marcas.dc.html': marca08, 'Marca-09-iconos-del-sitio.dc.html': marca09, 'Sistema-05-botones.dc.html': sistema05,
       'Sistema-08-pagina.dc.html': sistema08}
def tableros(f, s):
    fn = FIX.get(f)
    return fn(s) if fn else s
