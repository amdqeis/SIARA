from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class AuditContext:
    actor_user_id: UUID | None = None
    action: str | None = None
    target_type: str | None = None
    target_id: UUID | None = None
