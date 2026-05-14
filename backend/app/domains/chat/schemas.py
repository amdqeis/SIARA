from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class ChatSessionCreate(BaseModel):
    subject_id: UUID
    title: str | None = None


class ChatMessageCreate(BaseModel):
    message: str


class ChatSessionRead(BaseModel):
    id: UUID
    student_id: UUID
    class_id: UUID
    subject_id: UUID
    academic_year_id: UUID
    title: str | None = None
