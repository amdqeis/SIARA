from __future__ import annotations

from pydantic import BaseModel


class SubjectCreate(BaseModel):
    name: str
    code: str | None = None
    description: str | None = None


class SubjectUpdate(BaseModel):
    name: str | None = None
    code: str | None = None
    description: str | None = None


class ClassSubjectCreate(BaseModel):
    class_id: int
    subject_id: int


class SubjectClassAssignRequest(BaseModel):
    class_ids: list[int]
