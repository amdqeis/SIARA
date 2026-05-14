from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.academic_years.models import AcademicYear
    from app.models.classes.models import SchoolClass
    from app.models.subjects.models import Subject
    from app.models.teachers.models import Teacher


class TeachingAssignment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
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

    teacher_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("teachers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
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
    academic_year_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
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
