from __future__ import annotations

from datetime import date

from pydantic import BaseModel


class DateRangeFilter(BaseModel):
    start_date: date | None = None
    end_date: date | None = None


class SearchFilter(BaseModel):
    search: str | None = None


class ChatHistoryFilter(DateRangeFilter, SearchFilter):
    student_id: int | None = None
    teacher_id: int | None = None
    class_id: int | None = None
    subject_id: int | None = None
