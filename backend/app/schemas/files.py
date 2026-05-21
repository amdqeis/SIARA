from __future__ import annotations

from pydantic import BaseModel


class StoredFileRead(BaseModel):
    id: int | None = None
    file_url: str
    mime_type: str
    size_bytes: int | None = None
