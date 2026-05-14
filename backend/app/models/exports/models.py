from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import ExportType
from app.db.base import Base
from app.db.mixins import CreatedAtMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.users.models import User


class ExportLog(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "export_logs"

    user_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    export_type: Mapped[ExportType] = mapped_column(
        Enum(ExportType, name="export_type"),
        nullable=False,
    )
    filter_payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    file_url: Mapped[str | None] = mapped_column(String(1000))
    user: Mapped[User] = relationship("User", back_populates="export_logs")
