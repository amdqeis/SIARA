from __future__ import annotations

from pathlib import Path
from typing import Protocol
from uuid import uuid4

from app.core.config import get_settings
from app.core.exceptions import BadRequestError


class StorageClient(Protocol):
    async def save(self, path: str, content: bytes, content_type: str) -> str:
        """Persist a file and return a retrievable file URL."""

    async def delete(self, file_url: str) -> None:
        """Delete a stored file by URL."""


class LocalStorageClient:
    allowed_extensions = {".pdf", ".docx", ".pptx", ".txt"}

    async def save(self, path: str, content: bytes, content_type: str) -> str:
        settings = get_settings()
        if len(content) > settings.max_upload_mb * 1024 * 1024:
            raise BadRequestError(f"Ukuran file melebihi batas {settings.max_upload_mb} MB.")

        requested_path = Path(path)
        suffix = requested_path.suffix.lower()
        if suffix not in self.allowed_extensions:
            raise BadRequestError("Format file tidak didukung.")

        safe_name = f"{uuid4().hex}{suffix}"
        upload_dir = settings.upload_dir
        upload_dir.mkdir(parents=True, exist_ok=True)
        target = upload_dir / safe_name
        target.write_bytes(content)
        return str(target)

    async def delete(self, file_url: str) -> None:
        path = Path(file_url)
        settings = get_settings()
        try:
            path.relative_to(settings.upload_dir)
        except ValueError:
            return
        if path.exists() and path.is_file():
            path.unlink()
