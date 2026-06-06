from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import IntegerPrimaryKeyMixin, SoftDeleteMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.classes import SchoolClass
    from app.models.modules import LearningModule
    from app.models.teaching_assignments import TeachingAssignment
    from app.models.users import User


class Teacher(IntegerPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "teachers"

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    nip: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(50))
    address: Mapped[str | None] = mapped_column(String(500))
    user: Mapped[User] = relationship("User", back_populates="teacher_profile")
    homeroom_of_classes: Mapped[list[SchoolClass]] = relationship(
        "SchoolClass",
        back_populates="homeroom_teacher",
        foreign_keys="SchoolClass.homeroom_teacher_id",
    )
    modules: Mapped[list[LearningModule]] = relationship(
        "LearningModule",
        back_populates="teacher",
    )
    teaching_assignments: Mapped[list[TeachingAssignment]] = relationship(
        "TeachingAssignment",
        back_populates="teacher",
    )
