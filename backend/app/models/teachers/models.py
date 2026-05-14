from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.classes.models import SchoolClass
    from app.models.modules.models import LearningModule
    from app.models.teaching_assignments.models import TeachingAssignment
    from app.models.users.models import User


class Teacher(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "teachers"

    user_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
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
