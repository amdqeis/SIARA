from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import CreatedAtMixin, IntegerPrimaryKeyMixin


class ModerationViolation(IntegerPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "moderation_violations"

    user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        index=True,
    )
    question: Mapped[str] = mapped_column(Text, nullable=False)
    violation_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    path: Mapped[str | None] = mapped_column(String(255))

    user = relationship("User")
