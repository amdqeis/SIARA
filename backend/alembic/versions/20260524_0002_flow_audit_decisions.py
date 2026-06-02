"""flow audit decisions

Revision ID: 20260524_0002
Revises: 20260519_0001
Create Date: 2026-05-24
"""

from __future__ import annotations

import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

from alembic import op

revision = "20260524_0002"
down_revision = "20260519_0001"
branch_labels = None
depends_on = None


SOFT_DELETE_TABLES = (
    "teachers",
    "students",
    "classes",
    "subjects",
    "class_subjects",
    "teaching_assignments",
    "modules",
)


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "revoked_tokens",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("token_jti", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_jti"),
    )
    op.create_index("ix_revoked_tokens_token_jti", "revoked_tokens", ["token_jti"])
    op.create_index("ix_revoked_tokens_user_id", "revoked_tokens", ["user_id"])
    op.create_index("ix_revoked_tokens_expires_at", "revoked_tokens", ["expires_at"])

    for table_name in SOFT_DELETE_TABLES:
        op.add_column(table_name, sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True))
        op.create_index(f"ix_{table_name}_deleted_at", table_name, ["deleted_at"])

    op.add_column("module_chunks", sa.Column("embedding_vector", Vector(768), nullable=True))
    if bind.dialect.name == "postgresql":
        op.create_index(
            "ix_module_chunks_embedding_vector",
            "module_chunks",
            ["embedding_vector"],
            postgresql_using="ivfflat",
            postgresql_with={"lists": 100},
            postgresql_ops={"embedding_vector": "vector_cosine_ops"},
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.drop_index("ix_module_chunks_embedding_vector", table_name="module_chunks")
    op.drop_column("module_chunks", "embedding_vector")

    for table_name in reversed(SOFT_DELETE_TABLES):
        op.drop_index(f"ix_{table_name}_deleted_at", table_name=table_name)
        op.drop_column(table_name, "deleted_at")

    op.drop_index("ix_revoked_tokens_expires_at", table_name="revoked_tokens")
    op.drop_index("ix_revoked_tokens_user_id", table_name="revoked_tokens")
    op.drop_index("ix_revoked_tokens_token_jti", table_name="revoked_tokens")
    op.drop_table("revoked_tokens")
