from __future__ import annotations

from pydantic import BaseModel


class ChatSessionCreate(BaseModel):
    subject_id: int
    title: str | None = None


class ChatMessageCreate(BaseModel):
    message: str

class ChatSessionRead(BaseModel):
    id: int
    student_id: int
    class_id: int
    subject_id: int
    academic_year_id: int
    title: str | None = None
