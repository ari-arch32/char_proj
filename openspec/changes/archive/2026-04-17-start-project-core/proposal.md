## Why

The repository defines the Character RAG platform at the architecture level, but it does not yet contain the executable project skeleton needed to begin implementation. This change establishes the first backend and frontend foundations so future ingestion and expansion work can land on a consistent structure.

## What Changes

- Scaffold the FastAPI backend with routers, controllers, services, repositories, and utility modules aligned to the feature brief.
- Add the initial asynchronous upload and job-status streaming flow, including the SSE endpoint boundary required by the platform design.
- Scaffold the React frontend with standard application folders and the first views and service layer needed to interact with the backend.
- Define the initial contracts and developer-facing structure for project bootstrap so later feature work can extend them without reorganizing the codebase.

## Capabilities

### New Capabilities
- `backend-project-bootstrap`: Bootstrap the FastAPI service structure and initial API surface for projects, uploads, and jobs.
- `ingestion-job-streaming`: Provide asynchronous ingestion job handling boundaries and an SSE status stream contract.
- `frontend-project-shell`: Bootstrap the React application structure and initial pages/services for project and upload workflows.

### Modified Capabilities
- None.

## Impact

- Adds the first application code under backend `src/` modules and frontend React directories.
- Establishes initial API contracts for upload and SSE job notifications.
- Creates the structural baseline for future Redis, ARQ, vector store, and LLM integrations.
