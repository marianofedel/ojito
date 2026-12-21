# Sistema 12 · Dependencias: la señal de OSV.dev y el aviso para cuando no responde.
import re
C = '/home/user/canvas/project'
s = open(f'{C}/Sistema-11-avisos.dc.html').read()
pre = s[:s.find('<div style="width: 1280px; height: 3000px')].replace('<title>Sistema 11 · Avisos</title>', '<title>Sistema 12 · Dependencias</title>')
post = s[s.find('</x-dc>'):].replace('"height": 3000', '"height": 1640')

def sec(title, note, inner):
    n = f'<p style="margin: 0; font-size: 16px; line-height: 1.5; color: {{{{muted}}}}; max-width: 820px">{note}</p>' if note else ''
    return (f'<section style="display: flex; flex-direction: column; gap: 20px"><div style="display: flex; flex-direction: column; gap: 8px">'
            f'<h2 style="margin: 0; font-family: {{{{fDisplay}}}}; font-size: 28px; line-height: 1.2; font-weight: 800">{title}</h2>{n}</div>{inner}</section>')

VAR = lambda t: f'<span style="padding: 0 6px; border-radius: 6px; background: {{{{wash}}}}; white-space: nowrap">{t}</span>'

card = ('<article style="max-width: 760px; background: {{surface}}; border: 1px solid {{line}}; border-radius: 16px; padding: 22px 24px; display: flex; gap: 18px; align-items: flex-start">'
        '<span style="flex: none; width: 44px; height: 44px; border-radius: 12px; background: {{bg}}; color: {{red}}; display: inline-flex; align-items: center; justify-content: center"><span class="ms" style="font-size: 24px">package_2</span></span>'
        '<div style="flex: 1; display: flex; flex-direction: column; align-items: flex-start; gap: 8px">'
        '<span style="display: inline-flex; align-items: center; gap: 4px; padding: 3px 10px 3px 7px; border-radius: 999px; background: {{redTint}}; color: {{red}}; font-size: 13px; font-weight: 700"><span class="ms f" style="font-size: 16px">error</span>Grave</span>'
        '<h3 style="margin: 0; font-family: {{fDisplay}}; font-size: 22px; line-height: 1.2; font-weight: 800">Usa un paquete marcado como malware</h3>'
        '<p style="margin: 0; font-size: 18px; line-height: 1.5; color: {{muted}}">El archivo package.json pide un paquete que OSV.dev marca como malware.</p>'
        '<button type="button" style="margin-top: 6px; min-height: 44px; padding: 0 20px; border-radius: 999px; border: 2px solid {{ink}}; background: transparent; color: {{ink}}; font: inherit; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; gap: 8px">Ver dónde está<span class="ms" style="font-size: 20px">arrow_forward</span></button>'
        '</div></article>')

def row(label, text):
    return (f'<div style="display: flex; flex-direction: column; gap: 6px; padding: 18px 0; border-top: 1px solid {{{{line}}}}">'
            f'<span style="font-size: 14px; font-weight: 700; color: {{{{muted}}}}">{label}</span>'
            f'<p style="margin: 0; font-size: 18px; line-height: 1.55">{text}</p></div>')

detalle = ('<div style="max-width: 760px; background: {{surface}}; border: 1px solid {{line}}; border-radius: 16px; padding: 6px 28px 10px">'
           + row('Qué vimos', f'El archivo package.json pide el paquete {VAR("nombre")} (versión {VAR("versión")}), que OSV.dev, la base pública de problemas de seguridad de paquetes, marca como malware ({VAR("código")}).').replace('border-top: 1px solid {{line}}', 'border-top: 0', 1)
           + row('Por qué importa', 'Al instalar el repo, ese paquete se baja y se ejecuta en tu compu.')
           + row('Qué hacer', 'No lo instales. Si ya lo hiciste, mirá la guía de qué hacer.')
           + row('Gravedad', 'Señal grave.')
           + '</div>')

aviso = ('<div role="status" style="max-width: 760px; box-sizing: border-box; background: {{ochreTint}}; border: 0; border-radius: 16px; padding: 18px 24px; display: flex; gap: 14px; align-items: flex-start">'
         '<span class="ms" aria-hidden="true" style="font-size: 24px; color: {{ochreInk}}; margin-top: 1px">cloud_off</span>'
         '<div style="flex: 1; display: flex; flex-direction: column; gap: 6px">'
         '<p style="margin: 0; font-size: 18px; line-height: 1.45; font-weight: 700">No pudimos mirar las dependencias.</p>'
         '<p style="margin: 0; font-size: 16px; line-height: 1.5">OSV.dev, la base pública de problemas de seguridad de paquetes, no respondió. Esta vez no revisamos si alguna dependencia está marcada como malware. El resto de la revisión está completo.</p>'
         '</div></div>')

tecnico = (f'<p style="margin: 0; max-width: 760px; display: flex; gap: 8px; align-items: flex-start; font-size: 16px; line-height: 1.5; color: {{{{muted}}}}">'
           f'<span class="ms" aria-hidden="true" style="font-size: 20px; margin-top: 1px">info</span>'
           f'<span>Además le preguntó a OSV.dev, la base pública de problemas de seguridad de paquetes, por {VAR("n")} dependencias.</span></p>')

body = ('<div style="width: 1280px; height: 1640px; box-sizing: border-box; padding: 56px 72px; background: {{bg}}; color: {{ink}}; font-family: {{fText}}; display: flex; flex-direction: column; gap: 40px">\n'
        '<div style="display: flex; flex-direction: column; gap: 12px; max-width: 900px">\n'
        '<span style="font-size: 14px; font-weight: 700; letter-spacing: .6px; text-transform: uppercase; color: {{muted}}">Sistema 12 · Ojito</span>\n'
        '<h1 style="margin: 0; font-family: {{fDisplay}}; font-size: 56px; line-height: 1.05; font-weight: 800">Dependencias</h1>\n'
        '<p style="margin: 0; font-size: 20px; line-height: 1.5; color: {{muted}}">Ojito le pregunta a OSV.dev si alguna dependencia del repo está marcada como malware. Acá está la señal que aparece cuando sí, y el aviso para cuando OSV.dev no responde. Textos finales de la guía de voz.</p>\n'
        '</div>\n'
        + sec('La señal, en Qué encontramos', 'Es una señal grave. Va junto a las otras señales del resultado, con su ícono de paquete.', card)
        + sec('El detalle de la señal', 'Se abre al tocar Ver dónde está. Nombra la fuente, porque el dato no es de Ojito. Lo que va en gris cambia en cada repo.', detalle)
        + sec('Cuando OSV.dev no responde', 'Va en el paso de archivos de configuración. Es un freno pasajero, por eso es ocre. El resto del resultado se muestra igual.', aviso)
        + sec('En el detalle técnico', 'Al final de la lista de consultas que hizo Ojito.', tecnico)
        + '\n</div>\n')
open(f'{C}/Sistema-12-dependencias.dc.html', 'w').write(pre + body + post)
print('ok')
