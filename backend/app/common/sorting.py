from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel


class SortDirection(StrEnum):
    ASC = "asc"
    DESC = "desc"


class SortParams(BaseModel):
    sort_by: str | None = None
    sort_direction: SortDirection = SortDirection.ASC
