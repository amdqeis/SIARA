from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AuditContext:
    actor_user_id: int | None = None
    action: str | None = None
    target_type: str | None = None
    target_id: int | None = None
