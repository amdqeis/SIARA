from __future__ import annotations

from typing import Protocol
from uuid import UUID


class VectorSearchClient(Protocol):
    async def index_chunk(self, chunk_id: UUID, content: str) -> str:
        """Index a module chunk and return provider-specific embedding id."""

    async def search(
        self,
        query: str,
        class_id: UUID,
        subject_id: UUID,
        limit: int = 5,
    ) -> list[UUID]:
        """Return relevant module chunk ids for a class and subject."""


class StubVectorSearchClient:
    async def index_chunk(self, chunk_id: UUID, content: str) -> str:
        raise NotImplementedError("Vector provider belum diimplementasikan.")

    async def search(
        self,
        query: str,
        class_id: UUID,
        subject_id: UUID,
        limit: int = 5,
    ) -> list[UUID]:
        raise NotImplementedError("Vector provider belum diimplementasikan.")
