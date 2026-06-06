from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol
from uuid import uuid4

from app.core.config import get_settings
from app.core.exceptions import BadRequestError


class StorageClient(Protocol):
    async def save_module(self, filename: str, content: bytes, content_type: str):
        """Persist a module file and return metadata."""

    async def delete_module(self, relative_path: str) -> None:
        """Delete a stored module file by its relative path."""


@dataclass(frozen=True)
class StoredModuleFile:
    file_path: str
    original_filename: str
    stored_filename: str
    file_size: int
    mime_type: str
    absolute_path: Path


class LocalStorageClient:
    allowed_module_types = {
        ".pdf": {"application/pdf"},
        ".docx": {"application/vnd.openxmlformats-officedocument.wordprocessingml.document"},
        ".pptx": {"application/vnd.openxmlformats-officedocument.presentationml.presentation"},
    }

    async def save_module(self, filename: str, content: bytes, content_type: str) -> StoredModuleFile:
        settings = get_settings()
        if len(content) > settings.max_module_file_size_mb * 1024 * 1024:
            raise BadRequestError(
                f"Ukuran file modul melebihi batas {settings.max_module_file_size_mb} MB."
            )

        requested_path = Path(filename)
        suffix = requested_path.suffix.lower()
        if suffix not in self.allowed_module_types:
            raise BadRequestError("Upload modul hanya mendukung file PDF, DOCX, atau PPTX.")
        allowed_mime_types = self.allowed_module_types[suffix]
        normalized_content_type = (content_type or "application/octet-stream").lower()
        if normalized_content_type not in allowed_mime_types:
            raise BadRequestError(
                f"Mime type file {suffix} tidak valid. Gunakan salah satu: {', '.join(sorted(allowed_mime_types))}."
            )

        original_filename = requested_path.name or "module.pdf"
        safe_stem = self._slugify(requested_path.stem) or "module"
        stored_filename = f"{safe_stem}-{uuid4().hex}{suffix}"
        date_prefix = self._build_module_date_prefix(suffix)
        storage_dir = settings.module_storage_absolute_dir / date_prefix
        storage_dir.mkdir(parents=True, exist_ok=True)
        target = storage_dir / stored_filename
        target.write_bytes(content)
        relative_path = settings.module_storage_relative_dir / date_prefix / stored_filename
        return StoredModuleFile(
            file_path=relative_path.as_posix(),
            original_filename=original_filename,
            stored_filename=stored_filename,
            file_size=len(content),
            mime_type=content_type,
            absolute_path=target,
        )

    async def delete_module(self, relative_path: str) -> None:
        try:
            path = self.resolve_module_path(relative_path)
        except BadRequestError:
            return
        if path.exists() and path.is_file():
            path.unlink()

    @staticmethod
    def resolve_module_path(relative_path: str) -> Path:
        settings = get_settings()
        storage_root = settings.storage_absolute_dir.resolve()
        path = (storage_root / Path(relative_path)).resolve(strict=False)
        try:
            path.relative_to(storage_root)
        except ValueError as exc:
            raise BadRequestError("Path file modul tidak valid.") from exc
        return path

    @staticmethod
    def build_public_url(relative_path: str) -> str:
        settings = get_settings()
        relative = Path(relative_path)
        module_dir = settings.module_storage_relative_dir
        try:
            relative = relative.relative_to(module_dir)
        except ValueError:
            pass
        return f"{settings.public_file_base_url.rstrip('/')}/{relative.as_posix()}"

    @staticmethod
    def _slugify(value: str) -> str:
        sanitized = [
            char.lower() if char.isalnum() else "-"
            for char in value.strip()
        ]
        slug = "".join(sanitized).strip("-")
        while "--" in slug:
            slug = slug.replace("--", "-")
        return slug

    @staticmethod
    def _build_module_date_prefix(suffix: str, now: datetime | None = None) -> Path:
        current = now or datetime.now(UTC)
        folder = suffix.lstrip(".") or "files"
        return Path(folder) / current.strftime("%Y") / current.strftime("%m")
