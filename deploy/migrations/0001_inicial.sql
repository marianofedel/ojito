-- Ojito · base de datos D1 (propuesta)
-- Nada de esta base guarda quién pidió un análisis: ni IP, ni navegador, ni cookies.

-- Un resultado por repo; un análisis nuevo reemplaza al anterior.
CREATE TABLE resultados (
  repo          TEXT PRIMARY KEY,          -- "dueño/nombre" en minúsculas
  nombre        TEXT NOT NULL,             -- como lo escribe GitHub, para mostrarlo
  veredicto     TEXT NOT NULL,             -- sin, oficial, duda, no, parecido, alerta, parcial
  graves        INTEGER NOT NULL DEFAULT 0,
  leves         INTEGER NOT NULL DEFAULT 0,
  resultado     TEXT NOT NULL,             -- JSON de evaluate(): señales, revisiones y datos
  vista         TEXT NOT NULL,             -- JSON con lo que muestra la tarjeta del repo
  catalogo      TEXT NOT NULL,             -- versión del catálogo de señales usada
  analizado_en  TEXT NOT NULL,             -- fecha ISO, UTC
  revisado_en   TEXT,                      -- cuando una persona lo revisó a pedido del autor
  nota_revision TEXT,
  oculto        INTEGER NOT NULL DEFAULT 0 -- 1 = sacado de Ya analizados a pedido del autor
);
CREATE INDEX resultados_fecha ON resultados (oculto, analizado_en DESC);

-- Pedidos de revisión de los autores.
CREATE TABLE pedidos_revision (
  id                      INTEGER PRIMARY KEY AUTOINCREMENT,
  repo                    TEXT NOT NULL,
  mensaje                 TEXT,            -- se borra a los 12 meses
  email                   TEXT,            -- se borra al responder o a los 30 días
  consiente_transferencia INTEGER NOT NULL DEFAULT 0, -- casilla de transferencia a EE.UU. (Privacidad 6)
  creado_en               TEXT NOT NULL,
  respondido_en           TEXT
);
CREATE INDEX pedidos_fecha ON pedidos_revision (creado_en);

-- Estado interno: cuántas consultas le quedan al token de GitHub y cuándo se renuevan.
CREATE TABLE estado (
  clave TEXT PRIMARY KEY,
  valor TEXT NOT NULL
);
