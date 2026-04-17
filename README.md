# Character RAG Platform

This repository now includes a runnable thin-slice bootstrap for the Character RAG platform:

- `backend/` contains the FastAPI service with layered modules for routers, controllers, services, repositories, and utilities.
- `backend/src/app/models/` contains the PostgreSQL ORM models and shared SQLAlchemy metadata used by Alembic migrations.
- `frontend/` contains the React/Vite shell with reusable UI, service wrappers, hooks, and an SSE-driven upload status view.
- `openspec/changes/start-project-core/` captures the proposal, design, specs, and tasks behind the current bootstrap change.

## Local Development

Backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn app.main:app --reload
```

Database migrations:

```bash
cd backend
export DATABASE_URL=postgresql+psycopg://postgres:postgres@127.0.0.1:5432/character_rag
alembic upgrade head
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Set `VITE_API_BASE_URL=http://127.0.0.1:8000` if the frontend is not using the default backend address.

## Tests

Backend:

```bash
cd backend
pytest
```

Frontend:

```bash
cd frontend
npm test
```

## Database Notes

- The PostgreSQL schema lives in `backend/src/app/models/entities.py`.
- Alembic configuration lives under `backend/alembic/` with the initial revision in `backend/alembic/versions/`.
- The migration expects PostgreSQL and creates the `pgcrypto` extension so `gen_random_uuid()` is available.
