## 1. Persistence Model Setup

- [x] 1.1 Add the backend database model module structure and shared SQLAlchemy metadata/base needed for PostgreSQL entities
- [x] 1.2 Implement models for `project`, `character`, `script`, `character_script`, `ingestion_job`, and `expansion_log` with the documented columns and relationships
- [x] 1.3 Add Python enum definitions and PostgreSQL column mappings for `ingestion_status` and `expansion_mode`, including JSONB handling for `character.traits`

## 2. Alembic Migration Bootstrap

- [x] 2.1 Add Alembic configuration and environment wiring so migrations can discover the backend model metadata
- [x] 2.2 Create the initial migration that installs enum types, tables, foreign keys, uniqueness constraints, indexes, and the `character_script` composite primary key
- [x] 2.3 Extend the initial migration to create the `set_updated_at` function and `trg_project_updated_at` trigger, and ensure downgrade removes all introduced objects cleanly

## 3. Verification And Documentation

- [x] 3.1 Verify a fresh Alembic upgrade produces the documented PostgreSQL schema and that downgrade reverses it without leftover objects
- [x] 3.2 Add or update backend tests that cover model metadata, enum constraints, and key relationship or default-value expectations
- [x] 3.3 Update repository documentation with the database model source path, Alembic usage, and any new backend dependency assumptions introduced by this change
