from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class TeachingAssignmentCreate(BaseModel):
    teacher_id: UUID
    class_id: UUID
    subject_id: UUID
    academic_year_id: UUID


class TeachingAssignmentUpdate(BaseModel):
    teacher_id: UUID | None = None
    class_id: UUID | None = None
    subject_id: UUID | None = None
    academic_year_id: UUID | None = None
