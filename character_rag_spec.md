# Character RAG Platform — Especificación Técnica

## 1. Visión general

Plataforma web que permite a los usuarios subir guiones prototipo de videojuegos y usarlos como base de conocimiento (RAG) para que una IA expanda personajes de manera contextualizada. El usuario sube los documentos, selecciona un personaje y especifica el modo de expansión deseado (diálogo, backstory, interacción con otro personaje, etc.).

---

## 2. Arquitectura del sistema

El sistema está organizado en cuatro capas:

```
┌─────────────────────────────────────────────────┐
│              Frontend — React SPA               │
│   Upload guiones · Browser personajes · Expand  │
└────────────────────┬────────────────────────────┘
                     │ HTTP / SSE
┌────────────────────▼────────────────────────────┐
│              Backend — FastAPI                  │
│         /upload · /characters · /expand         │
└──────────┬────────────────────────┬─────────────┘
           │                        │
┌──────────▼──────────┐  ┌──────────▼──────────────┐
│  Pipeline de        │  │  Motor de               │
│  ingesta (async)    │  │  generación             │
│                     │  │                         │
│  Parsear docs       │  │  Recuperar lore         │
│  Extraer personajes │  │  Armar prompt + modo    │
│  Chunk + vectorizar │  │  Llamar LLM (Claude)    │
│  Indexar en Milvus  │  │  Devolver expansión     │
└──────────┬──────────┘  └──────────┬──────────────┘
           │                        │
┌──────────▼────────────────────────▼─────────────┐
│                  Persistencia                   │
│  Milvus (vectors) · PostgreSQL · Object Storage │
└─────────────────────────────────────────────────┘
```

---

## 3. Stack tecnológico

| Capa | Tecnología | Justificación |
|---|---|---|
| Frontend | React + Vite | SPA liviana, EventSource API nativa |
| Backend | FastAPI (Python) | Async nativo, integración directa con ARQ |
| Cola de tareas | ARQ + Redis | Async-native, sin overhead de Celery |
| Pub/Sub | Redis Pub/Sub | Mismo Redis de la cola, bridge Worker → SSE |
| Vector store | Milvus (standalone) | Conocido del equipo, colecciones por proyecto |
| Metadata DB | PostgreSQL | Proyectos, personajes, jobs |
| Object storage | MinIO (local) / S3 | Archivos originales de guiones |
| LLM | Claude API (claude-sonnet-4-20250514) | Generación de expansiones |
| Embeddings | text-embedding-3-small (OpenAI) | Vectorización de chunks |

---

## 4. Modelo de datos

### Entidades principales

```
Project
  id          UUID PK
  name        TEXT
  description TEXT
  created_at  TIMESTAMP

Character
  id          UUID PK
  project_id  UUID FK → Project
  name        TEXT
  metadata    JSONB   -- rol, trasfondo extraído, tags

Script
  id          UUID PK
  project_id  UUID FK → Project
  filename    TEXT
  storage_key TEXT    -- path en object storage
  uploaded_at TIMESTAMP

IngestionJob
  id          UUID PK
  script_id   UUID FK → Script
  status      ENUM(pending, processing, complete, failed)
  character_count INT
  error_msg   TEXT
  created_at  TIMESTAMP
  finished_at TIMESTAMP
```

### Colecciones Milvus

Una colección por proyecto: `chunks_{project_id}`

Campos por documento:
- `id` — UUID del chunk
- `character_id` — FK al personaje
- `script_id` — origen del chunk
- `text` — contenido del chunk
- `embedding` — vector float[1536] (te-3-small)

---

## 5. API — Endpoints

### Proyectos y personajes

```
POST   /projects                  Crear proyecto
GET    /projects                  Listar proyectos
GET    /projects/{id}/characters  Listar personajes del proyecto
```

### Ingesta (async)

```
POST   /projects/{id}/upload
```

**Request:** `multipart/form-data` con el archivo (PDF, DOCX, TXT).

**Response inmediata (200):**
```json
{ "job_id": "abc123" }
```

El endpoint encola el job y devuelve sin bloquear.

```
GET    /jobs/{job_id}/sse
```

Endpoint SSE. El cliente abre un `EventSource` y espera. Cuando el Worker termina y publica en Redis Pub/Sub, FastAPI emite el evento y cierra el stream.

**Evento emitido:**
```json
{ "status": "complete", "character_count": 4 }
```

### Generación

```
POST   /projects/{id}/expand
```

**Request body:**
```json
{
  "character_id": "uuid-del-personaje",
  "mode": "dialogue",
  "context": "El personaje acaba de perder a su compañero en batalla",
  "top_k": 5
}
```

**Response:**
```json
{
  "character": "Nombre del personaje",
  "expansion": "Texto generado por el LLM...",
  "sources": ["chunk_id_1", "chunk_id_2"]
}
```

---

## 6. Pipeline de ingesta (detalle)

El pipeline corre dentro del Worker Service (proceso ARQ separado).

### Pasos

1. **Parsear documento** — extraer texto plano según tipo de archivo (PyMuPDF para PDF, python-docx para DOCX, UTF-8 para TXT).

2. **Extraer personajes** — llamada al LLM con el texto completo para detectar personajes y sus metadatos básicos (nombre, rol, rasgos). El LLM devuelve JSON estructurado. Los personajes se insertan en PostgreSQL bajo el proyecto correspondiente.

3. **Chunking** — estrategia basada en personaje: se divide el texto en chunks de ~400 tokens con 50 tokens de overlap. Cada chunk se taguea con el/los `character_id` que menciona.

4. **Vectorización** — cada chunk se embedea con `text-embedding-3-small` de OpenAI.

5. **Indexado** — los chunks (texto + vector + metadata) se insertan en la colección Milvus del proyecto.

6. **Notificación** — el Worker publica `{"status": "complete", "character_count": N}` en el canal Redis `job:{job_id}`.

### Flujo async (Upload → SSE)

```
Frontend                  FastAPI              Redis         Worker
   │                         │                   │              │
   │── POST /upload ─────────►│                   │              │
   │                         │── enqueue(job) ───►│              │
   │◄── { job_id } ──────────│                   │              │
   │                         │                   │◄─ consume ───│
   │── EventSource /sse/{id} ►│                   │              │
   │  [conexión abierta]      │◄── subscribe ─────│              │
   │                         │                   │   procesar   │
   │                         │                   │◄─ pub 'done'─│
   │◄── SSE event ───────────│◄── pub/sub msg ───│              │
   │  [cierra EventSource]    │                   │              │
```

---

## 7. Motor de generación (detalle)

### Modos de expansión disponibles

| Modo | Descripción |
|---|---|
| `dialogue` | Diálogo del personaje en una situación dada |
| `backstory` | Expansión del trasfondo o historia pasada |
| `inner_monologue` | Pensamientos internos del personaje |
| `interaction` | Interacción con otro personaje del mismo proyecto |
| `scene_writing` | Escritura de escena en estilo del universo |
| `free` | El usuario define libremente el tipo de expansión |

### Construcción del prompt

```
[SYSTEM]
Sos {character_name}, un personaje del universo {project_name}.
A continuación encontrás fragmentos del guión que definen tu personalidad,
historia y manera de hablar. Usá este contexto como base y no te salgas de él.

[CONTEXT — recuperado del RAG, top_k chunks por character_id]
{chunk_1}
{chunk_2}
...

[USER]
Modo: {mode}
Contexto de la situación: {user_context}
```

### RAG retrieval

- Query: se embedea `"{mode}: {user_context}"` con te-3-small.
- Búsqueda en Milvus filtrada por `character_id`.
- Se recuperan los `top_k` chunks más cercanos (default 5).

---

## 8. Estructura de directorios sugerida

```
character-rag/
├── backend/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── projects.py
│   │   │   ├── upload.py
│   │   │   ├── sse.py
│   │   │   └── expand.py
│   │   └── dependencies.py
│   ├── workers/
│   │   ├── arq_worker.py
│   │   └── ingestion/
│   │       ├── parser.py
│   │       ├── extractor.py
│   │       ├── chunker.py
│   │       └── indexer.py
│   ├── services/
│   │   ├── milvus_service.py
│   │   ├── llm_service.py
│   │   └── embedding_service.py
│   ├── models/
│   │   └── db.py          -- SQLAlchemy models
│   ├── main.py
│   └── config.py
├── frontend/
│   └── src/
│       ├── components/
│       │   ├── UploadPanel.jsx
│       │   ├── CharacterBrowser.jsx
│       │   └── ExpansionPanel.jsx
│       └── hooks/
│           └── useJobSSE.js
├── docker-compose.yml     -- Redis, Milvus, PostgreSQL, MinIO
└── README.md
```

---

## 9. Variables de entorno

```env
# LLM
ANTHROPIC_API_KEY=

# Embeddings
OPENAI_API_KEY=

# Redis
REDIS_URL=redis://localhost:6379

# PostgreSQL
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/characterrag

# Milvus
MILVUS_HOST=localhost
MILVUS_PORT=19530

# Object Storage (MinIO)
S3_ENDPOINT=http://localhost:9000
S3_ACCESS_KEY=
S3_SECRET_KEY=
S3_BUCKET=scripts
```

---

## 10. Docker Compose (servicios de infraestructura)

```yaml
services:
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]

  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: characterrag
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    ports: ["5432:5432"]

  milvus:
    image: milvusdb/milvus:v2.4.0
    ports: ["19530:19530", "9091:9091"]
    volumes:
      - milvus_data:/var/lib/milvus

  minio:
    image: minio/minio
    command: server /data
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    ports: ["9000:9000"]

volumes:
  milvus_data:
```

---

*Documento generado como referencia de arquitectura para implementación con agentes de IA.*
