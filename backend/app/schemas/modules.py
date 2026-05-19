from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel

from app.core.constants import ModuleStatus


class ModuleCreatePayload(BaseModel):
    title: str
    description: str | None = None
    class_id: UUID
    subject_id: UUID


class ModuleUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: ModuleStatus | None = None
    file_url: str | None = None
    file_type: str | None = None
