# Modelo de datos — PostgreSQL

## Diagrama de entidades

```
project ──< character ──< expansion_log
   │                            │
   └──< script ──< ingestion_job
           │
           └──< character_script >── character
```

Relaciones:
- Un `project` tiene muchos `character` y muchos `script`.
- Un `character` puede aparecer en muchos `script` (y viceversa) a través de `character_script`.
- Cada `script` tiene exactamente un `ingestion_job` asociado.
- Cada llamada al motor de generación genera un registro en `expansion_log`.

---

## Enums

```sql
CREATE TYPE ingestion_status AS ENUM (
  'pending',
  'processing',
  'complete',
  'failed'
);

CREATE TYPE expansion_mode AS ENUM (
  'dialogue',
  'backstory',
  'inner_monologue',
  'interaction',
  'scene_writing',
  'free'
);
```

---

## Tablas

### `project`

Unidad raíz del sistema. Representa un universo de videojuego.

```sql
CREATE TABLE project (
  id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  name        TEXT        NOT NULL,
  description TEXT,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

| Columna | Tipo | Notas |
|---|---|---|
| `id` | UUID PK | Generado automáticamente |
| `name` | TEXT NOT NULL | Nombre del universo / juego |
| `description` | TEXT | Descripción libre del proyecto |
| `created_at` | TIMESTAMPTZ | Fecha de creación |
| `updated_at` | TIMESTAMPTZ | Actualizado por trigger en cada UPDATE |

**Índices:** ninguno adicional, solo PK.

---

### `character`

Personaje extraído de uno o más guiones dentro de un proyecto.

```sql
CREATE TABLE character (
  id                 UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id         UUID        NOT NULL REFERENCES project(id) ON DELETE CASCADE,
  name               TEXT        NOT NULL,
  role               TEXT,
  background_summary TEXT,
  traits             JSONB       NOT NULL DEFAULT '[]',
  created_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

| Columna | Tipo | Notas |
|---|---|---|
| `id` | UUID PK | |
| `project_id` | UUID FK → project | CASCADE delete |
| `name` | TEXT NOT NULL | Nombre del personaje tal como aparece en el guión |
| `role` | TEXT | Ej: "protagonista", "antagonista", "personaje secundario" |
| `background_summary` | TEXT | Párrafo corto generado por el LLM durante la ingesta |
| `traits` | JSONB | Array de strings: `["impulsivo", "leal", "sarcástico"]` |
| `created_at` | TIMESTAMPTZ | |

**Índices:**
```sql
CREATE INDEX idx_character_project_id ON character(project_id);
CREATE INDEX idx_character_traits ON character USING gin(traits);
```

---

### `script`

Documento fuente subido por el usuario.

```sql
CREATE TABLE script (
  id                UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id        UUID        NOT NULL REFERENCES project(id) ON DELETE CASCADE,
  original_filename TEXT        NOT NULL,
  storage_key       TEXT        NOT NULL UNIQUE,
  mime_type         TEXT        NOT NULL,
  file_size_bytes   INTEGER     NOT NULL,
  uploaded_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

| Columna | Tipo | Notas |
|---|---|---|
| `id` | UUID PK | |
| `project_id` | UUID FK → project | CASCADE delete |
| `original_filename` | TEXT NOT NULL | Nombre original del archivo |
| `storage_key` | TEXT NOT NULL UNIQUE | Path en object storage (MinIO/S3) |
| `mime_type` | TEXT NOT NULL | `application/pdf`, `text/plain`, etc. |
| `file_size_bytes` | INTEGER NOT NULL | Tamaño en bytes |
| `uploaded_at` | TIMESTAMPTZ | |

**Índices:**
```sql
CREATE INDEX idx_script_project_id ON script(project_id);
```

---

### `character_script`

Tabla de unión muchos-a-muchos entre `character` y `script`. Un personaje puede aparecer en múltiples guiones, y un guión puede referenciar múltiples personajes.

```sql
CREATE TABLE character_script (
  character_id UUID NOT NULL REFERENCES character(id) ON DELETE CASCADE,
  script_id    UUID NOT NULL REFERENCES script(id) ON DELETE CASCADE,

  PRIMARY KEY (character_id, script_id)
);
```

| Columna | Tipo | Notas |
|---|---|---|
| `character_id` | UUID FK → character | Parte del PK compuesto |
| `script_id` | UUID FK → script | Parte del PK compuesto |

**Índices:**
```sql
CREATE INDEX idx_character_script_script_id ON character_script(script_id);
```
> El índice en `character_id` ya está cubierto por el PK compuesto. Se agrega uno en `script_id` para consultas inversas (listar personajes de un script dado).

---

### `ingestion_job`

Registro del procesamiento asíncrono de un script. Existe exactamente un job por script.

```sql
CREATE TABLE ingestion_job (
  id              UUID             PRIMARY KEY DEFAULT gen_random_uuid(),
  script_id       UUID             NOT NULL UNIQUE REFERENCES script(id) ON DELETE CASCADE,
  status          ingestion_status NOT NULL DEFAULT 'pending',
  character_count INTEGER,
  error_msg       TEXT,
  created_at      TIMESTAMPTZ      NOT NULL DEFAULT now(),
  started_at      TIMESTAMPTZ,
  finished_at     TIMESTAMPTZ
);
```

| Columna | Tipo | Notas |
|---|---|---|
| `id` | UUID PK | También usado como `job_id` en el endpoint SSE |
| `script_id` | UUID FK → script UNIQUE | Relación 1:1 con `script` |
| `status` | ingestion_status | `pending → processing → complete / failed` |
| `character_count` | INTEGER | Poblado al completarse. NULL si falló |
| `error_msg` | TEXT | Mensaje de error si `status = 'failed'` |
| `created_at` | TIMESTAMPTZ | Momento del enqueue |
| `started_at` | TIMESTAMPTZ | Momento en que el worker tomó el job |
| `finished_at` | TIMESTAMPTZ | Momento de finalización (éxito o error) |

**Índices:**
```sql
CREATE INDEX idx_ingestion_job_status ON ingestion_job(status)
  WHERE status IN ('pending', 'processing');
```
> Índice parcial: solo indexa los estados activos, que son los que se consultan en el worker polling de ARQ.

---

### `expansion_log`

Historial de todas las expansiones generadas. Permite auditoría, métricas de uso de tokens y replay.

```sql
CREATE TABLE expansion_log (
  id            UUID           PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id    UUID           NOT NULL REFERENCES project(id) ON DELETE CASCADE,
  character_id  UUID           NOT NULL REFERENCES character(id) ON DELETE CASCADE,
  mode          expansion_mode NOT NULL,
  user_context  TEXT           NOT NULL,
  response      TEXT           NOT NULL,
  input_tokens  INTEGER        NOT NULL,
  output_tokens INTEGER        NOT NULL,
  created_at    TIMESTAMPTZ    NOT NULL DEFAULT now()
);
```

| Columna | Tipo | Notas |
|---|---|---|
| `id` | UUID PK | |
| `project_id` | UUID FK → project | Para filtrar historial por proyecto |
| `character_id` | UUID FK → character | Para filtrar historial por personaje |
| `mode` | expansion_mode | Modo usado en la generación |
| `user_context` | TEXT NOT NULL | El texto ingresado por el usuario |
| `response` | TEXT NOT NULL | El texto generado por el LLM |
| `input_tokens` | INTEGER NOT NULL | Tokens enviados (prompt + contexto RAG) |
| `output_tokens` | INTEGER NOT NULL | Tokens generados |
| `created_at` | TIMESTAMPTZ | |

**Índices:**
```sql
CREATE INDEX idx_expansion_log_character_id ON expansion_log(character_id);
CREATE INDEX idx_expansion_log_project_created ON expansion_log(project_id, created_at DESC);
```

---

## Trigger: `updated_at` automático

```sql
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_project_updated_at
  BEFORE UPDATE ON project
  FOR EACH ROW EXECUTE FUNCTION set_updated_at();
```

---

## Script de creación completo (orden correcto)

```sql
-- Enums
CREATE TYPE ingestion_status AS ENUM ('pending', 'processing', 'complete', 'failed');
CREATE TYPE expansion_mode AS ENUM ('dialogue', 'backstory', 'inner_monologue', 'interaction', 'scene_writing', 'free');

-- Tablas base
CREATE TABLE project ( ... );
CREATE TABLE character ( ... );
CREATE TABLE script ( ... );

-- Tablas dependientes
CREATE TABLE character_script ( ... );
CREATE TABLE ingestion_job ( ... );
CREATE TABLE expansion_log ( ... );

-- Índices
-- (ver cada tabla)

-- Trigger
CREATE OR REPLACE FUNCTION set_updated_at() ...
CREATE TRIGGER trg_project_updated_at ...
```

> Para migraciones se recomienda usar **Alembic** (integrado con SQLAlchemy async). El orden de creación respeta las dependencias FK.

---

## Notas de diseño

**`character_script` vs FK directa:** Se eligió la tabla de unión porque un personaje puede extraerse de múltiples guiones del mismo proyecto. El Worker la pobla durante la ingesta al detectar qué personajes menciona cada fragmento del documento.

**`expansion_log.response` como TEXT:** Se almacena el texto completo de la respuesta para permitir replay y auditoría sin necesidad de re-generar. Para volúmenes altos, evaluar mover a object storage y guardar solo la clave.

**UUIDs sobre serial:** Se usa `gen_random_uuid()` (PostgreSQL 13+) para evitar colisiones en futuros escenarios multi-instancia y para que los IDs sean opacos en la API.

**`ingestion_job.id` como `job_id` de SSE:** El endpoint `/jobs/{job_id}/sse` usa directamente el UUID del `ingestion_job` como identificador del canal Redis Pub/Sub: `job:{ingestion_job.id}`.
