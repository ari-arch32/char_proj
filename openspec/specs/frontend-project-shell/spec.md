# frontend-project-shell Specification

## Purpose
TBD - created by archiving change start-project-core. Update Purpose after archive.
## Requirements
### Requirement: React frontend follows the standard application structure
The system SHALL provide a React frontend skeleton organized into assets, components, hooks, pages, services, utilities, and context modules so feature work can be added predictably.

#### Scenario: Frontend folders exist for shared concerns
- **WHEN** a contributor inspects the frontend source tree
- **THEN** they find the standard folders for reusable UI, route-level pages, API services, shared hooks, utilities, assets, and application state

#### Scenario: Route-level pages consume service abstractions
- **WHEN** a page needs backend data or submits an upload request
- **THEN** it does so through frontend service modules rather than embedding raw request logic in the page component

### Requirement: Frontend can start the initial upload workflow
The system SHALL include initial UI surfaces that let a user navigate the project shell and initiate the project upload flow against the backend bootstrap endpoints.

#### Scenario: User reaches the upload flow from the initial shell
- **WHEN** the frontend application loads
- **THEN** the user can navigate to a page or view that exposes the project upload action

#### Scenario: Upload workflow handles asynchronous status updates
- **WHEN** the user starts an upload
- **THEN** the frontend can connect to the job status stream and present progress, completion, or failure states based on SSE updates

