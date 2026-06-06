from __future__ import annotations

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_students: int = 0
    total_teachers: int = 0
    total_classes: int = 0
    total_subjects: int = 0
