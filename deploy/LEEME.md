# Ojito · publicación en Cloudflare (borrador)

Esta carpeta tiene lo que necesita Ojito del lado del servidor para publicarse en
ojito.marianofedel.com.ar. **Todavía no está publicado.** El 18 de diciembre creé la base D1 "ojito" en tu cuenta
de Cloudflare, con sus tablas, y subí el código al repo privado marianofedel/ojito. Nada más
se tocó en tus cuentas.

> Desde el 18 de diciembre la página ya trae los legales de `legales-ojito.md`, la 404, las
> pantallas de error y los íconos. Lo que sigue en amarillo en los legales hay que completarlo antes de publicar.

## Qué hay

| Archivo | Qué hace |
|---|---|
| `wrangler.jsonc` | Configuración del Worker "ojito": sitio estático, base D1, subdominio, borrado diario, registros apagados. |
| `migrations/0001_inicial.sql` | La base: resultados (sin datos de quién pide), pedidos de revisión y el estado del token. |
| `src/worker.js` | El servidor. Usa el mismo motor del artefacto (`app/src/engine.js`) pero con el token de Ojito. |
| `cliente/ojito-api.js` | Lo que usa la página para hablar con el servidor. |
| `sitio/_headers` | Cabeceras de seguridad de las páginas. |
| `tests/worker.test.mjs` | 12 pruebas con GitHub y la base simulados (`npm test`). |
| `.dev.vars.ejemplo` | Variables para probar en tu compu. |

## Propuestas que tomé (las sugeridas del checklist)

- **Hosting:** un Worker nuevo llamado "ojito", aparte de "marianofedel" y "hiddn".
- **Plan:** el gratis. Un análisis hace entre 8 y 21 llamadas a GitHub, y el gratis permite 50.
- **IPs:** no se leen ni se guardan. El abuso se frena con Turnstile, con la respuesta guardada
  (un repo analizado hace menos de 24 horas no vuelve a consultar GitHub) y con un freno cuando
  al token le quedan menos de 60 consultas.
- **Analítica:** Cloudflare Web Analytics, sin cookies. La política de contenido ya la permite.
- **Registros del Worker:** apagados, para que no queden datos de cada pedido.

## Qué falta de tu lado (en orden)

1. Crear ojito@marianofedel.com.ar en Email Routing, con reenvío a tu Gmail, igual que
   uncover@ (hoy te llega a Gmail y respondés desde ahí con "Enviar como"). Resend ya tiene
   marianofedel.com.ar verificado para enviar, por si Ojito tiene que mandar correos.
2. Crear la cuenta de GitHub de Ojito con esa casilla.
3. En esa cuenta, crear un token *fine-grained* de solo lectura de repos públicos, con vencimiento.
4. Widget de Turnstile creado el 19 de diciembre (modo invisible, ojito.marianofedel.com.ar). La clave pública
   (0x4AAAAAAG25Pk7JtXEfE6HB) ya está en la página y en `TURNSTILE_SITE_KEY`; la secreta se carga como secreto.
5. Desde esta carpeta, en tu compu (cada comando te pide entrar a Cloudflare la primera vez):
   - `npm install`
   - La base ya está creada y con sus tablas; su id ya está en `wrangler.jsonc`. Si corrés
     `npx wrangler d1 migrations list ojito --remote`, tiene que mostrar que no falta ninguna.
   - `npx wrangler secret put GITHUB_TOKEN` y `npx wrangler secret put TURNSTILE_SECRET`
     (los pegás en la terminal, nunca en un chat)
6. Pasar el repo marianofedel/ojito a público en GitHub (Settings > General > Danger Zone >
   Change visibility) y decidir si publica solo desde GitHub al mergear en main (como UN/COVER)
   o con `npm run sitio && npx wrangler deploy` desde tu compu.
7. Activar Web Analytics para el subdominio, si confirmás esa opción.

## Para probar en tu compu antes de publicar

```
cp .dev.vars.ejemplo .dev.vars
npm install
npm run db:local
npm run dev
```

Abre Ojito en http://localhost:8787 con una base local. Sin token, GitHub da 60 consultas por hora.

## Modo mixto (18 de diciembre)

La página primero busca lo guardado, después revisa desde el navegador con las consultas de cada
persona y solo si no alcanzan usa el servidor. Para eso la política de contenido (en
`src/worker.js` y `sitio/_headers`) ya deja que el navegador hable con api.github.com,
raw.githubusercontent.com y api.osv.dev (la señal de paquetes marcados como malware), y `npm run sitio` copia la versión para publicar de `app/sitio/`
con sus fuentes, los íconos, el manifest y las imágenes para compartir (`/compartir/`). También la
copia como `404.html`, que Cloudflare muestra con código 404 cuando la dirección no existe.

## Qué tiene que cambiar en la página (lo hace la tarea del artefacto)

- Al publicar, usar `OjitoAPI.analizar()` en lugar de `OjitoEngine.collect()` + `evaluate()`.
  Los pasos de la pantalla Analizando llegan igual por `onStep`.
- Cuando el resultado viene guardado, la tarjeta del repo recibe `view.tree.count` en lugar de la
  lista de archivos, que no se guarda.
- Servir Bitter, Chivo y Material Symbols desde el propio sitio: la política de contenido no deja
  cargar Google Fonts, para que ninguna IP salga a Google.
- Sumar el widget de Turnstile al formulario de análisis y al de Pedir revisión.
- El servidor acepta solo enlaces de GitHub, igual que el motor: `dueño/repo` solo no alcanza.

## Lo que no pude probar desde acá

- Las llamadas reales a GitHub desde el Worker: este entorno no deja consultar repos. Las probé con
  respuestas simuladas, y el motor es el mismo que el artefacto usa con repos reales.
- El límite de 10 ms de CPU del plan gratis con un README muy grande. Si se pasa, Cloudflare corta
  ese pedido y habría que pensar en el plan pago (desde USD 5 por mes, decisión tuya).

## Usar mi GitHub (21 de diciembre)

La persona puede revisar con su propia cuenta de GitHub (hasta 5.000 consultas por hora, las suyas).
Ojito usa una GitHub App **sin permisos**: según la documentación de GitHub, una app que actúa en nombre
de una persona puede leer lo público sin que le den permisos, así que no ve repos privados ni puede cambiar nada.

- `GET /api/github/entrar?state&challenge`: lleva a GitHub con PKCE (S256). La vuelta es la página de inicio.
- `POST /api/github/token`: cambia el código por el acceso con el secreto de la app y se lo devuelve a la
  página. No guarda nada y no entrega el acceso de refresco, así el acceso termina a las 8 horas.
- `POST /api/github/salir`: le pide a GitHub que anule ese acceso.
- En la página, el acceso queda en `sessionStorage` (solo esa pestaña). Las revisiones con la cuenta salen
  del navegador y no van a Ya analizados.

### Crear la GitHub App (paso tuyo, en la cuenta ojito-web)

1. En github.com, con ojito-web: Settings > Developer settings > GitHub Apps > New GitHub App.
2. **GitHub App name:** Ojito (si está tomado: Ojito revisor de repos). Es el nombre que ve la gente en la pantalla de GitHub.
3. **Homepage URL:** https://ojito.marianofedel.com.ar
4. **Callback URL:** https://ojito.marianofedel.com.ar/ (con la barra final).
5. **Expire user authorization tokens:** marcada (viene así).
6. **Request user authorization (OAuth) during installation** y **Enable Device Flow:** sin marcar.
7. **Webhook > Active:** desmarcarla.
8. **Permissions:** dejar todo en No access.
9. **Where can this GitHub App be installed?:** Any account. Si queda en "Only on this account", solo ojito-web podría entrar.
10. Create GitHub App. En la página de la app: copiar el **Client ID** y tocar **Generate a new client secret**.
11. En Cloudflare > Workers > ojito > Configuración > Variables y secretos, agregar dos de tipo **Secreto**:
    `GITHUB_APP_CLIENT_ID` (el Client ID) y `GITHUB_APP_CLIENT_SECRET` (el secreto). O desde esta carpeta:
    `npx wrangler secret put GITHUB_APP_CLIENT_ID` y `npx wrangler secret put GITHUB_APP_CLIENT_SECRET`.
    El secreto se pega ahí, nunca en un chat.
