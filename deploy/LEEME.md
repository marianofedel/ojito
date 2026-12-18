# Ojito · publicación en Cloudflare (borrador)

Esta carpeta tiene lo que necesita Ojito del lado del servidor para publicarse en
ojito.marianofedel.com.ar. **Nada está creado ni publicado todavía**: no se tocó tu
cuenta de Cloudflare ni la de GitHub.

## Qué hay

| Archivo | Qué hace |
|---|---|
| `wrangler.jsonc` | Configuración del Worker "ojito": sitio estático, base D1, subdominio, borrado diario, registros apagados. |
| `migrations/0001_inicial.sql` | La base: resultados (sin datos de quién pide), pedidos de revisión y el estado del token. |
| `src/worker.js` | El servidor. Usa el mismo motor del artefacto (`app/src/engine.js`) pero con el token de Ojito. |
| `cliente/ojito-api.js` | Lo que usa la página para hablar con el servidor, en lugar de llamar a GitHub desde el navegador. |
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

1. Crear ojito@marianofedel.com.ar en Email Routing, con reenvío a tu Gmail.
2. Crear la cuenta de GitHub de Ojito con esa casilla.
3. En esa cuenta, crear un token *fine-grained* de solo lectura de repos públicos, con vencimiento.
4. En Cloudflare, crear un widget de Turnstile para ojito.marianofedel.com.ar. La clave pública va en
   `TURNSTILE_SITE_KEY` y la secreta como secreto.
5. Desde esta carpeta, en tu compu (cada comando te pide entrar a Cloudflare la primera vez):
   - `npm install`
   - `npx wrangler d1 create ojito` y pegar el id que te da en `wrangler.jsonc`
   - `npx wrangler d1 migrations apply ojito --remote`
   - `npx wrangler secret put GITHUB_TOKEN` y `npx wrangler secret put TURNSTILE_SECRET`
     (los pegás en la terminal, nunca en un chat)
6. Decidir si publica solo desde GitHub al mergear en main (como UN/COVER) o con
   `npm run sitio && npx wrangler deploy` desde tu compu.
7. Activar Web Analytics para el subdominio, si confirmás esa opción.

## Para probar en tu compu antes de publicar

```
cp .dev.vars.ejemplo .dev.vars
npm install
npm run db:local
npm run dev
```

Abre Ojito en http://localhost:8787 con una base local. Sin token, GitHub da 60 consultas por hora.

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
