from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import ModuleProcessingStatus, ModuleStatus
from app.db.base import Base
from app.db.enums import values_enum
from app.db.mixins import IntegerPrimaryKeyMixin, SoftDeleteMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.classes import SchoolClass
    from app.models.module_processing import ModuleChunk
    from app.models.subjects import Subject
    from app.models.teachers import Teacher


class LearningModule(IntegerPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "modules"

    teacher_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("teachers.id"),
        nullable=False,
        index=True,
    )
    subject_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("subjects.id"),
        nullable=False,
        index=True,
    )
    class_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("classes.id"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    file_path: Mapped[str] = mapped_column(String(1000), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    status: Mapped[ModuleStatus] = mapped_column(
        values_enum(ModuleStatus, name="module_status"),
        nullable=False,
        default=ModuleStatus.PUBLISHED,
        server_default=ModuleStatus.PUBLISHED.value,
    )
    processing_status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default=ModuleProcessingStatus.PENDING.value,
        server_default=ModuleProcessingStatus.PENDING.value,
        index=True,
    )
    processing_error: Mapped[str | None] = mapped_column(Text)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    chunk_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )
    teacher: Mapped[Teacher] = relationship("Teacher", back_populates="modules")
    subject: Mapped[Subject] = relationship("Subject", back_populates="modules")
    school_class: Mapped[SchoolClass] = relationship("SchoolClass", back_populates="modules")
    chunks: Mapped[list[ModuleChunk]] = relationship(
        "ModuleChunk",
        back_populates="module",
        cascade="all, delete-orphan",
    )
