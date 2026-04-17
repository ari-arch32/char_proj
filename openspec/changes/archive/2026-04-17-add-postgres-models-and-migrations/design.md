## Context

The repository already defines the platform architecture, the initial backend/frontend bootstrap change, and a concrete PostgreSQL schema in `features/c-002/data_model_postgres.md`. What is missing is the persistence layer that turns that schema into executable backend models and a migration history that can create the database consistently across environments.

This change sits between the backend bootstrap and later ingestion or expansion features. It must preserve the async backend direction already established in the project, keep schema details aligned with PostgreSQL features such as enums and JSONB, and make future repository implementations depend on stable ORM entities instead of ad hoc SQL.

## Goals / Non-Goals

**Goals:**
- Add ORM model definitions for `project`, `character`, `script`, `character_script`, `ingestion_job`, and `expansion_log`.
- Define enum handling for `ingestion_status` and `expansion_mode` in a way that maps cleanly to PostgreSQL.
- Add Alembic configuration and an initial migration that creates enums, tables, indexes, uniqueness constraints, foreign keys, and the `project.updated_at` trigger.
- Keep the persistence layer compatible with the repository and async database usage expected by the existing FastAPI backend direction.

**Non-Goals:**
- Implement repository business logic, ingestion workers, or expansion workflows that read and write the new tables.
- Add seed data, admin utilities, or production deployment automation for PostgreSQL.
- Redesign the schema documented in `features/c-002/data_model_postgres.md` beyond the minimum interpretation needed to express it in models and migrations.

## Decisions

Use SQLAlchemy declarative models as the source of truth for application-side persistence structure, with an Alembic migration generated and then refined to match the documented PostgreSQL schema exactly. This keeps model imports ergonomic for the backend while still treating the migration as the deployable contract. The alternative was hand-written SQL only, but that would leave the application without typed model definitions for repositories and relationships.

Represent PostgreSQL enums as explicit Python enums mapped to named SQLAlchemy enum columns so migration output creates stable database enum types rather than anonymous inline values. The alternative was plain text columns with application validation, but that would weaken database-level guarantees and drift from the documented schema.

Model `traits` as PostgreSQL `JSONB` with an application default of an empty list and preserve the GIN index in the migration. This matches the schema directly and keeps the field flexible for later extraction logic. The alternative was a normalized trait table, but that is a larger schema change than the feature brief calls for.

Keep `character_script` as an explicit association table with a composite primary key rather than hiding it behind an implicit many-to-many helper. This makes the join contract visible in both the ORM and migration layers and preserves room for future metadata on character-to-script links if needed.

Create the `project.updated_at` behavior in the migration using the documented trigger function instead of relying only on ORM-side timestamp updates. The alternative was a SQLAlchemy `onupdate` hook, but that would not protect data consistency for writes that bypass the ORM.

## Risks / Trade-offs

- PostgreSQL-specific features reduce portability → This change intentionally targets PostgreSQL because the project spec already standardizes on PostgreSQL, JSONB, enum types, and trigger behavior.
- Model definitions can drift from migrations over time → Treat the initial migration as the exact schema contract and keep future schema edits migration-driven.
- Trigger and enum creation may be awkward in Alembic autogeneration → Refine the generated migration manually where needed so enum names, trigger SQL, and index definitions match the documented schema.
- The schema source document omits some runtime conventions such as naming modules and metadata layout → Keep those conventions small and aligned with the existing backend bootstrap so later changes can extend them without reorganization.

## Migration Plan

Add the SQLAlchemy model module and shared metadata setup first so Alembic can discover tables. Then add Alembic configuration for the backend project and create the initial migration that installs enum types, tables, indexes, constraints, and the `set_updated_at` trigger function. Validate that a fresh upgrade creates the documented schema and that a downgrade removes the introduced database objects cleanly.

Rollback is migration-based: downgrade the initial revision to remove the new tables, enums, and trigger if the persistence design must be replaced before downstream features depend on it.

## Open Questions

- Whether the backend bootstrap change already chose a concrete path for model modules, such as `src/models/db.py`, or whether this change should establish that location.
- Whether `file_size_bytes` should remain `INTEGER` exactly as documented or be widened to `BIGINT` in a future follow-up for very large uploads.
- Whether additional audit columns such as `updated_at` should be added to tables other than `project` in a later change.
