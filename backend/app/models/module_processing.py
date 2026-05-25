from __future__ import annotations

from typing import TYPE_CHECKING

from pgvector.sqlalchemy import Vector
from sqlalchemy import JSON, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import CreatedAtMixin, IntegerPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.modules import LearningModule


class ModuleChunk(IntegerPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "module_chunks"

    module_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("modules.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    page_number: Mapped[int | None] = mapped_column(Integer)
    embedding_id: Mapped[str | None] = mapped_column(String(255), index=True)
    embedding_values: Mapped[list[float] | None] = mapped_column(JSON)
    embedding_vector: Mapped[list[float] | None] = mapped_column(Vector(768))
    module: Mapped[LearningModule] = relationship("LearningModule", back_populates="chunks")
