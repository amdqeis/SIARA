from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field

from app.core.constants import MigrationMode


class MigrationPreviewRequest(BaseModel):
    from_class_id: UUID
    to_class_id: UUID
    mode: MigrationMode
    student_ids: list[UUID] = Field(default_factory=list)


class MigrationConfirmRequest(MigrationPreviewRequest):
    academic_year_id: UUID
    reason: str | None = None
