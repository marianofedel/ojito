# Ojito en pizarrón: notas para pasar la app (21 de diciembre)

Mariano eligió el pizarrón como identidad actual. El design system ya está pasado; la app y deploy/ no se tocaron.

## Fuente de verdad
- Lienzo Superficie (artifact EjYeHTTazVSHdgpSBqaSeY), versión 1797831975-b9fa. Copia de los tableros en `superficie-pizarron/`.
- Página navegable (JFJkk5oBdF6WVL9HavEHDa), versión 1797831903-d170. Salida en `navegable/`.
- Textos: siguen saliendo de `guia-voz-y-tono.md` y `legales-ojito.md` (no cambiaron).

## Tokens
- `tokens.css` / `tokens.json`: los mismos nombres de antes (bg, surface, ink, muted, red, hi, ochre…) con valores de pizarrón, así el código cambia de valores, no de nombres. Nuevos: `--oj-board-1..6` (degradés), `--oj-board`, `--oj-link`, `--oj-placeholder`, `--oj-scrim`, `--oj-shadow-card`.
- `red` es ahora tiza coral #FFB4A8; `ochre` y `ochreInk` son la misma tiza naranja #F6C27A; `hiInk` = #F5D96B.
- Botón principal: fondo ink (tiza) con texto bg. Botón coral: texto bg (#1F4A3B), no blanco.
- Contraste medido contra la parte más clara del degradé (#275641): todo pasa 4,5:1 (ver Sistema 01).

## Degradés por pantalla (tokens.json → boardPorPantalla)
Inicio y Usar mi GitHub activo 1 · No conviene, Parece copia, Si ya lo ejecutaste, Error Ojito 2 · Analizando, Oficial, Términos, Privacidad, Sin conexión 3 · Hay dudas, Parcial, Cómo funciona, errores de enlace/cuenta/GitHub 4 · Sin señales, Guardado, Pedir revisión, No existe, Github antes/otros 5 · Oficial con alerta, Detalle, Ya analizados, 404, límite 6.
En la app: poner la clase o variable por pantalla en <body>, p. ej. `body[data-pantalla=resultado-no-conviene]{--oj-board:var(--oj-board-2)}`.

## Textura
- `pizarron-filtros.svg`: pegar una vez al principio del <body> (filtros #tz, #tzt, #polvo, #nube).
- `pizarron.css`: qué lleva grano (trazos svg, h1-h3, .num, .ms) y qué no (texto corrido, campos, botones, .gh).
- Capa de fondo: div fijo detrás de todo con dos rect (nube .20, polvo .26) y dos manchas radiales al 5-6 %. Restos borrados (svg.borr al 9 %) en todas las pantallas salvo Inicio y Usar mi GitHub. Ver cualquier tablero de la Superficie: es el primer div dentro de la raíz.
- Tarjeta de GitHub (.gh): queda blanca con sus colores, sombra 0 18px 40px rgba(0,0,0,.30) y dos cintas (span.sinfx) arriba. Dentro de .gh, el resaltado amarillo y el rojo vuelven a los valores de papel (#FBEFB8, #C2362B).
- Nombres de repo en GitHub-azul fuera de la tarjeta (Ya analizados, Parece copia) pasan a `--oj-link` #A8D4F7.

## Íconos e imágenes
- `iconos/`: favicon.svg (verde en claro, tiza en oscuro), favicon.ico/16/32, apple-touch-icon, icon-192/512/maskable (pizarrón con ojo en tiza), icono-app.svg, logo-tiza.svg, site.webmanifest (theme y fondo #1F4A3B).
- `iconos/compartir/`: las 8 imágenes 1200×630 en pizarrón, mismos nombres.

## Generadores
`generadores/pizarron/`: pizarron.py (pasa tableros viejos a pizarrón: paleta, colores sueltos, capa de fondo, cinta), textos.py, tableros.py (Marca 05 y Sistema 01), imagenes.py (íconos y compartir), tokens_pizarron.py, contraste.py. Parten de la Superficie versión 1797644429-0bd9 (antes del pizarrón).

## Sin revisar a la vista
No pude abrir ningún navegador para mirarlo renderizado (el de la nube no abre claude.ai y Chrome no estaba conectado). Las imágenes PNG sí las vi.

## Correcciones del 21/12 (para pasar a la app)
Corren en `generadores/pizarron/run.sh` (pizarron.py → tableros.py → correcciones.py, que llama a tableros_fix.py y vuelta.py).
- **Tokens nuevos:** `--oj-leaf #B5E3A0` (tiza verde: marca y título de Sin señales y Guardado) y `--oj-sky #A8D4F7` (tiza celeste: marca y título de Es el repo oficial). Contraste contra la luz #275641: 5,8:1 y 5,38:1. `--oj-inkHover` pasa a #FDFCF7.
- **Encabezado:** escritorio en tres partes (Ya analizados y Cómo funciona / ojo animado de 66 al centro, solo, sin la palabra Ojito / buscador de 44 con la lupa sola y "Entrar con GitHub" con el logo de GitHub). Celular: menú hamburguesa y, en resultados, la lupa sola / ojo animado de 54 / logo de GitHub + "Entrar". Con la cuenta: "Con tu GitHub" + Salir (escritorio), "Tu GitHub ▾" (celular). En Inicio y Usar mi GitHub el ojo animado del medio de la pantalla se va: queda solo en el encabezado.
- **Pie:** centrado en tres líneas: ojo chico (30×20) / © 2026 Mariano Fedel · marianofedel.com.ar / Cómo funciona · Términos · Privacidad.
- **Una línea siempre:** botones con `white-space: nowrap` y ancho según el contenido; campos con `text-overflow: ellipsis`; el formulario de las pantallas de error usa la misma píldora que Inicio (68 escritorio, 58 celular, botón de 52 adentro).
- **Botones:** CTA sólido con sombra (`.cta`); secundario sin fondo, borde de tiza de 2 por dentro.
- **Casillas de términos y privacidad:** cuadrado formal blanco tiza con borde gris claro y tilde verde pizarrón, sin grano (`.sinfx`, `accent-color: #F3F1E7`).
- **Cintas de la tarjeta de GitHub:** en esquinas vacías (arriba a la izquierda y abajo a la derecha), nunca a los costados; al pasar el mouse se despegan, al tocarlas se pegan (`.cinta`). Más margen entre "Repo que revisamos" y la tarjeta (26).
- **Resultados:** "Qué hacer ahora" y las demás preguntas van con el título afuera del panel, igual que "Qué encontramos". "Detalle técnico" es una tarjeta punteada con ícono data_object y "Qué revisamos y cómo, para quien quiera saber más". Margen antes del pie: 40 escritorio, 24 celular.
- **Detalle de una señal:** el velo aparece, la hoja sube y el contenido entra un poco después (`.ojvelo`, `.ojhoja`, ver pizarron.css).
- **Títulos más cortos:** "Sin señales de riesgo" y "Oficial, pero con algo raro" (también en las imágenes para compartir).
- **Inicio en celular:** "Antes de bajar un repo," en 32 en una línea y "echale un ojito." en 46 coral; "¿No tenés uno? Probá con un ejemplo"; la línea legal en dos renglones: "Ojito es una ayuda, no una garantía." / "Al usarlo aceptás los Términos."
- **Vuelta de GitHub:** mismo diseño que el resultado buscado desde Inicio, con la cuenta en el encabezado, el aviso de consultas arriba y la nota de que no se guarda abajo.
- **Si ya lo ejecutaste:** en la app tiene que armarse con la información real de cada caso (qué señal salió y qué hacer con ella), no una pantalla igual para todos.

## Corrección del 21/12 a la tarde (Mariano, pasada a la app, sin cambiar los tableros todavía)
- **Encabezado:** el ojo vuelve a la izquierda. Escritorio: ojo · píldora Ya analizados / Cómo funciona | a la derecha, buscador y "Entrar con GitHub" (con la cuenta: "Con tu GitHub" + Salir; entre 900 y 1099 de ancho, solo el logo de GitHub + Salir). Celular: ojo | a la derecha, lupa (en resultados), "Entrar" o "Tu GitHub ▾" y el menú hamburguesa al final, que abre Ya analizados y Cómo funciona hacia la derecha.
- **Pie en escritorio:** una sola línea: ojo chico y "© 2026 Mariano Fedel · marianofedel.com.ar" a la izquierda, Cómo funciona · Términos · Privacidad a la derecha. En celular sigue en tres líneas centradas.
