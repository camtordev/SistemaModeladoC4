-- Modelo de datos del historial (Tabla 34). Los datos de estructura variable,
-- como la evidencia o las advertencias, se guardan en columnas JSONB.

CREATE TABLE analisis (
    id                  SERIAL PRIMARY KEY,
    nombre_proyecto     TEXT        NOT NULL,
    fecha               TIMESTAMPTZ NOT NULL DEFAULT now(),
    version_laravel     TEXT,
    version_php         TEXT,
    archivos_analizados INTEGER     NOT NULL,
    version_reglas      TEXT        NOT NULL,
    advertencias        JSONB       NOT NULL DEFAULT '[]',
    no_analizables      JSONB       NOT NULL DEFAULT '[]'
);

CREATE TABLE elemento (
    id          SERIAL PRIMARY KEY,
    analisis_id INTEGER NOT NULL REFERENCES analisis (id) ON DELETE CASCADE,
    nivel       SMALLINT NOT NULL CHECK (nivel IN (1, 2)),
    tipo        TEXT     NOT NULL CHECK (tipo IN ('sistema', 'persona', 'externo', 'contenedor')),
    nombre      TEXT     NOT NULL,
    tecnologia  TEXT,
    variante    TEXT,
    servicios   JSONB    NOT NULL DEFAULT '[]',
    opcional    BOOLEAN  NOT NULL DEFAULT FALSE,
    direccion   TEXT     NOT NULL DEFAULT 'saliente' CHECK (direccion IN ('saliente', 'entrante')),
    regla       TEXT     NOT NULL,
    evidencia   JSONB    NOT NULL DEFAULT '[]'
);

CREATE TABLE diagrama (
    id          SERIAL PRIMARY KEY,
    analisis_id INTEGER NOT NULL REFERENCES analisis (id) ON DELETE CASCADE,
    tipo        TEXT    NOT NULL CHECK (tipo IN ('contexto', 'contenedor')),
    UNIQUE (analisis_id, tipo)
);

CREATE TABLE version_diagrama (
    id          SERIAL PRIMARY KEY,
    diagrama_id INTEGER     NOT NULL REFERENCES diagrama (id) ON DELETE CASCADE,
    numero      INTEGER     NOT NULL,
    codigo      TEXT        NOT NULL,
    svg         TEXT        NOT NULL,
    origen      TEXT        NOT NULL CHECK (origen IN ('generado', 'editado')),
    fecha       TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (diagrama_id, numero)
);

CREATE INDEX elemento_analisis ON elemento (analisis_id);
