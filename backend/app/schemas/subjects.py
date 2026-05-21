from __future__ import annotations

from pydantic import BaseModel


class SubjectCreate(BaseModel):
    name: str
    description: str | None = None


class SubjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class ClassSubjectCreate(BaseModel):
    class_id: int
    subject_id: int
