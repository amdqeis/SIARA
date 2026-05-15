from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class AuditLogRead(BaseModel):
    id: UUID
    user_id: UUID | None = None
    action: str
    target_type: str | None = None
    target_id: UUID | None = None
    description: str | None = None
