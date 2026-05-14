from __future__ import annotations

from pydantic import BaseModel


class ModerationCheckRequest(BaseModel):
    question: str


class ModerationResult(BaseModel):
    allowed: bool
    reason: str | None = None
