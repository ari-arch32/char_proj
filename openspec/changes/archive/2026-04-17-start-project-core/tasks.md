## 1. Backend Bootstrap

- [x] 1.1 Create the backend application skeleton with `src/controllers`, `src/services`, `src/repositories`, `src/utils`, and `src/routers`
- [x] 1.2 Wire the FastAPI app entrypoint and register initial routes for projects, project characters, uploads, and job status streaming
- [x] 1.3 Add request and response DTOs plus controller mappings so transport models stay separate from service-layer objects

## 2. Async Upload And SSE Flow

- [x] 2.1 Implement the initial upload service boundary that creates and returns ingestion job identifiers without blocking on processing
- [x] 2.2 Add the job status SSE endpoint and the service/repository interfaces needed to publish terminal job updates
- [x] 2.3 Provide a local placeholder or in-memory implementation for job lifecycle updates until Redis and ARQ adapters are introduced

## 3. Frontend Bootstrap

- [x] 3.1 Create the React application structure with `assets`, `components`, `hooks`, `pages`, `services`, `utils`, and `context`
- [x] 3.2 Build the initial project shell and upload view that call backend services through dedicated frontend API modules
- [x] 3.3 Implement frontend SSE handling for upload job status and show loading, success, and failure states in the UI

## 4. Verification And Documentation

- [x] 4.1 Add baseline tests or smoke checks for backend routes, DTO boundaries, and frontend upload flow behavior
- [x] 4.2 Update repository documentation with local run instructions and any new tooling or dependency assumptions introduced by the scaffold
