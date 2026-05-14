from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field

from app.core.constants import MigrationMode


class ClassCreate(BaseModel):
    name: str
    grade_level: int
    academic_year_id: UUID
    homeroom_teacher_id: UUID | None = None


class ClassUpdate(BaseModel):
    name: str | None = None
    grade_level: int | None = None
    academic_year_id: UUID | None = None
    homeroom_teacher_id: UUID | None = None


class ClassMigrationRequest(BaseModel):
    from_class_id: UUID
    to_class_id: UUID
    academic_year_id: UUID
    mode: MigrationMode
    student_ids: list[UUID] = Field(default_factory=list)
    reason: str | None = None
