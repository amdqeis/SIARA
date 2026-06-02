from __future__ import annotations

from pydantic import BaseModel


class ModuleProcessRequest(BaseModel):
    force_reindex: bool = False


class ModuleChunkRead(BaseModel):
    id: int
    module_id: int
    content: str
    page_number: int | None = None
    embedding_id: str | None = None
