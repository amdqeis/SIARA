from __future__ import annotations

from datetime import date

from pydantic import BaseModel


class ChatLimitCreate(BaseModel):
    student_id: int
    date: date
    limit_count: int
    used_count: int = 0


class ChatLimitUpdate(BaseModel):
    limit_count: int | None = None
    used_count: int | None = None


class ChatLimitRead(BaseModel):
    id: int
    student_id: int
    date: date
    limit_count: int
    used_count: int
