from __future__ import annotations

from datetime import date
from uuid import UUID

from pydantic import BaseModel


class DateRangeFilter(BaseModel):
    start_date: date | None = None
    end_date: date | None = None


class SearchFilter(BaseModel):
    search: str | None = None


class ChatHistoryFilter(DateRangeFilter, SearchFilter):
    student_id: UUID | None = None
    teacher_id: UUID | None = None
    class_id: UUID | None = None
    subject_id: UUID | None = None
