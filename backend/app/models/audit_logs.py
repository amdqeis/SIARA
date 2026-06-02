from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import CreatedAtMixin, IntegerPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.users import User


class AuditLog(IntegerPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "audit_logs"

    user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        index=True,
    )
    action: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    target_type: Mapped[str | None] = mapped_column(String(150), index=True)
    target_id: Mapped[int | None] = mapped_column(Integer, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    user: Mapped[User | None] = relationship("User", back_populates="audit_logs")
