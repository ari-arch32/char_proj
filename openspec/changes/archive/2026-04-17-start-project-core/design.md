## Context

The repository currently contains product and architecture documents but no runnable backend or frontend code. The first implementation step needs a stable project skeleton that mirrors the responsibilities described in `features/c-001/feature.md` and the platform contracts described in `character_rag_spec.md`, especially the upload flow and SSE-based job status notifications.

## Goals / Non-Goals

**Goals:**
- Establish a FastAPI backend structure with clear controller, service, repository, router, and utility boundaries.
- Define the initial HTTP and SSE surfaces needed for project creation, uploads, and job updates.
- Establish a React application shell with reusable folders for pages, components, services, and shared state.
- Make the bootstrap small enough that later Redis, ARQ, PostgreSQL, and Milvus integrations can plug into stable interfaces.

**Non-Goals:**
- Implement full ingestion, embedding generation, vector indexing, or LLM expansion logic.
- Finalize production deployment, authentication, or persistence infrastructure.
- Build complete UI polish beyond the minimum views needed to exercise the initial flow.

## Decisions

Use a layered backend structure in `src/` with routers delegating to controllers and controllers delegating to services. This keeps HTTP and DTO concerns separate from business logic and repositories, which matches the feature brief and makes later async job orchestration easier. The alternative was a flatter FastAPI layout, but that would make later refactoring noisier once integrations arrive.

Define upload and job-status streaming as explicit API boundaries now, even if the initial implementation uses placeholders or in-memory behavior. This preserves the platform contract described in the architecture spec and allows the frontend to be developed against stable endpoints before Redis and ARQ are fully wired.

Bootstrap the frontend using the standard React folder layout from the feature brief. Pages own route-level composition, services own API interaction, and shared components/hooks stay reusable. The alternative was feature-sliced folders, but the repository already names the expected standard layout, so matching that reduces ambiguity for contributors.

## Risks / Trade-offs

- Incomplete infrastructure integration → Keep repository and service interfaces narrow so external dependencies can replace placeholders without breaking route contracts.
- Early API contracts may evolve → Limit the first change to project bootstrap and job status boundaries, leaving detailed ingestion payloads for later changes.
- Frontend scaffolding may outpace backend behavior → Use typed service wrappers and explicit placeholder states so missing backend pieces are visible rather than hidden.

## Migration Plan

Create backend and frontend skeletons first, then layer in concrete infrastructure adapters behind repository interfaces. Because this is an initial bootstrap change, rollback is straightforward: remove the scaffolded modules and revert the newly introduced route contracts if the design direction changes.

## Open Questions

- Whether the first bootstrap should include local Docker or compose files for Redis/PostgreSQL/MinIO.
- Whether the frontend and backend should live in separate top-level directories or a shared monorepo layout under the repository root.
- Whether the initial job streaming implementation should use an in-memory stub or wire Redis Pub/Sub immediately.
