from __future__ import annotations

from typing import Protocol


class StorageClient(Protocol):
    async def save(self, path: str, content: bytes, content_type: str) -> str:
        """Persist a file and return a retrievable file URL."""

    async def delete(self, file_url: str) -> None:
        """Delete a stored file by URL."""


class LocalStorageClient:
    async def save(self, path: str, content: bytes, content_type: str) -> str:
        raise NotImplementedError("Local storage belum diimplementasikan.")

    async def delete(self, file_url: str) -> None:
        raise NotImplementedError("Local storage belum diimplementasikan.")
