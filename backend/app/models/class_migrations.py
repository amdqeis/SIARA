from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import CreatedAtMixin, IntegerPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.academic_years import AcademicYear
    from app.models.classes import SchoolClass
    from app.models.students import Student
    from app.models.users import User


class ClassMigration(IntegerPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "class_migrations"

    student_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("students.id"),
        nullable=False,
        index=True,
    )
    from_class_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("classes.id"),
        nullable=False,
    )
    to_class_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("classes.id"),
        nullable=False,
    )
    academic_year_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("academic_years.id"),
        nullable=False,
        index=True,
    )
    migrated_by_admin_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
    )
    reason: Mapped[str | None] = mapped_column(Text)
    student: Mapped[Student] = relationship("Student", back_populates="class_migrations")
    from_class: Mapped[SchoolClass] = relationship(
        "SchoolClass",
        back_populates="migrations_from",
        foreign_keys=[from_class_id],
    )
    to_class: Mapped[SchoolClass] = relationship(
        "SchoolClass",
        back_populates="migrations_to",
        foreign_keys=[to_class_id],
    )
    academic_year: Mapped[AcademicYear] = relationship(
        "AcademicYear",
        back_populates="class_migrations",
    )
    migrated_by_admin: Mapped[User] = relationship(
        "User",
        back_populates="class_migrations_as_admin",
        foreign_keys=[migrated_by_admin_id],
    )
