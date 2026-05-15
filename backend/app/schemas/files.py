from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class StoredFileRead(BaseModel):
    id: UUID | None = None
    file_url: str
    file_type: str
    size_bytes: int | None = None
