from __future__ import annotations

from datetime import date
from uuid import UUID

from pydantic import BaseModel


class ChatLimitCreate(BaseModel):
    student_id: UUID
    date: date
    limit_count: int
    used_count: int = 0


class ChatLimitUpdate(BaseModel):
    limit_count: int | None = None
    used_count: int | None = None


class ChatLimitRead(BaseModel):
    id: UUID
    student_id: UUID
    date: date
    limit_count: int
    used_count: int
