"""initial schema

Revision ID: 20260519_0001
Revises:
Create Date: 2026-05-19
"""

from __future__ import annotations

from alembic import op
from app.db import import_models as _import_models  # noqa: F401
from app.db.base import Base

revision = "20260519_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
