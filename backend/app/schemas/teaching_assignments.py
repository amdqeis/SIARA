from __future__ import annotations

from pydantic import BaseModel


class TeachingAssignmentCreate(BaseModel):
    teacher_id: int
    class_id: int
    subject_id: int
    academic_year_id: int


class TeachingAssignmentUpdate(BaseModel):
    teacher_id: int | None = None
    class_id: int | None = None
    subject_id: int | None = None
    academic_year_id: int | None = None
