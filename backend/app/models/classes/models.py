from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.academic_years.models import AcademicYear
    from app.models.chat.models import ChatSession
    from app.models.class_migrations.models import ClassMigration
    from app.models.modules.models import LearningModule
    from app.models.students.models import Student
    from app.models.subjects.models import ClassSubject
    from app.models.teachers.models import Teacher
    from app.models.teaching_assignments.models import TeachingAssignment


class SchoolClass(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "classes"

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    grade_level: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    homeroom_teacher_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("teachers.id"),
    )
    academic_year_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("academic_years.id"),
        nullable=False,
        index=True,
    )
    homeroom_teacher: Mapped[Teacher | None] = relationship(
        "Teacher",
        back_populates="homeroom_of_classes",
        foreign_keys=[homeroom_teacher_id],
    )
    academic_year: Mapped[AcademicYear] = relationship("AcademicYear", back_populates="classes")
    students: Mapped[list[Student]] = relationship("Student", back_populates="school_class")
    modules: Mapped[list[LearningModule]] = relationship(
        "LearningModule",
        back_populates="school_class",
    )
    teaching_assignments: Mapped[list[TeachingAssignment]] = relationship(
        "TeachingAssignment",
        back_populates="school_class",
    )
    chat_sessions: Mapped[list[ChatSession]] = relationship(
        "ChatSession",
        back_populates="school_class",
    )
    migrations_from: Mapped[list[ClassMigration]] = relationship(
        "ClassMigration",
        back_populates="from_class",
        foreign_keys="ClassMigration.from_class_id",
    )
    migrations_to: Mapped[list[ClassMigration]] = relationship(
        "ClassMigration",
        back_populates="to_class",
        foreign_keys="ClassMigration.to_class_id",
    )
    class_subjects: Mapped[list[ClassSubject]] = relationship(
        "ClassSubject",
        back_populates="school_class",
    )
