from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from app.core.exceptions import BadRequestError
from app.integrations.storage.client import LocalStorageClient


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("filename", "content", "content_type", "folder"),
    [
        ("Modul AI Dasar.pdf", b"%PDF-1.4 nested storage", "application/pdf", "pdf"),
        (
            "Modul AI Dasar.docx",
            b"PK\x03\x04 docx nested storage",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "docx",
        ),
        (
            "Modul AI Dasar.pptx",
            b"PK\x03\x04 pptx nested storage",
            "application/vnd.openxmlformats-officedocument.presentationml.presentation",
            "pptx",
        ),
    ],
)
async def test_save_module_uses_nested_year_month_path_per_format(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    filename: str,
    content: bytes,
    content_type: str,
    folder: str,
) -> None:
    storage_root = tmp_path / "storage"
    monkeypatch.setattr(
        "app.integrations.storage.client.get_settings",
        lambda: SimpleNamespace(
            max_module_file_size_mb=20,
            storage_absolute_dir=storage_root,
            module_storage_absolute_dir=storage_root / "modules",
            module_storage_relative_dir=Path("modules"),
            public_file_base_url="/static/modules",
        ),
    )
    monkeypatch.setattr(
        LocalStorageClient,
        "_build_module_date_prefix",
        staticmethod(lambda suffix, now=None: Path(f"{suffix.lstrip('.')}/2026/05")),
    )

    stored = await LocalStorageClient().save_module(filename, content, content_type)

    assert stored.file_path.startswith(f"modules/{folder}/2026/05/")
    assert stored.stored_filename.startswith("modul-ai-dasar-")
    assert stored.stored_filename.endswith(Path(filename).suffix.lower())
    assert stored.absolute_path == storage_root / stored.file_path
    assert stored.absolute_path.read_bytes() == content


def test_build_public_url_keeps_nested_path() -> None:
    client = LocalStorageClient()

    assert (
        client.build_public_url("modules/pdf/2026/05/modul-ai-dasar-abc123.pdf")
        == "/static/modules/pdf/2026/05/modul-ai-dasar-abc123.pdf"
    )


def test_resolve_module_path_supports_nested_storage_path(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    storage_root = tmp_path / "storage"
    monkeypatch.setattr(
        "app.integrations.storage.client.get_settings",
        lambda: SimpleNamespace(storage_absolute_dir=storage_root),
    )

    resolved = LocalStorageClient.resolve_module_path("modules/pdf/2026/05/modul-ai-dasar.pdf")

    assert resolved == storage_root / "modules/pdf/2026/05/modul-ai-dasar.pdf"


def test_resolve_module_path_rejects_path_outside_storage(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    storage_root = tmp_path / "storage"
    monkeypatch.setattr(
        "app.integrations.storage.client.get_settings",
        lambda: SimpleNamespace(storage_absolute_dir=storage_root),
    )

    with pytest.raises(BadRequestError, match="Path file modul tidak valid"):
        LocalStorageClient.resolve_module_path("../escape.pdf")


@pytest.mark.asyncio
async def test_delete_module_removes_existing_file(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    storage_root = tmp_path / "storage"
    module_path = storage_root / "modules" / "pdf" / "2026" / "06" / "modul-ai-dasar.pdf"
    module_path.parent.mkdir(parents=True, exist_ok=True)
    module_path.write_bytes(b"demo")
    monkeypatch.setattr(
        "app.integrations.storage.client.get_settings",
        lambda: SimpleNamespace(storage_absolute_dir=storage_root),
    )

    await LocalStorageClient().delete_module("modules/pdf/2026/06/modul-ai-dasar.pdf")

    assert not module_path.exists()
