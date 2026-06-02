from __future__ import annotations

from pydantic import BaseModel, Field

from app.core.constants import MigrationMode


class ClassCreate(BaseModel):
    name: str
    grade_level: int
    academic_year_id: int
    homeroom_teacher_id: int | None = None


class ClassUpdate(BaseModel):
    name: str | None = None
    grade_level: int | None = None
    academic_year_id: int | None = None
    homeroom_teacher_id: int | None = None


class ClassMigrationRequest(BaseModel):
    from_class_id: int
    to_class_id: int
    academic_year_id: int
    mode: MigrationMode
    student_ids: list[int] = Field(default_factory=list)
    reason: str | None = None
