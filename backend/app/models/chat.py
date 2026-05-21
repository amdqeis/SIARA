from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import MessageSenderType
from app.db.base import Base
from app.db.enums import values_enum
from app.db.mixins import CreatedAtMixin, IntegerPrimaryKeyMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.academic_years import AcademicYear
    from app.models.classes import SchoolClass
    from app.models.students import Student
    from app.models.subjects import Subject


class ChatSession(IntegerPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "chat_sessions"

    student_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("students.id"),
        nullable=False,
        index=True,
    )
    class_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("classes.id"),
        nullable=False,
        index=True,
    )
    subject_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("subjects.id"),
        nullable=False,
        index=True,
    )
    academic_year_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("academic_years.id"),
        nullable=False,
        index=True,
    )
    title: Mapped[str | None] = mapped_column(String(255))
    student: Mapped[Student] = relationship("Student", back_populates="chat_sessions")
    school_class: Mapped[SchoolClass] = relationship(
        "SchoolClass",
        back_populates="chat_sessions",
    )
    subject: Mapped[Subject] = relationship("Subject", back_populates="chat_sessions")
    academic_year: Mapped[AcademicYear] = relationship(
        "AcademicYear",
        back_populates="chat_sessions",
    )
    messages: Mapped[list[ChatMessage]] = relationship(
        "ChatMessage",
        back_populates="chat_session",
        cascade="all, delete-orphan",
    )


class ChatMessage(IntegerPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "chat_messages"

    chat_session_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("chat_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sender_type: Mapped[MessageSenderType] = mapped_column(
        values_enum(MessageSenderType, name="message_sender_type"),
        nullable=False,
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    token_used: Mapped[int | None] = mapped_column(Integer)
    chat_session: Mapped[ChatSession] = relationship("ChatSession", back_populates="messages")
