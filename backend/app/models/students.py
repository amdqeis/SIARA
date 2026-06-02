from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import IntegerPrimaryKeyMixin, SoftDeleteMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.chat import ChatSession
    from app.models.chat_limits import ChatLimit
    from app.models.class_migrations import ClassMigration
    from app.models.classes import SchoolClass
    from app.models.users import User


class Student(IntegerPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "students"

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    nis: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    class_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("classes.id"),
        nullable=False,
        index=True,
    )
    gender: Mapped[str | None] = mapped_column(String(30))
    date_of_birth: Mapped[date | None] = mapped_column(Date)
    phone: Mapped[str | None] = mapped_column(String(50))
    address: Mapped[str | None] = mapped_column(String(500))
    user: Mapped[User] = relationship("User", back_populates="student_profile")
    school_class: Mapped[SchoolClass] = relationship("SchoolClass", back_populates="students")
    chat_sessions: Mapped[list[ChatSession]] = relationship("ChatSession", back_populates="student")
    chat_limits: Mapped[list[ChatLimit]] = relationship("ChatLimit", back_populates="student")
    class_migrations: Mapped[list[ClassMigration]] = relationship(
        "ClassMigration",
        back_populates="student",
    )
