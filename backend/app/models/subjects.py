from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Index, Integer, String, Text, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import IntegerPrimaryKeyMixin, SoftDeleteMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.chat import ChatSession
    from app.models.classes import SchoolClass
    from app.models.modules import LearningModule
    from app.models.teaching_assignments import TeachingAssignment


class Subject(IntegerPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "subjects"
    __table_args__ = (
        Index(
            "uq_subjects_name_active",
            "name",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
        Index(
            "uq_subjects_code_active",
            "code",
            unique=True,
            postgresql_where=text("code IS NOT NULL AND deleted_at IS NULL"),
        ),
    )

    name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    code: Mapped[str | None] = mapped_column(String(50), index=True)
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


class ClassSubject(IntegerPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "class_subjects"
    __table_args__ = (UniqueConstraint("class_id", "subject_id", name="uq_class_subject"),)

    class_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("classes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    subject_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    school_class: Mapped[SchoolClass] = relationship("SchoolClass", back_populates="class_subjects")
    subject: Mapped[Subject] = relationship("Subject", back_populates="class_subjects")
