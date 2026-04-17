from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import ForeignKey, Index, Integer, Text, text
from sqlalchemy.dialects.postgresql import ENUM, JSONB, TIMESTAMP, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.enums import ExpansionMode, IngestionStatus


def enum_values(enum_cls: type[IngestionStatus] | type[ExpansionMode]) -> list[str]:
    return [item.value for item in enum_cls]


class Project(Base):
    __tablename__ = "project"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    characters: Mapped[list[Character]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    scripts: Mapped[list[Script]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    expansion_logs: Mapped[list[ExpansionLog]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )


class Character(Base):
    __tablename__ = "character"
    __table_args__ = (
        Index("idx_character_project_id", "project_id"),
        Index("idx_character_traits", "traits", postgresql_using="gin"),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str | None] = mapped_column(Text)
    background_summary: Mapped[str | None] = mapped_column(Text)
    traits: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    project: Mapped[Project] = relationship(back_populates="characters")
    scripts: Mapped[list[Script]] = relationship(
        secondary="character_script",
        back_populates="characters",
        overlaps="character,character_scripts,script",
    )
    character_scripts: Mapped[list[CharacterScript]] = relationship(
        back_populates="character",
        cascade="all, delete-orphan",
        overlaps="scripts,characters",
    )
    expansion_logs: Mapped[list[ExpansionLog]] = relationship(
        back_populates="character",
        cascade="all, delete-orphan",
    )


class Script(Base):
    __tablename__ = "script"
    __table_args__ = (Index("idx_script_project_id", "project_id"),)

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
    )
    original_filename: Mapped[str] = mapped_column(Text, nullable=False)
    storage_key: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    mime_type: Mapped[str] = mapped_column(Text, nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    project: Mapped[Project] = relationship(back_populates="scripts")
    characters: Mapped[list[Character]] = relationship(
        secondary="character_script",
        back_populates="scripts",
        overlaps="character,character_scripts,script",
    )
    character_scripts: Mapped[list[CharacterScript]] = relationship(
        back_populates="script",
        cascade="all, delete-orphan",
        overlaps="characters,scripts",
    )
    ingestion_job: Mapped[IngestionJob | None] = relationship(
        back_populates="script",
        cascade="all, delete-orphan",
        uselist=False,
    )


class CharacterScript(Base):
    __tablename__ = "character_script"
    __table_args__ = (Index("idx_character_script_script_id", "script_id"),)

    character_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("character.id", ondelete="CASCADE"),
        primary_key=True,
    )
    script_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("script.id", ondelete="CASCADE"),
        primary_key=True,
    )

    character: Mapped[Character] = relationship(
        back_populates="character_scripts",
        overlaps="characters,scripts",
    )
    script: Mapped[Script] = relationship(
        back_populates="character_scripts",
        overlaps="characters,scripts",
    )


class IngestionJob(Base):
    __tablename__ = "ingestion_job"
    __table_args__ = (
        Index(
            "idx_ingestion_job_status",
            "status",
            postgresql_where=text("status IN ('pending', 'processing')"),
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    script_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("script.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    status: Mapped[IngestionStatus] = mapped_column(
        ENUM(IngestionStatus, name="ingestion_status", values_callable=enum_values),
        nullable=False,
        server_default=text("'pending'::ingestion_status"),
    )
    character_count: Mapped[int | None] = mapped_column(Integer)
    error_msg: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )
    started_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True))

    script: Mapped[Script] = relationship(back_populates="ingestion_job")


class ExpansionLog(Base):
    __tablename__ = "expansion_log"
    __table_args__ = (
        Index("idx_expansion_log_character_id", "character_id"),
        Index("idx_expansion_log_project_created", "project_id", text("created_at DESC")),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
    )
    character_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("character.id", ondelete="CASCADE"),
        nullable=False,
    )
    mode: Mapped[ExpansionMode] = mapped_column(
        ENUM(ExpansionMode, name="expansion_mode", values_callable=enum_values),
        nullable=False,
    )
    user_context: Mapped[str] = mapped_column(Text, nullable=False)
    response: Mapped[str] = mapped_column(Text, nullable=False)
    input_tokens: Mapped[int] = mapped_column(Integer, nullable=False)
    output_tokens: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=text("now()"),
    )

    project: Mapped[Project] = relationship(back_populates="expansion_logs")
    character: Mapped[Character] = relationship(back_populates="expansion_logs")
