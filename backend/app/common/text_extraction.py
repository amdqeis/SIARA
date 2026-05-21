from __future__ import annotations

from io import BytesIO
from pathlib import Path

from app.core.exceptions import BadRequestError, NotFoundError
from app.integrations.storage.client import LocalStorageClient


def extract_text_from_path(file_path: str) -> str:
    path = LocalStorageClient.resolve_module_path(file_path)
    if not path.exists() or not path.is_file():
        raise NotFoundError("File tidak ditemukan di storage.")
    return extract_text_from_bytes(path.name, path.read_bytes())


def extract_text_from_bytes(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf_text(content)
    return content.decode("utf-8", errors="ignore")


def trim_context_text(text: str, *, max_chars: int = 6000) -> str:
    normalized = " ".join(text.split())
    return normalized[:max_chars].strip()


def _extract_pdf_text(content: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise BadRequestError("Dependency pypdf belum terinstall.") from exc

    try:
        reader = PdfReader(BytesIO(content))
    except Exception as exc:
        raise BadRequestError("File PDF tidak valid atau tidak dapat dibaca.") from exc

    parts: list[str] = []
    for page in reader.pages:
        try:
            parts.append(page.extract_text() or "")
        except Exception:
            continue
    return "\n".join(parts)
