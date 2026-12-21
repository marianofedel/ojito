# Vuelta de GitHub: mismo diseño que el resultado buscado desde Inicio (Sin señales), con la cuenta puesta,
# el aviso de consultas arriba y la nota de que no se guarda abajo.
import re
import correcciones as C

def bloque(s, start_pat):
    m = re.search(start_pat, s)
    if not m: return None
    return s[m.start():C.matching(s, m.start(), 'div')]

def vuelta():
    for v in ('escritorio', 'celular'):
        cel = v == 'celular'
        old = C.rd(f'Github-vuelta-{v}.dc.html')
        base = C.rd(f'Sin-senales-{v}.dc.html')
        aviso = bloque(old, r'<div role="status"[^>]*>')
        nota = re.search(r'<p[^>]*>Lo revisamos con tu cuenta de GitHub[^<]*</p>', old).group(0)
        s = base
        hm = re.search(r'<header.*?</header>', s, re.S)
        s = s[:hm.start()] + C.header(cel, True, True) + s[hm.end():]
        mm = re.search(r'<main[^>]*>', s)
        aviso = aviso.replace('<div role="status"', '<div role="status" data-vuelta="1"', 1)
        s = s[:mm.end()] + '\n' + aviso + '\n' + s[mm.end():]
        nota = re.sub(r'<p( style="[^"]*")?', '<p style="margin: 0; font-size: 15px; line-height: 1.5; color: {{muted}}; text-align: center"', nota, count=1)
        i = s.rfind('</main>')
        s = s[:i] + nota + '\n' + s[i:]
        C.wr(f'Github-vuelta-{v}.dc.html', s)
        assert 'Te quedan' in s and 'Tu GitHub' in s or 'Con tu GitHub' in s, v
