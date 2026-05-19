from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import ModuleStatus
from app.db.base import Base
from app.db.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.classes import SchoolClass
    from app.models.module_processing import ModuleChunk
    from app.models.subjects import Subject
    from app.models.teachers import Teacher


class LearningModule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "modules"

    teacher_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("teachers.id"),
        nullable=False,
        index=True,
    )
    subject_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("subjects.id"),
        nullable=False,
        index=True,
    )
    class_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("classes.id"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    file_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), nullable=False)
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    status: Mapped[ModuleStatus] = mapped_column(
        Enum(ModuleStatus, name="module_status"),
        nullable=False,
        default=ModuleStatus.PUBLISHED,
        server_default=ModuleStatus.PUBLISHED.value,
    )
    teacher: Mapped[Teacher] = relationship("Teacher", back_populates="modules")
    subject: Mapped[Subject] = relationship("Subject", back_populates="modules")
    school_class: Mapped[SchoolClass] = relationship("SchoolClass", back_populates="modules")
    chunks: Mapped[list[ModuleChunk]] = relationship(
        "ModuleChunk",
        back_populates="module",
        cascade="all, delete-orphan",
    )
