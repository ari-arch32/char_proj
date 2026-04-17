# ingestion-job-streaming Specification

## Purpose
TBD - created by archiving change start-project-core. Update Purpose after archive.
## Requirements
### Requirement: Upload requests create asynchronous ingestion jobs
The system SHALL accept project upload requests through a non-blocking API boundary that returns a job identifier immediately and defers ingestion processing to an asynchronous workflow.

#### Scenario: Upload endpoint returns a job identifier
- **WHEN** a client submits a valid script upload for a project
- **THEN** the API responds without waiting for ingestion completion and includes a job identifier in the response

#### Scenario: Upload endpoint preserves asynchronous contract
- **WHEN** ingestion work requires parsing or downstream processing
- **THEN** the request lifecycle ends after job creation and does not hold the client connection open for the full ingestion duration

### Requirement: Job status is observable through Server-Sent Events
The system SHALL expose an SSE endpoint for ingestion jobs so clients can subscribe to completion or failure updates using the job identifier returned by the upload flow.

#### Scenario: Client subscribes to a job stream
- **WHEN** a client opens the job status SSE endpoint for an existing job
- **THEN** the server keeps the stream open until a terminal job update is available

#### Scenario: Terminal job update is emitted
- **WHEN** ingestion finishes successfully or fails
- **THEN** the SSE endpoint emits a terminal event containing the job status and relevant summary fields before closing the stream

