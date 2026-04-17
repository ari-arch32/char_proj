from __future__ import annotations

from sqlalchemy import UniqueConstraint, inspect
from sqlalchemy.dialects.postgresql import ENUM, JSONB

from app.models import (
    Character,
    CharacterScript,
    ExpansionLog,
    ExpansionMode,
    IngestionJob,
    IngestionStatus,
    Project,
    Script,
    metadata,
)


def test_metadata_registers_all_documented_tables() -> None:
    assert {
        "project",
        "character",
        "script",
        "character_script",
        "ingestion_job",
        "expansion_log",
    } <= set(metadata.tables)


def test_character_traits_uses_jsonb_with_empty_list_default() -> None:
    traits_column = Character.__table__.c.traits

    assert isinstance(traits_column.type, JSONB)
    assert traits_column.default is not None
    assert callable(traits_column.default.arg)
    assert str(traits_column.server_default.arg) == "'[]'::jsonb"


def test_postgres_enums_use_stable_database_type_names() -> None:
    status_column = IngestionJob.__table__.c.status
    mode_column = ExpansionLog.__table__.c.mode

    assert isinstance(status_column.type, ENUM)
    assert status_column.type.name == "ingestion_status"
    assert tuple(status_column.type.enums) == tuple(status.value for status in IngestionStatus)
    assert str(status_column.server_default.arg) == "'pending'::ingestion_status"

    assert isinstance(mode_column.type, ENUM)
    assert mode_column.type.name == "expansion_mode"
    assert tuple(mode_column.type.enums) == tuple(mode.value for mode in ExpansionMode)


def test_relationship_cardinality_matches_schema_contract() -> None:
    project_relationships = inspect(Project).relationships
    character_relationships = inspect(Character).relationships
    script_relationships = inspect(Script).relationships

    assert project_relationships["characters"].uselist is True
    assert project_relationships["scripts"].uselist is True
    assert character_relationships["scripts"].secondary.name == "character_script"
    assert script_relationships["characters"].secondary.name == "character_script"
    assert script_relationships["ingestion_job"].uselist is False


def test_key_constraints_match_documented_uniqueness() -> None:
    character_script_pk = CharacterScript.__table__.primary_key
    script_constraints = Script.__table__.constraints
    ingestion_constraints = IngestionJob.__table__.constraints

    assert tuple(column.name for column in character_script_pk.columns) == (
        "character_id",
        "script_id",
    )
    assert any(
        isinstance(constraint, UniqueConstraint)
        and tuple(column.name for column in constraint.columns) == ("storage_key",)
        for constraint in script_constraints
    )
    assert any(
        isinstance(constraint, UniqueConstraint)
        and tuple(column.name for column in constraint.columns) == ("script_id",)
        for constraint in ingestion_constraints
    )
