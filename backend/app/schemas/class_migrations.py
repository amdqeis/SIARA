from __future__ import annotations

from pydantic import BaseModel, Field

from app.core.constants import MigrationMode


class MigrationPreviewRequest(BaseModel):
    from_class_id: int
    to_class_id: int
    mode: MigrationMode
    student_ids: list[int] = Field(default_factory=list)


class MigrationConfirmRequest(MigrationPreviewRequest):
    academic_year_id: int
    reason: str | None = None
