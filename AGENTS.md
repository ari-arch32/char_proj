# Repository Guidelines

## Project Structure & Module Organization
This repository is currently spec-first. Root documents define the product and architecture: `character_rag_spec.md` is the main technical spec, and `character_rag_arquitectura.svg` is the system diagram. Feature work lives under `features/`; for example, `features/c-001/feature.md` describes the initial backend and frontend structure to implement. OpenSpec configuration lives in `openspec/config.yaml`.

When application code is added, follow the module layout defined in `features/c-001/feature.md`:
- Backend: `src/controllers`, `src/services`, `src/repositories`, `src/utils`, `src/routers`
- Frontend: `assets`, `components`, `hooks`, `pages`, `services`, `utils`, `context`

## Build, Test, and Development Commands
No executable app, package manifest, or test runner is committed yet. For now, contributor work is document- and spec-driven:
- `rg --files .` lists tracked project files quickly
- `sed -n '1,200p' character_rag_spec.md` reviews the main spec
- `sed -n '1,200p' features/c-001/feature.md` reviews the active feature brief
- `cd backend && pip install -e .[dev]` installs the backend app and development dependencies
- `cd backend && pytest` runs backend tests
- `cd backend && DATABASE_URL=postgresql+psycopg://postgres:postgres@127.0.0.1:5432/character_rag alembic upgrade head` applies database migrations

If you introduce a runnable backend or frontend, add the corresponding commands to this file and keep them deterministic, such as `npm test`, `vite`, or `pytest`.

## Coding Style & Naming Conventions
Match the repository’s current conventions:
- Use clear, small modules aligned to the directory responsibilities above
- Prefer lowercase, descriptive file names such as `character_service.py` or `project-router.ts`
- Keep DTO/controller boundaries explicit to avoid leaking internal data
- Write Markdown specs with short sections, direct language, and concrete examples

Use formatter and linter defaults once tooling is added; document them in the same change.

## Testing Guidelines
There is no test suite configured yet. When adding code, include tests in the same change:
- Backend tests should mirror `src/` structure
- Frontend tests should live near components or under a dedicated `tests/` directory
- Name tests after behavior, for example `test_expand_returns_sources` or `CharacterList.test.tsx`

Backend persistence changes should include model or migration coverage under `backend/tests/`.

## Commit & Pull Request Guidelines
Git history is not available in this workspace, so no established commit convention can be inferred. Until one exists, use short imperative commit messages, such as `Add FastAPI project skeleton`.

Pull requests should include:
- A concise summary of the change
- Linked feature or spec path, such as `features/c-001/feature.md`
- Updated docs/specs when behavior or structure changes
- Screenshots or API examples when UI or contract changes are introduced
