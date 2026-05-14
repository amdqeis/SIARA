from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.chat.models import ChatSession
    from app.models.class_migrations.models import ClassMigration
    from app.models.classes.models import SchoolClass
    from app.models.teaching_assignments.models import TeachingAssignment


class AcademicYear(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "academic_years"

    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    classes: Mapped[list[SchoolClass]] = relationship(
        "SchoolClass",
        back_populates="academic_year",
    )
    teaching_assignments: Mapped[list[TeachingAssignment]] = relationship(
        "TeachingAssignment",
        back_populates="academic_year",
    )
    chat_sessions: Mapped[list[ChatSession]] = relationship(
        "ChatSession",
        back_populates="academic_year",
    )
    class_migrations: Mapped[list[ClassMigration]] = relationship(
        "ClassMigration",
        back_populates="academic_year",
    )
