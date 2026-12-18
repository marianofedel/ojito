# Ojito

Ojito revisa si un repositorio público de GitHub tiene señales de ser malicioso, antes de que lo descargues o lo ejecutes. Es gratis, en español y no pide cuenta.

Proyecto de portfolio de Mariano Fedel, hecho con un proceso completo de UX/UI. Va a vivir en ojito.marianofedel.com.ar.

> **Todavía no es la versión final.** Los textos legales de `app/src/legal.txt` están detrás de la última versión de Privacidad, y el favicon, la página 404 y las pantallas de error se están diseñando.

## Carpetas

- `app/`: la página y el motor que revisa los repos. `python3 app/build.py` arma `app/ojito.html` y `python3 app/build.py --sitio` arma la versión para publicar en `app/sitio/`.
- `deploy/`: el servidor (Cloudflare Worker con base D1). Ver `deploy/LEEME.md`.
- `design-system/` y `gen/`: tokens de diseño y los dibujos que usa el armado.
