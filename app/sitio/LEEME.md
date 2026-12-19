# Ojito · versión para publicar (sitio/)

La arma `python3 build.py --sitio` desde app/. Es la misma página que ojito.html, con tres cambios:

- El análisis lo hace el servidor de Ojito (`/api/analizar` de deploy/src/worker.js, con la cuenta de GitHub de Ojito). La página ya no llama a GitHub.
- Las fuentes (Bitter, Chivo y Material Symbols) se sirven desde `/fonts/`, porque la política de contenido del sitio no deja cargar Google Fonts.
- Turnstile en modo invisible: solo aparece si Cloudflare duda. Usa la clave pública del widget de ojito.marianofedel.com.ar (0x4AAAAAAG25Pk7JtXEfE6HB), que solo funciona en ese subdominio. Para probar en otra dirección: `TURNSTILE_SITE_KEY=1x00000000000000000000AA python3 build.py --sitio` (clave de prueba oficial, siempre aprueba).

Si el resultado viene guardado (analizado hace menos de 24 h), arriba se ve "Revisado el …".

## Qué copia deploy/

`npm run sitio` (deploy/package.json) copia esta carpeta entera a `deploy/public/`, salvo este LEEME, y repite `index.html` como `404.html` para las direcciones que no existen.

Pedir revisión sigue sin conectarse a `/api/revision`: la página muestra el aviso del prototipo.

## Modo mixto (17 de diciembre)

La página primero muestra lo guardado (`/api/resultado`, menos de 24 horas). Si no hay, revisa desde el navegador con las consultas de la conexión de cada persona, y solo cuando no alcanzan llama a `/api/analizar`. Las revisiones hechas desde el navegador no se guardan en la base, porque el servidor no puede confiar en datos que arma el navegador.

Para que el navegador pueda hablar con GitHub, el Worker tiene que permitirlo en su `content-security-policy`. En `deploy/src/worker.js`, la línea `connect-src` tiene que quedar así:

    "connect-src 'self' https://cloudflareinsights.com https://api.github.com https://raw.githubusercontent.com",

Sin ese cambio no se rompe nada: el navegador no puede consultar, y todas las revisiones las hace el servidor, como antes.
