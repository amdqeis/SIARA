from __future__ import annotations

from pydantic import BaseModel


class NotificationRead(BaseModel):
    type: str
    message: str
    is_read: bool = False
