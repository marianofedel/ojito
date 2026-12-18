# Voz, tono y legales de Ojito

Cómo habla Ojito en cada pantalla, y los textos legales que acompañan al sitio. Parte de lo que ya tienen marianofedel.com.ar y UN/COVER. Los legales son un **borrador sin revisión de un abogado**: antes de publicar, los tiene que leer alguien que sepa de la Ley 25.326.

## De dónde sale la voz

Ojito es el tercer producto de la misma familia, así que habla parecido a los otros dos y toma lo que le sirve de cada uno.

| Sitio | Cómo habla | Qué toma Ojito |
| --- | --- | --- |
| [UN/COVER](https://uncover.marianofedel.com.ar/) | Voseo rioplatense ("puntuá", "tocá", "mirá"), casual, con humor liviano y oraciones cortas. Los legales también van con voseo y explican el porqué de cada dato. | El voseo, el humor medido, los legales en lenguaje simple con la misma estructura y la misma ley. |
| [marianofedel.com.ar](https://marianofedel.com.ar/) | Primera persona, cálido y profesional ("¡Hola! Soy Mariano."). Botones con infinitivo ("Ver casos de estudio"). No tiene páginas legales. | La calidez sin chiste, la idea de "menos suposiciones, más evidencia" y la firma de Mariano como responsable. |

La diferencia con UN/COVER: ahí el tema es música y el error cuesta poco. En Ojito la persona puede estar a punto de bajar algo peligroso, o ya haberlo hecho. Por eso el humor queda para los momentos tranquilos y el tono se pone serio, sin asustar, cuando aparece un riesgo.

La imagen que guía todo es la de la superficie: **un profesor que corrige con birome**. Mira con atención, marca lo que está mal, explica por qué y te dice cómo seguir. Nunca te hace sentir tonto por haberte equivocado.

## Principios de la voz

Seis principios. Cada uno tiene un ejemplo de cómo sí y cómo no, tomado de pantallas reales de Ojito.

### 1. Habla como una persona de acá

Voseo siempre, como UN/COVER: "pegá", "fijate", "revisalo". Ojito habla en plural ("revisamos", "encontramos") porque es un servicio, pero le habla a una sola persona.

| Sí | No |
| --- | --- |
| Pegá el enlace del repo y le echamos un ojito. | Ingrese la URL del repositorio para iniciar el análisis. |
| Fijate que la cuenta sea exactamente editor-abierto. | Verifique que el owner coincida. |

### 2. Primero el veredicto, después el porqué

La persona vino a saber si lo puede bajar. Eso va primero, en pocas palabras, y después las señales y los pasos. Cada pantalla responde en este orden: qué pasa, por qué, qué hago.

| Sí | No |
| --- | --- |
| No conviene bajarlo. Encontramos 3 señales graves y 1 leve. | Se completaron 9 controles sobre el repositorio. Resultado: 3 hallazgos críticos. |

### 3. Palabras de todos los días

El público principal no programa. Si una palabra técnica hace falta porque la persona la va a ver en GitHub (README, Releases, Terminal), se usa con el nombre que tiene en GitHub y se explica la primera vez. Las palabras de seguridad informática no se usan.

| Sí | No |
| --- | --- |
| Te pide pegar un comando en la Terminal. | Detectamos un patrón de ejecución remota (curl \| bash). |
| Lo que hay para bajar es un programa para Windows. | Se detectó un binario PE en los assets del release. |

### 4. Serio sin asustar, y nunca con culpa

Cuando hay riesgo, Ojito lo dice claro y en rojo, pero sin mayúsculas, sin signos de exclamación y sin palabras de película. Si la persona ya ejecutó algo, primero la calma y después le da pasos. Nunca la reta.

| Sí | No |
| --- | --- |
| Si ya lo ejecutaste, hacé esto ahora. No es tu culpa: estas copias están hechas para engañar. | ¡PELIGRO! Tu compu podría estar infectada. Nunca deberías haber bajado esto. |

### 5. Honesto con lo que no sabe

Ojito mira desde afuera y no ejecuta nada. Por eso nunca dice que un repo es seguro, y cuando no pudo revisar una parte, lo dice. Si el repo es el oficial y no tiene señales graves, dice "Es el repo oficial".

| Sí | No |
| --- | --- |
| No encontramos señales de riesgo. Es una ayuda para decidir, no una garantía. | Repo limpio. Libre de malware. |
| No pudimos revisar todo: falta la parte de Releases. | Análisis completado. (cuando faltó una parte) |

### 6. Señalamos señales, no personas

Ojito describe lo que ve en el repo y nunca acusa al autor. Es más justo, porque una señal puede tener una explicación inocente, y también es más prudente desde lo legal, porque los resultados quedan públicos en Ya analizados.

| Sí | No |
| --- | --- |
| El nombre imita a un repo muy conocido y la cuenta es otra. | Este autor es un estafador que copia repos. |
| Encontramos señales graves. | Este repo es malware. |

### Con humor, pero poco

El juego de palabras con "ojito" vive en el inicio, en Analizando y en los estados vacíos: "Le estamos echando un ojito", "Antes de bajar un repo, echale un ojito". En los resultados rojos, en Si ya lo ejecutaste y en los legales no hay chistes.

## Tono según el momento

La voz es siempre la misma; lo que cambia es el tono, según cómo llega la persona a cada pantalla.

| Momento | Cómo llega la persona | Tono | Humor |
| --- | --- | --- | --- |
| Inicio | Curiosa o con una duda | Amable, invita | Sí, liviano |
| Analizando | Esperando, un poco ansiosa | Tranquilo, cuenta qué pasa | Sí, liviano |
| Error de enlace o de GitHub | Frustrada | Útil: qué pasó, por qué, cómo seguir | No |
| No conviene / Parece una copia | Con un riesgo enfrente | Firme y claro, sin dramatismo | No |
| Hay dudas / Oficial con alerta | Indecisa | Prudente, ayuda a decidir | No |
| Sin señales / Es el repo oficial | Aliviada | Tranquilo, recuerda los límites | Muy poco |
| Revisión incompleta | Confundida | Honesto: qué falta y cómo completarlo | No |
| Si ya lo ejecutaste | Asustada | Calmo, pasos cortos y en orden, sin culpa | No |
| Pedir una revisión | Molesta o con una corrección | Respetuoso, agradece, explica qué pasa después | No |
| Ya analizados y Cómo funciona | Explorando | Informativo y simple | Muy poco |
| Términos y privacidad | Buscando una respuesta puntual | Directo y claro, con voseo | No |

## Palabras para usar y evitar

La misma cosa se llama siempre igual en todo el sitio.

| Usar | Evitar | Por qué |
| --- | --- | --- |
| repo | repositorio (salvo en legales), proyecto | Es la palabra de la marca y de GitHub. Cómo funciona la explica. |
| revisar, echar un ojito | escanear, auditar, analizar en títulos | Es lo que hace un profesor. "Analizar" queda solo en botones cortos como "Volver a analizar". |
| bajar | descargar, clonar | Es lo que dice cualquiera. |
| abrir, ejecutar | correr, compilar, instalar (salvo que sea literal) | "Ejecutar" es la palabra que se entiende cuando hay riesgo. |
| enlace | link, URL | Coincide con las pantallas actuales. |
| señal grave, señal leve | vulnerabilidad, amenaza, crítico, alto, medio | Dos niveles que entiende cualquiera. |
| cuenta, autor | owner, usuario, maintainer | El público no conoce los términos de GitHub. |
| estrellas | stars | Ojito habla en castellano. "Star" queda solo en la cabecera que copia a GitHub. |
| Ojito | el auditor, la herramienta, la app | El nombre ya está elegido. |
| compu | equipo, dispositivo (salvo en legales) | Es como habla la gente. |

## Estilo

- **Mayúsculas:** solo al principio de la oración y en nombres. Botones y títulos en minúscula: "Pedir una revisión", no "Pedir Una Revisión".
- **Botones:** verbo en infinitivo y específico, como en el portfolio: "Revisar", "Volver a analizar", "Ver dónde está". Nunca "Aceptar" u "OK" si se puede decir qué hace.
- **Signos:** sin signos de exclamación en resultados ni errores. En el inicio se permite uno.
- **Números:** en cifras ("3 señales graves", "9 revisiones"). Fechas como "2 de diciembre", con el año solo si no es el actual.
- **Emojis:** ninguno. Los símbolos son las marcas dibujadas a mano y los íconos de Material Symbols.
- **Largo:** un título de resultado entra en una línea del celular, unos 32 caracteres. Las explicaciones, en dos o tres oraciones cortas.
- **Accesibilidad:** cada marca dibujada tiene un texto alternativo que dice el resultado, no el dibujo: "Resultado: no conviene bajarlo", no "Círculo con una X". El ojo animado se describe una vez: "Ojito está revisando el repo".

## Microcopy por estado

Textos finales propuestos. La mayoría ya están en el lienzo; los que cambian están marcados con **(cambio)** y también figuran en la lista del final.

### Inicio

| Elemento | Texto |
| --- | --- |
| Título | Antes de bajar un repo, echale un ojito. |
| Campo (texto de ayuda adentro) | github.com/cuenta/repo |
| Etiqueta del campo (para lectores de pantalla) | Enlace del repo de GitHub |
| Botón | Revisar |
| Debajo del campo | Gratis y sin crear cuenta · Para repos públicos de GitHub |
| Enlace de ejemplo | Probá con un ejemplo |
| Aviso legal corto | Ojito es una ayuda, no una garantía. Al usarlo aceptás los \[Términos y privacidad\]. **(cambio: hoy no está)** |

### Analizando

| Elemento | Texto |
| --- | --- |
| Título | Le estamos echando un ojito |
| Bajada | Revisamos el repo sin bajarlo ni ejecutarlo. Tarda unos segundos; podés quedarte en esta página. |
| Cada revisión mientras corre | Mirando el README… / Mirando los archivos para bajar… / Mirando el historial de cambios… (y así con las 9) |
| Cada revisión terminada | El nombre de la revisión con el tilde dibujado, sin texto extra |
| Si tarda más de 20 segundos | Está tardando más de lo normal. GitHub a veces responde lento; seguimos revisando. **(cambio: nuevo)** |
| Texto del ojo para lectores de pantalla | Ojito está revisando el repo |

### Errores

Siempre en este orden: qué pasó, por qué y cómo seguir. Título en gris, nunca en rojo, porque el error no es del repo.

| Caso | Título | Explicación y salida |
| --- | --- | --- |
| No es un enlace de GitHub | No pudimos revisar este enlace | Ojito solo revisa repos públicos de GitHub. Pegá uno que empiece con github.com. |
| Es de GitLab u otro sitio | No pudimos revisar este enlace | Es un enlace de GitLab. Por ahora solo revisamos repos de GitHub. |
| El enlace es de una cuenta, no de un repo **(cambio: nuevo)** | Falta el nombre del repo | Este enlace lleva a una cuenta. Abrí el repo que querés revisar y copiá el enlace de esa página. |
| El repo no existe o es privado **(cambio: nuevo)** | No encontramos este repo | Puede que el nombre esté mal escrito, que lo hayan borrado o que sea privado. Ojito solo ve repos públicos. |
| GitHub no responde o llegamos al límite de consultas **(cambio: nuevo)** | GitHub no nos está respondiendo | Pasa cuando hay muchas consultas a la vez. Probá de nuevo en unos minutos. \[Volver a intentar\] |
| Falla de Ojito **(cambio: nuevo)** | Algo falló de nuestro lado | No es por el repo ni por vos. Probá de nuevo en un rato; si sigue pasando, avisanos. \[Volver a intentar\] |
| Sin internet **(cambio: nuevo)** | Parece que no hay conexión | Revisá tu wifi o tus datos y probá de nuevo. |
| Página que no existe (404) **(cambio: nuevo)** | Esta página no existe | Le echamos un ojito y no la encontramos. \[Ir al inicio\] |

### Veredictos

| Resultado | Título | Bajada | Texto alternativo de la marca |
| --- | --- | --- | --- |
| No conviene | No conviene bajarlo | Encontramos 3 señales graves y 1 leve en este repo. | Resultado: no conviene bajarlo |
| Parece una copia | No conviene bajarlo: parece una copia | El nombre imita a un repo muy conocido y la cuenta es otra. | Resultado: parece una copia de otro repo |
| Hay dudas | Hay dudas, revisalo antes | Encontramos 1 señal leve. Mirala antes de bajarlo. | Resultado: hay dudas |
| Oficial con alerta | Es la cuenta oficial, pero encontramos algo raro | Los repos oficiales también pueden ser atacados. Revisá la señal antes de bajarlo. | Resultado: repo oficial con una alerta |
| Sin señales | No encontramos señales de riesgo | Ojito es una ayuda para decidir, no una garantía. **(cambio: decía "El auditor")** | Resultado: no encontramos señales de riesgo |
| Repo oficial | Es el repo oficial (antes: “Es seguro: es el repo oficial”) | Es de la cuenta verificada de la organización que lo publica, y no encontramos señales graves. | Resultado: es el repo oficial |
| Revisión incompleta | No pudimos revisar todo | En lo que revisamos no hay señales de riesgo, pero falta una parte. | Resultado: revisión incompleta |
| Resultado guardado | (el título del resultado que corresponda) | Ver la tabla Límites de consultas a GitHub, acá abajo. La app no vuelve a revisar sola un resultado guardado. | La del resultado |

El número de señales se escribe según la cantidad: "1 señal grave", "2 señales graves". Si hay solo leves, no se nombran las graves.

### Límites de consultas a GitHub (cambio: nuevo, 18 de diciembre)

Textos que sumó la versión con código y que repasé con esta guía. Lo que dice “queda igual” ya está bien en la app. Reemplazan la parte de límite de la fila “GitHub no responde o llegamos al límite de consultas” de Errores.

| Caso | Texto |
| --- | --- |
| Inicio, sitio publicado, antes de revisar | Primero usamos las consultas a GitHub de tu conexión. Si se terminan, la revisión la hace el servidor de Ojito. (queda igual) |
| Inicio, sitio publicado, quedan consultas | Desde tu conexión alcanzan para 3 revisiones más. Después las hace el servidor de Ojito. (antes: “alcanzan para 3 revisiones. Después, las hace…”) |
| Inicio, sitio publicado, no quedan | A tu conexión ya no le alcanzan las consultas a GitHub, así que la revisión la hace el servidor de Ojito. (queda igual) |
| Hora de renovación, en todas las pantallas | Podés volver a probar después de las 15:40. (antes: “Se renueva a las 15:40.”) |
| Límite, sitio publicado | Título: Ojito descansa un rato (queda igual). Bajada: Por esta hora ya no quedan consultas a GitHub, ni desde tu conexión ni desde Ojito. Podés buscar el repo en Ya analizados o volver después de las 15:40. (antes: “Ojito llegó a su límite de consultas a GitHub por esta hora. Los repos que ya revisamos se siguen viendo.”) |
| Límite, versión sin servidor | GitHub nos frenó por un rato. GitHub deja hacer pocas revisiones por hora desde cada conexión a internet, y desde la tuya ya no quedan. (queda igual) |
| Revisión incompleta, 4 de 9 o menos | Solo pudimos hacer 3 de las 9 revisiones. En esas no hay señales de riesgo, pero son muy pocas para sacar una conclusión. (antes: “es muy poco para decir que es seguro”: Ojito nunca dice que algo es seguro) |
| Resultado guardado, aviso | Título: Revisado el 17 de diciembre (queda igual). Bajada: Te mostramos lo que encontramos ese día, así no hace falta volver a consultar GitHub. Pasadas 24 horas, lo revisamos de nuevo. (antes: “Lo mostramos guardado para no volver a consultar GitHub. Se vuelve a revisar pasadas 24 horas.”) |
| Resultado guardado de más de 24 horas | Se suma a la bajada: Tiene más de un día porque por esta hora Ojito ya no tiene consultas a GitHub. Volvé más tarde para ver uno nuevo. |
| Revisado desde tu navegador (no existe todavía) | Aviso chico arriba del pie del resultado: Lo revisamos desde tu navegador, así que este resultado no se guarda en Ya analizados. |
| Detalle técnico | Esta revisión usó 7 consultas a GitHub y leyó 3 archivos como texto. (antes: “a la API de GitHub” y “archivos crudos”) |
| Control de Cloudflare falló | No pudimos confirmar que sos una persona. Es un control para que nadie use Ojito de forma automática. Recargá la página y probá de nuevo. (queda igual) |

### Vacíos

| Caso | Texto |
| --- | --- |
| Ya analizados, la búsqueda no encuentra nada | Todavía no revisamos ese repo. ¿Querés que le echemos un ojito? \[Revisar ahora\] **(cambio: nuevo)** |
| Ya analizados, un filtro sin resultados | No hay repos con este resultado todavía. \[Ver todos\] **(cambio: nuevo)** |
| Ya analizados, el día que se lanza | Acá van a aparecer los repos que la gente revise con Ojito. Podés ser la primera persona. \[Revisar un repo\] **(cambio: nuevo)** |
| Sin señales: lista de señales vacía | En lo que revisamos no encontramos nada raro. Abajo está la lista de las 9 revisiones. |

### Pedir una revisión

| Elemento | Texto |
| --- | --- |
| Título y bajada | Pedir una revisión. Si creés que nos equivocamos con este repo, contanos. Una persona lo va a mirar. |
| Opciones | Una señal no corresponde / Falta una señal / El resultado me parece muy duro |
| Campo de texto | Contanos por qué. Ejemplo: el comando baja el instalador oficial del proyecto. |
| Mail | Tu mail (opcional). Solo para avisarte qué decidimos. Después lo borramos. **(cambio: suma "Después lo borramos")** |
| Falta elegir una opción | Elegí qué te parece que está mal. **(cambio: nuevo)** |
| Falta el texto | Contanos en una o dos oraciones por qué. **(cambio: nuevo)** |
| Mail mal escrito | Revisá el mail: parece que le falta algo. **(cambio: nuevo)** |
| Botón | Enviar pedido |
| Enviado | Gracias, ya lo recibimos. Una persona lo va a revisar. Si dejaste tu mail, te contamos qué decidimos. **(cambio: nuevo)** |
| No se pudo enviar | No pudimos enviar tu pedido. Lo que escribiste sigue acá; probá de nuevo en un rato. **(cambio: nuevo)** |

### Otros

| Elemento | Texto |
| --- | --- |
| Compartir el resultado, aviso al copiar | Enlace copiado |
| Ver en GitHub, aviso antes de salir | Vas a ir a la página del repo en GitHub. Mirá, pero no bajes ni ejecutes nada desde ahí. |
| Si ya lo ejecutaste | Se mantienen los textos del lienzo: "Si ya lo ejecutaste, hacé esto ahora", los 6 pasos y "No es tu culpa". |

## Descargo: una ayuda, no una garantía

*Borrador revisado por una IA el 14 de diciembre de 2026 (ver Revisión legal hecha por IA, más abajo). No reemplaza la revisión de un abogado matriculado.*

Va en tres tamaños, siempre con las mismas ideas: Ojito mira desde afuera, puede no ver un riesgo y la decisión es de la persona.

**Corto (debajo del campo del inicio y al pie de cada resultado):**

> Ojito es una ayuda para decidir, no una garantía. Revisamos lo que se puede ver desde afuera del repo.

**Medio (recuadro "Lo que no hacemos" en Sin señales y Es el repo oficial):**

> No bajamos ni ejecutamos el código, y no abrimos los programas para ver qué hacen. Por eso, aunque no encontremos señales, no podemos asegurar que un repo sea seguro. Si el repo cambia, el resultado también puede cambiar.

**Largo (apartado de los Términos):**

> Ojito revisa repos públicos de GitHub buscando señales que, según casos publicados por equipos de seguridad e investigadores, suelen aparecer en repos que hacen daño. No baja, no instala ni ejecuta el código, y solo lee como texto algunos archivos de configuración. Por eso puede pasar que un repo peligroso no muestre ninguna señal, o que un repo legítimo muestre alguna.
>
> El resultado es una opinión automática basada en esas señales, en el momento en que se hizo la revisión. No es una auditoría de seguridad, no certifica nada y no reemplaza tu criterio ni el de una persona que sepa. Que un repo sea el oficial solo quiere decir que es de una cuenta verificada de la organización y que no encontramos señales graves.
>
> La decisión de bajar, abrir o ejecutar algo es siempre tuya. Usá el resultado como un dato más, junto con tu criterio y, si podés, la opinión de alguien que sepa.

## Términos de uso

*Borrador revisado por una IA el 14 de diciembre de 2026. No reemplaza la revisión de un abogado matriculado. Sigue la estructura de los términos de UN/COVER. Lo que está entre corchetes falta completar.*

**Términos de uso de Ojito**

Última actualización: \[fecha de publicación\]

Estos términos explican cómo funciona Ojito y qué podés esperar de él. Te pedimos que los leas con atención, sobre todo el apartado 4.

### 1. Quiénes somos

Ojito es un proyecto de Mariano Fedel, con domicilio en La Plata, provincia de Buenos Aires, Argentina. Cuando estos términos dicen "Ojito" o "nosotros", hablan de él. Para cualquier consulta, escribinos a \[ojito@marianofedel.com.ar\].

Ojito no está afiliado a GitHub ni tiene su aval. GitHub es una marca de GitHub, Inc.

### 2. Aceptación

Para usar Ojito no necesitás crear una cuenta ni darnos tus datos. Al pegar un enlace y revisar un repo, aceptás estos términos y la \[Política de privacidad\]. Si no estás de acuerdo, no uses el sitio.

### 3. El servicio

Ojito es un sitio gratuito que revisa repos públicos de GitHub y busca señales de que puedan hacer daño a quien los baje. No tiene publicidad ni compras.

Para revisar un repo, Ojito consulta GitHub desde tu navegador o desde su propio servidor, y lee lo que cualquiera puede ver: el README y sus enlaces, los archivos de Releases, la lista de archivos, algunos archivos de configuración leídos como texto, el historial de cambios, el ritmo de estrellas, la fecha de creación del repo y la antigüedad de la cuenta del autor. No baja, no instala ni ejecuta el código, y no revisa repos privados.

Las señales salen de un catálogo fijo que armamos con ayuda de inteligencia artificial a partir de casos publicados por equipos de seguridad e investigadores. Es el mismo para todos los repos y lo revisamos una vez por mes. La inteligencia artificial no decide el resultado de cada revisión.

### 4. Una ayuda, no una garantía

Ojito revisa repos públicos de GitHub buscando señales que, según casos publicados por equipos de seguridad e investigadores, suelen aparecer en repos que hacen daño. No baja, no instala ni ejecuta el código, y solo lee como texto algunos archivos de configuración. Por eso puede pasar que un repo peligroso no muestre ninguna señal, o que un repo legítimo muestre alguna.

El resultado es una opinión automática basada en esas señales, en el momento en que se hizo la revisión. No es una auditoría de seguridad, no certifica nada y no reemplaza tu criterio ni el de una persona que sepa. Que un repo sea el oficial solo quiere decir que es de una cuenta verificada de la organización y que no encontramos señales graves.

La decisión de bajar, abrir o ejecutar algo es siempre tuya. Usá el resultado como un dato más, junto con tu criterio y, si podés, la opinión de alguien que sepa.

### 5. Resultados públicos: Ya analizados

Guardamos el resultado de cada repo revisado, con su fecha, y lo mostramos en Ya analizados para que otras personas no tengan que repetir la revisión. No guardamos quién pidió la revisión.

Cada resultado describe lo que encontramos en el repo en ese momento, con datos que cualquiera puede comprobar en GitHub, como la fecha en que se creó la cuenta. No es una acusación ni una opinión sobre la persona o la organización que lo publicó. Si el repo cambia, lo volvemos a revisar cuando alguien lo abre en Ojito.

### 6. Si el repo es tuyo

Si sos autor de un repo y creés que el resultado está mal, podés pedir una revisión desde la página del resultado o escribirnos. Una persona lo va a mirar y te vamos a responder en un plazo de 10 días hábiles. Si tenés razón, corregimos la señal para todos los repos y actualizamos el resultado.

Si lo que pedís es que corrijamos o borremos datos de tu cuenta que aparecen en Ojito, lo hacemos en 5 días hábiles, como manda la Ley 25.326. Los detalles están en la \[Política de privacidad\].

Si el repo se borra o pasa a ser privado, sacamos su resultado de Ya analizados.

### 7. Usos no permitidos

No podés usar Ojito para:

- Hacer revisiones en masa con bots o programas, o copiar los resultados de forma automática.
- Sobrecargar el sitio o saltear los límites de uso.
- Presentar un resultado de Ojito como una certificación o una auditoría de seguridad.
- Acosar, amenazar o difamar a quien publicó un repo usando un resultado.
- Mandar en un pedido de revisión insultos, amenazas o datos personales de otras personas.
- Hacer cualquier cosa ilegal.

Para que el sitio funcione para todos, podemos limitar cuántas revisiones se piden en poco tiempo desde un mismo lugar.

### 8. Propiedad intelectual de Ojito

El nombre Ojito, el logo, el diseño del sitio, las marcas dibujadas y los textos del catálogo de señales son de Mariano Fedel. No podés usarlos sin permiso por escrito, salvo para citar o compartir un resultado con su enlace.

### 9. Contenido de terceros

Los repos, sus archivos, nombres y textos son de sus autores y se rigen por sus licencias. Ojito muestra solo fragmentos cortos, como una línea del README, para señalar dónde está una señal, como permite el artículo 10 de la Ley 11.723 para comentarios y críticas. Si sos titular de un contenido y querés que lo saquemos, escribinos.

Los enlaces a GitHub y a las fuentes de cada señal llevan a sitios que no controlamos, con sus propios términos y políticas.

### 10. Funcionamiento del sitio

Hacemos lo posible para que Ojito funcione siempre y para que el catálogo sea correcto, pero no podemos garantizarlo. Puede haber cortes, por ejemplo cuando GitHub no responde, y podemos cambiar o sacar funciones. Si decidimos cerrar Ojito, lo avisamos en el sitio con al menos 30 días de anticipación.

Nada de estos términos limita los derechos que te dan la Ley 24.240 de Defensa del Consumidor y el Código Civil y Comercial, ni la responsabilidad que nos corresponde por ley. Si alguna parte de estos términos fuera contraria a esas leyes, esa parte no se aplica y el resto sigue valiendo.

### 11. Cambios en estos términos

Si cambiamos estos términos, publicamos la versión nueva con su fecha. Si el cambio es importante, lo avisamos en el sitio al menos 15 días antes. Los cambios no se aplican hacia atrás.

### 12. Ley aplicable y reclamos

Estos términos se rigen por las leyes de Argentina. Si tenés un reclamo, podés escribirnos y te respondemos en un plazo de 10 días hábiles. También podés ir directo a los organismos de defensa del consumidor o a los tribunales de tu domicilio.

## Política de privacidad

*Borrador revisado por una IA el 14 de diciembre de 2026. No reemplaza la revisión de un abogado matriculado. Sigue la estructura de la política de UN/COVER. Lo que está entre corchetes depende de cómo se construya Ojito y hay que completarlo antes de publicar.*

**Política de privacidad de Ojito**

Última actualización: \[fecha de publicación\]

Esta política explica qué datos trata Ojito, para qué y qué podés hacer con ellos. Se rige por la Ley 25.326 de Protección de Datos Personales, su Decreto Reglamentario 1558/2001 y las normas de la Agencia de Acceso a la Información Pública.

En pocas palabras: para revisar un repo no te pedimos ningún dato. Solo tratamos datos personales si nos pedís una revisión y dejás tu mail, y los datos públicos de las cuentas de GitHub que aparecen en los resultados.

### 1. Responsable

El responsable de los datos es Mariano Fedel, con domicilio en La Plata, provincia de Buenos Aires, Argentina. Para cualquier consulta sobre tus datos, escribinos a \[ojito@marianofedel.com.ar\]. \[Las bases de datos de Ojito están inscriptas en el Registro Nacional de Bases de Datos Personales con el número X. Completar después de inscribirlas.\]

### 2. Qué datos tratamos

**Cuando revisás un repo.** Usamos el enlace que pegás para buscar el repo en GitHub. No te pedimos nombre, mail ni cuenta, y no guardamos quién pidió cada revisión. El servidor de Ojito no lee ni guarda tu dirección IP. \[Confirmar al publicar que el hosting tampoco guarda registros con la IP, o contarlo acá.\] \[No usamos cookies. Si se agregan métricas de uso, van a ser anónimas. Confirmar al construir.\]

**Cuando pedís una revisión.** Guardamos qué opción elegiste, lo que escribiste y, si lo dejás, tu mail. El mail es opcional.

**Datos de quienes publican repos.** Los resultados muestran algunos datos públicos de GitHub: el nombre de usuario de la cuenta que publicó el repo, cuándo se creó esa cuenta y datos del repo, como su historial de cambios. Cualquiera puede verlos en GitHub. Usamos solo los que hacen falta para las señales: no mostramos el nombre real, el mail, la ubicación ni la foto de perfil.

No pedimos ni tratamos datos sensibles.

### 3. Para qué los usamos

- Para revisar el repo que pediste y mostrarte el resultado.
- Para guardar ese resultado y mostrarlo en Ya analizados, así otras personas no repiten la revisión. Solo se guardan las revisiones que hace el servidor de Ojito, no las que se hacen desde tu navegador.
- Para leer tu pedido de revisión, corregir el catálogo si hace falta y, si dejaste tu mail, contarte qué decidimos.
- Para limitar el uso y prevenir abusos, con el control de Cloudflare que se explica en el punto 5.

**Por qué podemos tratarlos.** Tu mail y lo que escribís en un pedido de revisión, porque nos das tu consentimiento al enviarlo. Podés retirarlo cuando quieras y lo borramos. Los datos de las cuentas de GitHub, porque salen de una fuente de acceso público, un caso en el que el artículo 5 de la Ley 25.326 no pide consentimiento. No vendemos datos y Ojito no tiene publicidad. Tu mail nunca se usa para mandarte novedades ni nada que no sea la respuesta a tu pedido.

### 4. Qué es público

En Ya analizados cualquiera puede ver el nombre del repo y de la cuenta que lo publicó, el resultado, las señales que encontramos y la fecha de la revisión.

Nunca es público quién pidió una revisión, los pedidos de revisión ni tu mail.

### 5. Con quién compartimos datos

Para revisar un repo, primero nos fijamos si Ojito ya lo revisó en las últimas 24 horas. Si es así, te mostramos ese resultado y nadie le consulta nada a GitHub. Si no, tu navegador le consulta a GitHub directamente y sin cuenta, como cuando entrás a su sitio: GitHub recibe esas consultas con tu dirección IP y las trata según su propia política de privacidad. Si a tu conexión ya no le quedan consultas, la revisión la hace el servidor de Ojito con su propia cuenta, y GitHub ve que la consulta viene de Ojito, no de vos. Antes de usar el servidor, un control de Cloudflare llamado Turnstile confirma que sos una persona. Para eso Cloudflare trata datos técnicos de tu navegador, según su propia política de privacidad. Ojito no le pasa tu dirección IP.

Usamos estos proveedores para que el sitio funcione: \[completar cuando se elija dónde se aloja Ojito, por ejemplo el servicio de hosting, la base de datos y el envío de mails\]. Las tipografías y los íconos \[se sirven desde nuestro propio servidor / desde Google Fonts. Confirmar al construir\].

Los botones "Ver en GitHub" y los enlaces a las fuentes llevan a sitios con sus propias políticas.

Solo entregamos datos a otras personas si lo ordena un juez o lo exige la ley.

### 6. Transferencia internacional

&#91;Opción A, consentimiento.\] Algunos de nuestros proveedores, \[nombres\], guardan datos en \[Estados Unidos\], un país que la normativa argentina no considera con un nivel de protección adecuado. Por eso, si dejás tu mail en un pedido de revisión, te pedimos que aceptes de forma expresa que se guarde allí. Si no querés, podés enviar el pedido sin mail.

&#91;Opción B, cláusulas modelo.\] Nuestros proveedores en \[Estados Unidos\] firmaron con nosotros las cláusulas contractuales modelo aprobadas por la Agencia de Acceso a la Información Pública, que los obligan a cuidar tus datos como lo pide la ley argentina.

&#91;Elegir una opción al construir y borrar la otra.\]

### 7. Cuánto tiempo los conservamos

- Los resultados de cada repo, mientras el repo siga siendo público. Si se borra o pasa a privado, lo sacamos de Ya analizados.
- Tu mail, hasta que te respondemos, y como máximo 30 días desde que enviaste el pedido.
- Lo que escribiste en el pedido de revisión, sin tu mail, 12 meses, para saber por qué cambiamos una señal.
- &#91;Los registros técnicos, \[X\] días.\]

### 8. Seguridad

Usamos conexiones cifradas y solo Mariano Fedel tiene acceso a los pedidos de revisión. Ningún sistema es infalible: si pasa algo que afecte tus datos, lo vamos a avisar en el sitio y, si dejaste tu mail, por mail.

### 9. Tus derechos

Podés pedir acceso a tus datos, que los corrijamos, los actualicemos o los borremos, retirar tu consentimiento y saber si nuestras bases están inscriptas. Escribinos a \[ojito@marianofedel.com.ar\]. Respondemos los pedidos de acceso en 10 días corridos y el resto en 5 días hábiles. Podés pedir acceso gratis cada seis meses, salvo que tengas un interés legítimo para hacerlo antes (artículo 14, inciso 3, de la Ley 25.326).

Si publicaste un repo que aparece en Ojito, tenés los mismos derechos sobre los datos de tu cuenta que mostramos, y además podés pedir una revisión del resultado.

LA AGENCIA DE ACCESO A LA INFORMACIÓN PÚBLICA, en su carácter de Órgano de Control de la Ley N° 25.326, tiene la atribución de atender las denuncias y reclamos que interpongan quienes resulten afectados en sus derechos por incumplimiento de las normas vigentes en materia de protección de datos personales.

### 10. Menores de edad

Ojito no está pensado para recolectar datos de menores. Si tenés menos de 13 años, no dejes tu mail en un pedido de revisión. Si tenés entre 13 y 17, dejalo solo con el permiso de una persona adulta responsable. Si nos enteramos de que una persona menor de 13 dejó su mail, lo borramos.

### 11. Cambios en esta política

Si cambiamos esta política, publicamos la versión nueva con su fecha. Si el cambio es importante, lo avisamos en el sitio antes de que empiece a regir.

## Decisiones tomadas el 17 de diciembre de 2026

Mariano dejó estas decisiones a mi criterio. Son las que recomiendo, con el mismo aviso que el resto: es una revisión hecha por IA, no por un abogado matriculado.

- **“Es el repo oficial” en vez de “Es seguro”:** Ojito no puede asegurar que algo sea seguro, y esa palabra se lee como una garantía.
- **“Estrellas” en vez de “stars”:** Ojito habla en castellano. “Star” queda solo en la cabecera que copia a GitHub.
- **Sin foto de perfil en los resultados:** la señal usa el nombre de usuario y la antigüedad de la cuenta. La foto no suma nada y es un dato personal más.
- **Plazos:** el mail del pedido de revisión se borra al responder, y como máximo a los 30 días. El texto del pedido se guarda 12 meses, sin el mail. A los autores se les responde en 10 días hábiles, y los pedidos sobre datos de su cuenta se resuelven en 5 días hábiles.
- **Términos y Privacidad en dos páginas separadas**, como en UN/COVER.
- **Sin normas de la comunidad:** Ojito no publica nada que escriba la gente, y los pedidos de revisión son privados. Lo que haría falta ya está en Usos no permitidos de los Términos, donde sumé una línea sobre los pedidos de revisión. Si algún día Ojito suma comentarios o contenido público de usuarios, ahí sí conviene escribirlas.

## Qué falta antes de publicar los legales

Los textos de arriba no se pueden publicar tal cual. Faltan decisiones de construcción y una revisión profesional.

- [ ] Revisión de un abogado matriculado que sepa de protección de datos y defensa del consumidor. La revisión hecha por IA de abajo no la reemplaza, y deja una lista de preguntas para esa consulta.
- [ ] Elegir dónde se aloja Ojito, completar la lista de proveedores y decidir cómo se cubre la transferencia a Estados Unidos: casilla de consentimiento en el formulario o cláusulas modelo con el proveedor (Privacidad, apartado 6).
- [ ] Confirmar que el hosting no guarda registros con la dirección IP, o contarlo en Privacidad 2. El servidor de Ojito no la lee: limita el uso con el control de Cloudflare.
- [ ] Confirmar que no hay cookies ni métricas, o describir las que haya.
- [ ] Crear la casilla de contacto. Propuesta: ojito@marianofedel.com.ar, igual que uncover@ en UN/COVER.
- [ ] Inscribir las bases de Ojito (resultados públicos y pedidos de revisión) en el Registro Nacional de Bases de Datos Personales de la Agencia de Acceso a la Información Pública, y poner el número en Privacidad. Según esta revisión es probablemente obligatorio, porque Ya analizados publica datos de cuentas y va más allá del uso personal. Que lo confirme el abogado.
- [ ] Revisar las [Políticas de Uso Aceptable de GitHub](https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies), apartados 7 y 8. Dicen que la información de GitHub debe usarse según su Declaración de Privacidad, que no se puede usar para spam ni vender datos personales, y que hay que responder rápido los pedidos de baja. Ojito muestra el nombre y la antigüedad de cuentas de GitHub, así que conviene que el abogado lo mire.
- [ ] Poner la fecha de publicación en los dos textos.
- [ ] Sumar al formulario de Pedir una revisión el aviso corto de privacidad y un enlace a la leyenda de la Agencia (ver la tabla de cambios del lienzo).
- [ ] Buscar "Ojito" en el INPI (Instituto Nacional de la Propiedad Industrial) y, si está libre, evaluar registrar la marca. Ya existe un sitio llamado ojito.dev.

Fuentes leídas el 14 de diciembre de 2026: [Privacidad de UN/COVER](https://uncover.marianofedel.com.ar/legal/privacidad), [Términos de UN/COVER](https://uncover.marianofedel.com.ar/legal/terminos), [marianofedel.com.ar](https://marianofedel.com.ar/) y las Políticas de Uso Aceptable de GitHub.

## Revisión legal hecha por IA

*Esta revisión la hizo una IA (Claude) el 14 de diciembre de 2026, con el criterio que usaría un abogado en Argentina y leyendo las normas en sus fuentes oficiales. No es asesoramiento legal y no reemplaza a un abogado matriculado: puede haber fallos, normas de la provincia o interpretaciones que no estén acá. Los artículos del Código Civil y Comercial los leí en un sitio que reproduce el código, no en el texto oficial.*

Resultado general: los borradores siguen bien la estructura de UN/COVER, pero tenían varios problemas concretos que ya corregí. Los más importantes son la leyenda de la Agencia, el aviso al pedir el mail, la frase que excluía responsabilidad y la inscripción de la base, que probablemente sea obligatoria.

| Tema | Qué dice la norma | Qué cambié en el borrador |
| --- | --- | --- |
| Leyenda de la Agencia | La Resolución AAIP 14/2018 derogó la Disposición 10/2008 y fija, en su artículo 3, una leyenda textual que hay que mostrar en un lugar visible antes de juntar datos. | Privacidad 9 ahora tiene la leyenda palabra por palabra, en vez de mi resumen. |
| Aviso al pedir el mail | El artículo 6 de la Ley 25.326 pide avisar antes, en forma clara, para qué se usan los datos, quién es el responsable, si son obligatorios y qué derechos hay. | Escribí un aviso corto para el formulario de Pedir una revisión. Va en la tabla de cambios del lienzo. |
| Base legal del mail | El artículo 5 pide consentimiento libre, expreso e informado. El Decreto 1558/2001, artículo 5, dice que se puede retirar en cualquier momento. | Privacidad 3 dice que la base es tu consentimiento y que podés retirarlo. |
| Datos de cuentas de GitHub | El artículo 5, inciso 2 a, no pide consentimiento para datos de fuentes de acceso público irrestricto. El artículo 4 igual pide datos adecuados, no excesivos y para una finalidad compatible. | Privacidad 2 limita los datos a nombre de usuario y fecha de creación, y aclara lo que no mostramos. |
| Inscripción de la base | El artículo 21 obliga a inscribir las bases privadas destinadas a dar informes. El Decreto 1558/2001, artículo 1, dice que son las que exceden el uso personal, aunque la información circule gratis. | Ya analizados publica datos de cuentas para cualquiera. Dejé el número de inscripción entre corchetes en Privacidad 1. |
| Transferencia a Estados Unidos | El artículo 12 la prohíbe a países sin protección adecuada, y Estados Unidos no está en la lista de la Agencia. Se puede con consentimiento expreso (Decreto 1558/2001, artículo 12) o con cláusulas modelo (Resoluciones AAIP 198/2023 y 188/2026). | Privacidad 6 tiene las dos opciones redactadas para elegir una al construir. |
| Plazos de los derechos | Acceso en 10 días corridos (artículo 14) y corrección o borrado en 5 días hábiles (artículo 16). El decreto suma el derecho a saber si la base está inscripta. | Términos 6 separa la revisión del resultado (10 días hábiles) de los pedidos sobre datos de la cuenta (5 días hábiles). Privacidad 9 suma la inscripción. |
| Exclusión de responsabilidad | La Ley 24.240 incluye servicios gratuitos (artículo 1) y a quien los presta de manera profesional, aun ocasionalmente (artículo 2). Su artículo 37 y el artículo 1743 del Código Civil y Comercial invalidan las cláusulas que limitan la responsabilidad por daños. | Saqué del descargo largo "Ojito no se hace responsable…" y dejé qué hace y qué no hace. Términos 10 dice que una parte contraria a la ley no se aplica. |
| Tribunales | El artículo 2654 del Código Civil y Comercial deja elegir tribunal al consumidor y no admite pactar otro. | Términos 12 ya no pone "escribinos primero" como paso previo y nombra los tribunales de tu domicilio. |
| Fragmentos de README | El artículo 10 de la Ley 11.723 permite citar partes de una obra para comentarla o criticarla, solo lo indispensable y hasta mil palabras. | Términos 9 nombra ese artículo. |
| Honor de los autores | Los resultados públicos nombran cuentas y pueden leerse como acusaciones. La Ley 26.032 protege difundir información por internet, pero no cubre afirmar algo falso. | Términos 5 aclara que el resultado describe hechos comprobables y no acusa a nadie. "Es seguro" pasó a decir "Es el repo oficial". |
| Edad | La Ley 25.326 no fija una edad para consentir. | Privacidad 10 sigue el criterio de UN/COVER: menos de 13, no; de 13 a 17, con permiso de un adulto. |
| Identificación del proveedor | La Resolución 270/2020 pide nombre, domicilio y número de identificación tributaria a quien vende por internet. | Ojito es gratis y no vende nada, así que parece no aplicar. Queda para el abogado. |
| Políticas de GitHub | El apartado 7 permite a investigadores usar información pública que no sea personal. El 8 pide responder rápido los pedidos de baja. | Es un riesgo con el contrato de GitHub, no con la ley argentina. Queda para el abogado. |

**Lo que queda para el abogado:**

- Si Mariano es "proveedor" según la Ley 24.240 con un proyecto de portfolio gratis, y qué cambia si lo es.
- Si hay que inscribir una base o dos (resultados y pedidos de revisión), y con qué finalidad declararlas.
- El riesgo de reclamos por daños al honor según cómo se llaman los veredictos, y si conviene un derecho de respuesta visible en cada resultado.
- Si mostrar nombre de usuario y antigüedad de cuenta encaja en las políticas de GitHub para datos personales.
- La edad mínima para dejar el mail.
- Si la consulta directa a GitHub desde el navegador de la persona y el control de Cloudflare cuentan como transferencia internacional de Ojito o como un trato directo entre la persona y esos servicios.
- Si conviene mantener la promesa de avisar por mail si hay un incidente, que la ley no exige.
- El registro de la marca Ojito en el INPI.

Fuentes oficiales leídas el 14 de diciembre de 2026: [Ley 25.326](https://www.argentina.gob.ar/normativa/nacional/64790/texto), [Decreto 1558/2001](https://www.argentina.gob.ar/normativa/nacional/70368/texto), [Resolución AAIP 14/2018](https://www.argentina.gob.ar/normativa/nacional/norma-307621/texto), [Obligaciones de los responsables](https://www.argentina.gob.ar/aaip/datospersonales/responsables/obligaciones), [Transferencias internacionales](https://argentina.gob.ar/aaip/datospersonales/transferencias-internacionales), [Disposición 60/2016](https://www.argentina.gob.ar/normativa/nacional/267922/texto), [Resolución AAIP 188/2026](https://www.argentina.gob.ar/normativa/nacional/norma-432523/texto), [Ley 24.240](https://www.argentina.gob.ar/normativa/nacional/638/actualizacion), [Ley 11.723](https://www.argentina.gob.ar/normativa/nacional/norma-42755/texto), [Ley 26.032](https://www.argentina.gob.ar/normativa/nacional/ley-26032-107145), [Resolución 270/2020](https://www.argentina.gob.ar/normativa/nacional/norma-341933/texto) y las [Políticas de Uso Aceptable de GitHub](https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies). Código Civil y Comercial, artículos [1743](https://codigocivilonline.com.ar/articulo-1743/) y [2654](https://codigocivilonline.com.ar/articulo-2654/), en un sitio no oficial. No hay ley de datos nueva: los proyectos de reforma siguen sin sancionarse.

## Cambios de texto para las pantallas del lienzo

Estos cambios no se aplicaron al lienzo todavía: los toma la tarea del design system, que es la que está editando ese archivo.

| Pantalla | Dice hoy | Pasa a decir |
| --- | --- | --- |
| Inicio | (no hay aviso legal) | Debajo del campo: "Ojito es una ayuda, no una garantía. Al usarlo aceptás los Términos y privacidad." con enlace |
| Pie de cada resultado | Esto es una ayuda para decidir, no una garantía. Revisamos lo que se puede ver desde afuera del repo. | Ojito es una ayuda para decidir, no una garantía. Revisamos lo que se puede ver desde afuera del repo. |
| Sin señales y Resultado guardado, bajada | El auditor es una ayuda para decidir, no una garantía. | Ojito es una ayuda para decidir, no una garantía. |
| Sin señales, nota de Qué revisamos | El auditor es una ayuda para decidir, no una garantía. Si algo cambia en el repo, el resultado también puede cambiar. | Ojito es una ayuda para decidir, no una garantía. Si algo cambia en el repo, el resultado también puede cambiar. |
| Sin señales, Lo que no hacemos | No bajamos ni ejecutamos el código, y no abrimos los archivos para ver si funcionan. Por eso no podemos asegurar que sea seguro. | El descargo medio de esta pestaña |
| Es el repo oficial, bajada | Es de la cuenta verificada de la organización que lo publica. | Es de la cuenta verificada de la organización que lo publica, y no encontramos señales graves. |
| Revisiones y señales de estrellas | Ritmo de stars / Las stars crecieron de a poco | Ritmo de estrellas / Las estrellas crecieron de a poco |
| Pedir una revisión, ayuda del mail | Solo para avisarte qué decidimos. No lo usamos para nada más. | Solo para avisarte qué decidimos. Después lo borramos. |
| Términos y privacidad | Seis apartados en borrador y "Escribinos desde marianofedel.com.ar." | Los textos de esta pestaña, en dos páginas separadas: Términos y Privacidad, como en UN/COVER. El pie dice "Términos" y "Privacidad". Contacto: "Escribinos a ojito@marianofedel.com.ar" |
| Pedir una revisión, debajo del campo del mail | (no hay aviso de privacidad) | Tu mail es opcional. Lo usamos solo para contarte qué decidimos y lo borramos a los 30 días como máximo. Responsable: Mariano Fedel. Podés pedir verlo, corregirlo o borrarlo en ojito@marianofedel.com.ar. Más en Privacidad. (Reemplaza la ayuda del mail de la fila de arriba.) |
| Pedir una revisión, casilla (solo con la opción A de Privacidad 6) | (no hay) | Casilla sin marcar, visible solo si se escribe un mail: "Acepto que mi mail se guarde en servidores de \[proveedor\] en Estados Unidos." |
| Pie del sitio | (no hay) | Enlaces a Términos y Privacidad en todas las páginas. La leyenda de la Agencia va completa en Privacidad 9. |
| Es seguro, título | Es seguro: es el repo oficial | Es el repo oficial |
| Cabecera tipo GitHub del resultado | (si muestra la foto de perfil de la cuenta) | Sin foto de perfil: solo el nombre de usuario, con un ícono genérico de cuenta si hace falta. |

Textos nuevos que todavía no tienen pantalla, todos en Microcopy por estado:

- Analizando cuando tarda más de 20 segundos.
- Seis errores nuevos: enlace de una cuenta, repo no encontrado o privado, GitHub no responde, falla de Ojito, sin conexión y página que no existe.
- Tres vacíos de Ya analizados: búsqueda sin resultados, filtro sin resultados y el día del lanzamiento.
- Validaciones, envío y error del formulario de Pedir una revisión.
- Aviso antes de Ver en GitHub y aviso de Enlace copiado.
- Textos alternativos de las marcas de resultado y del ojo animado.
