from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import UserRole
from app.db.base import Base
from app.db.enums import values_enum
from app.db.mixins import IntegerPrimaryKeyMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.audit_logs import AuditLog
    from app.models.class_migrations import ClassMigration
    from app.models.exports import ExportLog
    from app.models.students import Student
    from app.models.teachers import Teacher


class User(IntegerPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "users"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(values_enum(UserRole, name="user_role"), nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )
    teacher_profile: Mapped[Teacher | None] = relationship(
        "Teacher",
        back_populates="user",
        uselist=False,
    )
    student_profile: Mapped[Student | None] = relationship(
        "Student",
        back_populates="user",
        uselist=False,
    )
    audit_logs: Mapped[list[AuditLog]] = relationship("AuditLog", back_populates="user")
    export_logs: Mapped[list[ExportLog]] = relationship("ExportLog", back_populates="user")
    class_migrations_as_admin: Mapped[list[ClassMigration]] = relationship(
        "ClassMigration",
        back_populates="migrated_by_admin",
        foreign_keys="ClassMigration.migrated_by_admin_id",
    )
