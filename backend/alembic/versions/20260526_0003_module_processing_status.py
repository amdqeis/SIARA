"""module processing status

Revision ID: 20260526_0003
Revises: 20260524_0002
Create Date: 2026-05-26
"""

from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision = "20260526_0003"
down_revision = "20260524_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "modules",
        sa.Column("processing_status", sa.String(length=32), nullable=False, server_default="pending"),
    )
    op.add_column("modules", sa.Column("processing_error", sa.Text(), nullable=True))
    op.add_column("modules", sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("modules", sa.Column("chunk_count", sa.Integer(), nullable=False, server_default="0"))
    op.create_index("ix_modules_processing_status", "modules", ["processing_status"])

    op.execute(
        """
        UPDATE modules
        SET chunk_count = chunk_counts.total
        FROM (
            SELECT module_id, COUNT(*)::int AS total
            FROM module_chunks
            GROUP BY module_id
        ) AS chunk_counts
        WHERE modules.id = chunk_counts.module_id
        """
    )
    op.execute(
        """
        UPDATE modules
        SET processing_status = 'processed',
            processed_at = COALESCE(updated_at, created_at)
        WHERE chunk_count > 0
        """
    )


def downgrade() -> None:
    op.drop_index("ix_modules_processing_status", table_name="modules")
    op.drop_column("modules", "chunk_count")
    op.drop_column("modules", "processed_at")
    op.drop_column("modules", "processing_error")
    op.drop_column("modules", "processing_status")
