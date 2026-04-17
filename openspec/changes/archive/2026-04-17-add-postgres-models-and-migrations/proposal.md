## Why

The project now has an initial backend/frontend skeleton, but it still lacks the PostgreSQL persistence layer required to store projects, scripts, ingestion jobs, characters, and expansion history. This change is needed now because the schema for that data model is already defined in `features/c-002/data_model_postgres.md`, and future ingestion and expansion work depends on a stable relational contract and repeatable database migrations.

## What Changes

- Add the PostgreSQL persistence capability for the backend using SQLAlchemy models that represent the documented schema.
- Add Alembic migration setup and the initial migration that creates enums, tables, indexes, and the `updated_at` trigger defined for PostgreSQL.
- Define the backend database conventions for one-to-many and many-to-many relationships, JSONB trait storage, and the one-to-one script-to-ingestion-job mapping.
- Align the database layer with the existing async backend stack so later repository and service work can depend on stable model names and migration history.

## Capabilities

### New Capabilities
- `postgres-persistence-models`: Define the PostgreSQL schema contract, ORM model expectations, and migration requirements for projects, scripts, characters, ingestion jobs, and expansion logs.

### Modified Capabilities
- None.

## Impact

- Affects backend persistence code under the API project, especially model and database bootstrap modules.
- Introduces Alembic configuration and migration files as part of the backend development workflow.
- Establishes the relational and enum contracts that future ingestion, character extraction, and expansion features will persist against.
