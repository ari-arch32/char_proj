# postgres-persistence-models Specification

## Purpose
TBD - created by archiving change add-postgres-models-and-migrations. Update Purpose after archive.
## Requirements
### Requirement: Backend persistence models cover the documented PostgreSQL schema
The system SHALL define backend persistence models for `project`, `character`, `script`, `character_script`, `ingestion_job`, and `expansion_log` that map to the schema documented in `features/c-002/data_model_postgres.md`.

#### Scenario: Core entities are represented in the model layer
- **WHEN** a contributor inspects the backend persistence modules
- **THEN** they find model definitions for all six documented tables with the documented primary keys and column types

#### Scenario: Relationship mappings match the documented cardinality
- **WHEN** repositories or services use the persistence layer
- **THEN** the model relationships preserve one-to-many links from `project` to `character` and `script`, a many-to-many link between `character` and `script`, and a one-to-one link between `script` and `ingestion_job`

### Requirement: Database migrations create the documented PostgreSQL objects
The system SHALL provide Alembic migrations that create the PostgreSQL schema required by the documented data model, including custom enum types, tables, indexes, uniqueness constraints, and trigger-backed timestamp behavior.

#### Scenario: Fresh database upgrade creates schema objects
- **WHEN** the initial Alembic upgrade runs on an empty PostgreSQL database
- **THEN** it creates the `ingestion_status` and `expansion_mode` enum types, all documented tables, the documented indexes, and the `project.updated_at` trigger support objects

#### Scenario: Migration preserves relational constraints
- **WHEN** the migration completes
- **THEN** the database enforces the documented foreign keys, cascade rules, composite primary key for `character_script`, unique `storage_key`, and unique `script_id` on `ingestion_job`

### Requirement: Persistence types preserve PostgreSQL-specific behavior needed by the platform
The system SHALL use PostgreSQL-compatible persistence types and defaults for fields whose behavior is part of the documented contract.

#### Scenario: Traits are stored as JSONB with an empty-list default
- **WHEN** a new `character` record is created without explicit traits
- **THEN** the persisted `traits` value is an empty JSON array and the schema supports the documented GIN index for trait queries

#### Scenario: Ingestion and expansion modes are constrained by enum values
- **WHEN** application code writes `ingestion_job.status` or `expansion_log.mode`
- **THEN** the database accepts only the enum values documented for ingestion status and expansion mode

