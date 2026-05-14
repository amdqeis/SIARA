from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class ModuleProcessRequest(BaseModel):
    module_id: UUID
    force_reindex: bool = False


class ModuleChunkRead(BaseModel):
    id: UUID
    module_id: UUID
    content: str
    page_number: int | None = None
    embedding_id: str | None = None
