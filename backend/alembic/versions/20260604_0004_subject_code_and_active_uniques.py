"""add subject code and active unique indexes

Revision ID: 20260604_0004
Revises: 20260526_0003
Create Date: 2026-06-04
"""

from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision = "20260604_0004"
down_revision = "20260526_0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("subjects", sa.Column("code", sa.String(length=50), nullable=True))

    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("ALTER TABLE subjects DROP CONSTRAINT IF EXISTS subjects_name_key")
        op.execute("DROP INDEX IF EXISTS ix_subjects_name")
        op.execute("DROP INDEX IF EXISTS ix_subjects_code")
        op.create_index("ix_subjects_name", "subjects", ["name"], unique=False)
        op.create_index("ix_subjects_code", "subjects", ["code"], unique=False)
        op.create_index(
            "uq_subjects_name_active",
            "subjects",
            ["name"],
            unique=True,
            postgresql_where=sa.text("deleted_at IS NULL"),
        )
        op.create_index(
            "uq_subjects_code_active",
            "subjects",
            ["code"],
            unique=True,
            postgresql_where=sa.text("code IS NOT NULL AND deleted_at IS NULL"),
        )
    else:
        op.create_index("ix_subjects_code", "subjects", ["code"], unique=False)


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.drop_index("uq_subjects_code_active", table_name="subjects")
        op.drop_index("uq_subjects_name_active", table_name="subjects")
        op.drop_index("ix_subjects_code", table_name="subjects")
        op.drop_index("ix_subjects_name", table_name="subjects")
        op.create_index("ix_subjects_name", "subjects", ["name"], unique=True)
    else:
        op.drop_index("ix_subjects_code", table_name="subjects")

    op.drop_column("subjects", "code")
