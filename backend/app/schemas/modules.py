from __future__ import annotations

from pydantic import BaseModel

from app.core.constants import ModuleStatus


class ModuleCreatePayload(BaseModel):
    title: str
    description: str | None = None
    class_id: int
    subject_id: int


class ModuleUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: ModuleStatus | None = None
