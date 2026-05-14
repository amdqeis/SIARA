from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.chat.models import ChatSession
    from app.models.classes.models import SchoolClass
    from app.models.modules.models import LearningModule
    from app.models.teaching_assignments.models import TeachingAssignment


class Subject(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "subjects"

    name: Mapped[str] = mapped_column(String(150), nullable=False, unique=True, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    modules: Mapped[list[LearningModule]] = relationship(
        "LearningModule",
        back_populates="subject",
    )
    teaching_assignments: Mapped[list[TeachingAssignment]] = relationship(
        "TeachingAssignment",
        back_populates="subject",
    )
    chat_sessions: Mapped[list[ChatSession]] = relationship(
        "ChatSession",
        back_populates="subject",
    )
    class_subjects: Mapped[list[ClassSubject]] = relationship(
        "ClassSubject",
        back_populates="subject",
    )


class ClassSubject(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "class_subjects"
    __table_args__ = (UniqueConstraint("class_id", "subject_id", name="uq_class_subject"),)

    class_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("classes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    subject_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    school_class: Mapped[SchoolClass] = relationship("SchoolClass", back_populates="class_subjects")
    subject: Mapped[Subject] = relationship("Subject", back_populates="class_subjects")
