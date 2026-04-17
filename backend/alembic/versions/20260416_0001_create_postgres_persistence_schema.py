from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "20260416_0001"
down_revision = None
branch_labels = None
depends_on = None


ingestion_status_enum = postgresql.ENUM(
    "pending",
    "processing",
    "complete",
    "failed",
    name="ingestion_status",
)
ingestion_status_enum_ref = postgresql.ENUM(
    "pending",
    "processing",
    "complete",
    "failed",
    name="ingestion_status",
    create_type=False,
)

expansion_mode_enum = postgresql.ENUM(
    "dialogue",
    "backstory",
    "inner_monologue",
    "interaction",
    "scene_writing",
    "free",
    name="expansion_mode",
)
expansion_mode_enum_ref = postgresql.ENUM(
    "dialogue",
    "backstory",
    "inner_monologue",
    "interaction",
    "scene_writing",
    "free",
    name="expansion_mode",
    create_type=False,
)


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")

    bind = op.get_bind()
    ingestion_status_enum.create(bind, checkfirst=True)
    expansion_mode_enum.create(bind, checkfirst=True)

    op.create_table(
        "project",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            postgresql.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            postgresql.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.PrimaryKeyConstraint("id", name="pk_project"),
    )

    op.create_table(
        "character",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("role", sa.Text(), nullable=True),
        sa.Column("background_summary", sa.Text(), nullable=True),
        sa.Column(
            "traits",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "created_at",
            postgresql.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["project.id"],
            name="fk_character_project_id_project",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_character"),
    )
    op.create_index("idx_character_project_id", "character", ["project_id"], unique=False)
    op.create_index(
        "idx_character_traits",
        "character",
        ["traits"],
        unique=False,
        postgresql_using="gin",
    )

    op.create_table(
        "script",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("original_filename", sa.Text(), nullable=False),
        sa.Column("storage_key", sa.Text(), nullable=False),
        sa.Column("mime_type", sa.Text(), nullable=False),
        sa.Column("file_size_bytes", sa.Integer(), nullable=False),
        sa.Column(
            "uploaded_at",
            postgresql.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["project.id"],
            name="fk_script_project_id_project",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_script"),
        sa.UniqueConstraint("storage_key", name="uq_script_storage_key"),
    )
    op.create_index("idx_script_project_id", "script", ["project_id"], unique=False)

    op.create_table(
        "character_script",
        sa.Column("character_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("script_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["character_id"],
            ["character.id"],
            name="fk_character_script_character_id_character",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["script_id"],
            ["script.id"],
            name="fk_character_script_script_id_script",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("character_id", "script_id", name="pk_character_script"),
    )
    op.create_index(
        "idx_character_script_script_id",
        "character_script",
        ["script_id"],
        unique=False,
    )

    op.create_table(
        "ingestion_job",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("script_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "status",
            ingestion_status_enum_ref,
            nullable=False,
            server_default=sa.text("'pending'::ingestion_status"),
        ),
        sa.Column("character_count", sa.Integer(), nullable=True),
        sa.Column("error_msg", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            postgresql.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("started_at", postgresql.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("finished_at", postgresql.TIMESTAMP(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["script_id"],
            ["script.id"],
            name="fk_ingestion_job_script_id_script",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_ingestion_job"),
        sa.UniqueConstraint("script_id", name="uq_ingestion_job_script_id"),
    )
    op.create_index(
        "idx_ingestion_job_status",
        "ingestion_job",
        ["status"],
        unique=False,
        postgresql_where=sa.text("status IN ('pending', 'processing')"),
    )

    op.create_table(
        "expansion_log",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("character_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("mode", expansion_mode_enum_ref, nullable=False),
        sa.Column("user_context", sa.Text(), nullable=False),
        sa.Column("response", sa.Text(), nullable=False),
        sa.Column("input_tokens", sa.Integer(), nullable=False),
        sa.Column("output_tokens", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            postgresql.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.ForeignKeyConstraint(
            ["character_id"],
            ["character.id"],
            name="fk_expansion_log_character_id_character",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["project.id"],
            name="fk_expansion_log_project_id_project",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_expansion_log"),
    )
    op.create_index(
        "idx_expansion_log_character_id",
        "expansion_log",
        ["character_id"],
        unique=False,
    )
    op.create_index(
        "idx_expansion_log_project_created",
        "expansion_log",
        ["project_id", sa.text("created_at DESC")],
        unique=False,
    )

    op.execute(
        """
        CREATE OR REPLACE FUNCTION set_updated_at()
        RETURNS TRIGGER AS $$
        BEGIN
          NEW.updated_at = now();
          RETURN NEW;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_project_updated_at
          BEFORE UPDATE ON project
          FOR EACH ROW EXECUTE FUNCTION set_updated_at()
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_project_updated_at ON project")
    op.execute("DROP FUNCTION IF EXISTS set_updated_at()")

    op.drop_index("idx_expansion_log_project_created", table_name="expansion_log")
    op.drop_index("idx_expansion_log_character_id", table_name="expansion_log")
    op.drop_table("expansion_log")

    op.drop_index("idx_ingestion_job_status", table_name="ingestion_job")
    op.drop_table("ingestion_job")

    op.drop_index("idx_character_script_script_id", table_name="character_script")
    op.drop_table("character_script")

    op.drop_index("idx_script_project_id", table_name="script")
    op.drop_table("script")

    op.drop_index("idx_character_traits", table_name="character")
    op.drop_index("idx_character_project_id", table_name="character")
    op.drop_table("character")

    op.drop_table("project")

    bind = op.get_bind()
    expansion_mode_enum.drop(bind, checkfirst=True)
    ingestion_status_enum.drop(bind, checkfirst=True)

    op.execute("DROP EXTENSION IF EXISTS pgcrypto")
