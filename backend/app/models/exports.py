from __future__ import annotations

from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import ExportType
from app.db.base import Base
from app.db.enums import values_enum
from app.db.mixins import CreatedAtMixin, IntegerPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.users import User


class ExportLog(IntegerPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "export_logs"

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    export_type: Mapped[ExportType] = mapped_column(
        values_enum(ExportType, name="export_type"),
        nullable=False,
    )
    filter_payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    file_url: Mapped[str | None] = mapped_column(String(1000))
    user: Mapped[User] = relationship("User", back_populates="export_logs")
