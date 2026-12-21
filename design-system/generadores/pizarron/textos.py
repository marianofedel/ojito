# Textos de los tableros que nombraban la paleta vieja (tinta, papel, rojo).
SKIP = {'Marca-05-paleta.dc.html', 'Sistema-01-color.dc.html'}  # se arman de nuevo en tableros.py
T = lambda a, b: (a, b)
TEXTOS = {
 'Marca-02-nombre.dc.html': [
   T('Tinta azul, rojo de corrección y marcas hechas a mano: tildes, círculos y signos en el margen.',
     'Tiza sobre un pizarrón verde, tizas de color para corregir y marcas hechas a mano: tildes, círculos y signos en el margen.'),
   T('un ojo dibujado con fibra', 'un ojo dibujado con tiza')],
 'Marca-03-logo.dc.html': [
   T('El ojo Clásico con el nombre en Bitter.', 'El ojo Clásico escrito en tiza, con el nombre en Bitter.'),
   T('Sobre azul tinta', 'Sobre tiza')],
 'Marca-04-animacion.dc.html': [T('a ritmo de fibra', 'a ritmo de tiza')],
 'Marca-08-marcas.dc.html': [
   T('en azul de birome', 'en tiza blanca'),
   T('La X tachada en rojo', 'La X tachada en tiza coral')],
 'Marca-09-iconos-del-sitio.dc.html': [
   T('Navegador claro: ojo azul tinta.', 'Navegador claro: ojo verde pizarrón.'),
   T('Navegador oscuro: el mismo dibujo pasa a color papel.', 'Navegador oscuro: el mismo dibujo pasa a tiza blanca.'),
   T('Fondo papel y ojo completo, con el garabato de la pupila y el brillo, como en el logo.',
     'Fondo de pizarrón y ojo completo en tiza, con el garabato de la pupila y el brillo, como en el logo.')],
 'Sistema-02-espacio-y-forma.dc.html': [
   T('2 px de tinta separado 3 px', '2 px de tiza separado 3 px'),
   T('0 24 60 tinta al 25 %', '0 24 60 negro al 42 %'),
   T('sobre el papel', 'sobre el pizarrón')],
 'Sistema-05-botones.dc.html': [T('>Rojo<', '>Coral<'), T('El rojo solo para', 'El coral solo para')],
 'Sistema-06-formularios.dc.html': [T('borde de 2 px en tinta', 'borde de 2 px en tiza'), T('ícono y en rojo', 'ícono y en coral')],
 'Sistema-07-componentes.dc.html': [
   T('El activo, relleno de tinta.', 'El activo, relleno de tiza.'),
   T('subrayado dibujado en tinta', 'subrayado dibujado en tiza'),
   T('tinta para Qué hacer, borde rojo para', 'tiza para Qué hacer, borde coral para')],
 'Sistema-08-pagina.dc.html': [T('solo en resultados rojos', 'solo en resultados en coral')],
 'Sistema-11-avisos.dc.html': [T('Problema: rojo suave.', 'Problema: coral suave.')],
 'Resultado-escritorio.dc.html': [T('Marca roja de no conviene', 'Marca coral de no conviene')],
 'Resultado-celular.dc.html': [T('Marca roja de no conviene', 'Marca coral de no conviene')],
}

import re
def _m09(s):
    def light(m):
        return m.group(0).replace('<div style="width: 520px; background: #DEE1E6', '<div class="ghx" style="width: 520px; background: #DEE1E6', 1).replace('#1C2150', '#1F4A3B')
    s = re.sub(r'<div style="width: 520px; background: #DEE1E6.*?</div></div>', light, s, count=1, flags=re.S)
    def dark(m):
        return m.group(0).replace('<div style="width: 520px; background: #202124', '<div class="ghx" style="width: 520px; background: #202124', 1).replace('#1C2150', '#1F4A3B').replace('#F5F3EE', '#F3F1E7')
    s = re.sub(r'<div style="width: 520px; background: #202124.*?</div></div>', dark, s, count=1, flags=re.S)
    s = re.sub(r'(<svg width="\d+" height="\d+" viewBox="1 -16 112 112" aria-hidden="true" style="flex: none)"', r'\1; filter: none"', s)
    return s
PRE = {'Marca-09-iconos-del-sitio.dc.html': _m09}
BLOBS = [('72d74574606e2f905d59acc0f829b381', 'e199cf61fd080a6c5a1b5fda34f57ee6'), ('9f87556afedb803da346bb2aeeccd64a', 'be381ed1942d2607a77a87163d157447'),
         ('059c2d1fa18c43f1e0bd5b9fdefdb3ac', 'a8a1ced4e4ae73d17f9968fdb1b4a88d'), ('66c19cc52cef4ca1a64f889f604121ed', 'e24d80d9f45f1c373bf0314ddb190299'),
         ('48f15cad8a28cf652d5d37a492920dcc', '73b909da850194a8552078f3f03ff5fa'), ('56b5b1b7ab6d0e03e606e836031290f8', 'c3cc31e9d2379de516198bd425077da7'),
         ('f8cfb77bc65135ea930129c3a3f197ae', '14021b93b60c1ebe5eabfe2919c59deb'), ('d9ae75721f55b8b692eb9df793aeda66', '09d3122f0c83ce739709ea2ccf26afb0')]
TEXTOS['Marca-10-imagen-para-compartir.dc.html'] = [T(a, b) for a, b in BLOBS]
