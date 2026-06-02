from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import IntegerPrimaryKeyMixin, SoftDeleteMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.academic_years import AcademicYear
    from app.models.classes import SchoolClass
    from app.models.subjects import Subject
    from app.models.teachers import Teacher


class TeachingAssignment(IntegerPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "teaching_assignments"
    __table_args__ = (
        UniqueConstraint(
            "teacher_id",
            "class_id",
            "subject_id",
            "academic_year_id",
            name="uq_teaching_assignment_scope",
        ),
    )

    teacher_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("teachers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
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
    academic_year_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("academic_years.id"),
        nullable=False,
        index=True,
    )
    teacher: Mapped[Teacher] = relationship("Teacher", back_populates="teaching_assignments")
    school_class: Mapped[SchoolClass] = relationship(
        "SchoolClass",
        back_populates="teaching_assignments",
    )
    subject: Mapped[Subject] = relationship("Subject", back_populates="teaching_assignments")
    academic_year: Mapped[AcademicYear] = relationship(
        "AcademicYear",
        back_populates="teaching_assignments",
    )
