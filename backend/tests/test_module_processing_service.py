from __future__ import annotations

from typing import Any

import pytest

from app.core.constants import ModuleStatus
from app.core.exceptions import BadRequestError, UpstreamTimeoutError
from app.db import import_models as _import_models  # noqa: F401
from app.models.module_processing import ModuleChunk
from app.models.modules import LearningModule
from app.services import module_service as mvp_module
from app.services.module_service import ModuleService


class DummySession:
    def __init__(self, *, scalar_result: Any = None) -> None:
        self.scalar_result = scalar_result
        self.commit_count = 0
        self.rollback_count = 0
        self.next_chunk_id = 1
        self.updates: list[dict[str, Any]] = []
        self.deletes: list[Any] = []

    def add(self, obj: Any) -> None:
        if isinstance(obj, ModuleChunk) and getattr(obj, "id", None) is None:
            obj.id = self.next_chunk_id
            self.next_chunk_id += 1

    async def flush(self) -> None:
        return None

    async def scalar(self, statement) -> Any:
        return self.scalar_result

    async def execute(self, statement) -> None:
        values = getattr(statement, "_values", None)
        if values:
            parsed: dict[str, Any] = {}
            for column, value in values.items():
                key = getattr(column, "key", str(column))
                parsed[key] = getattr(value, "value", value)
            self.updates.append(parsed)
            return None
        self.deletes.append(statement)
        return None

    async def commit(self) -> None:
        self.commit_count += 1

    async def rollback(self) -> None:
        self.rollback_count += 1


class DummyStorage:
    def __init__(self) -> None:
        self.deleted_paths: list[str] = []

    async def delete_module(self, relative_path: str) -> None:
        self.deleted_paths.append(relative_path)


def build_module(module_id: int = 1) -> LearningModule:
    return LearningModule(
        id=module_id,
        teacher_id=1,
        subject_id=2,
        class_id=2,
        title="Modul IPA",
        description="Demo",
        file_path="modules/pdf/2026/05/modul-ipa.pdf",
        original_filename="modul-ipa.pdf",
        stored_filename="modul-ipa.pdf",
        file_size=1024,
        mime_type="application/pdf",
        status=ModuleStatus.PUBLISHED,
        processing_status="pending",
        processing_error=None,
        processed_at=None,
        chunk_count=0,
    )


@pytest.mark.anyio
async def test_delete_teacher_module_hard_deletes_chunks_module_and_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = DummySession()
    service = ModuleService(session)
    storage = DummyStorage()
    service.storage = storage  # type: ignore[assignment]
    module = build_module(module_id=7)

    async def fake_get_owned_module(current_user, module_id: int) -> LearningModule:
        assert current_user.id == 1
        assert module_id == module.id
        return module

    audit_calls: list[dict[str, Any]] = []

    async def fake_write_audit_log(**kwargs: Any) -> None:
        audit_calls.append(kwargs)

    monkeypatch.setattr(service, "_get_owned_module", fake_get_owned_module)
    monkeypatch.setattr(service, "_write_audit_log", fake_write_audit_log)

    current_user = type("CurrentUser", (), {"id": 1})()
    result = await service.delete_teacher_module(current_user, module.id)

    executed_sql = [str(statement) for statement in session.deletes]
    assert result == {"deleted": True, "id": module.id}
    assert len(executed_sql) == 2
    assert "DELETE FROM module_chunks" in executed_sql[0]
    assert "DELETE FROM modules" in executed_sql[1]
    assert module.deleted_at is None
    assert session.commit_count == 1
    assert storage.deleted_paths == [module.file_path]
    assert audit_calls == [
        {
            "user_id": current_user.id,
            "action": "DELETE_MODULE",
            "target_type": "modules",
            "target_id": module.id,
        }
    ]


@pytest.mark.anyio
async def test_delete_admin_module_hard_deletes_chunks_module_and_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = DummySession()
    service = ModuleService(session)
    storage = DummyStorage()
    service.storage = storage  # type: ignore[assignment]
    module = build_module(module_id=9)

    async def fake_require_module(module_id: int) -> LearningModule:
        assert module_id == module.id
        return module

    audit_calls: list[dict[str, Any]] = []

    async def fake_write_audit_log(**kwargs: Any) -> None:
        audit_calls.append(kwargs)

    monkeypatch.setattr(service, "_require_module", fake_require_module)
    monkeypatch.setattr(service, "_write_audit_log", fake_write_audit_log)

    current_user = type("CurrentUser", (), {"id": 2})()
    result = await service.delete_admin_module(module.id, current_user)

    executed_sql = [str(statement) for statement in session.deletes]
    assert result == {"deleted": True, "id": module.id}
    assert len(executed_sql) == 2
    assert "DELETE FROM module_chunks" in executed_sql[0]
    assert "DELETE FROM modules" in executed_sql[1]
    assert session.commit_count == 1
    assert storage.deleted_paths == [module.file_path]
    assert audit_calls == [
        {
            "user_id": current_user.id,
            "action": "ADMIN_DELETE_MODULE",
            "target_type": "modules",
            "target_id": module.id,
        }
    ]


@pytest.mark.anyio
async def test_process_module_transitions_to_processed(monkeypatch: pytest.MonkeyPatch) -> None:
    session = DummySession()
    service = ModuleService(session)
    module = build_module()

    async def fake_require_module(module_id: int) -> LearningModule:
        assert module_id == module.id
        return module

    async def fake_process_module_entity(
        module_obj: LearningModule,
        *,
        force_reindex: bool = False,
        source_text: str | None = None,
    ) -> list[ModuleChunk]:
        assert module_obj is module
        assert force_reindex is False
        return [
            ModuleChunk(module_id=module.id, content="chunk 1", page_number=1),
            ModuleChunk(module_id=module.id, content="chunk 2", page_number=2),
        ]

    monkeypatch.setattr(service, "_require_module", fake_require_module)
    monkeypatch.setattr(service, "_process_module_entity", fake_process_module_entity)

    result = await service.process_module(module.id)

    assert result == {"processed_chunks": 2, "module_id": module.id}
    assert session.updates[0]["processing_status"] == "processing"
    assert session.updates[-1]["processing_status"] == "processed"
    assert session.updates[-1]["chunk_count"] == 2


@pytest.mark.anyio
async def test_process_module_marks_failed_when_extraction_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = DummySession()
    service = ModuleService(session)
    module = build_module()

    async def fake_require_module(module_id: int) -> LearningModule:
        return module

    monkeypatch.setattr(service, "_require_module", fake_require_module)
    monkeypatch.setattr(
        mvp_module,
        "extract_text_from_path",
        lambda _path: (_ for _ in ()).throw(BadRequestError("File modul tidak memiliki teks yang dapat diproses.")),
    )

    with pytest.raises(BadRequestError, match="tidak memiliki teks"):
        await service.process_module(module.id)

    assert session.rollback_count == 1
    assert session.updates[0]["processing_status"] == "processing"
    assert session.updates[-1]["processing_status"] == "failed"
    assert "tidak memiliki teks" in session.updates[-1]["processing_error"]


@pytest.mark.anyio
async def test_process_module_entity_keeps_chunks_when_embedding_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = DummySession()
    service = ModuleService(session)
    module = build_module()

    monkeypatch.setattr(
        mvp_module,
        "extract_text_from_path",
        lambda _path: " ".join(f"kata{i}" for i in range(200)),
    )

    class FailingEmbeddingClient:
        async def index_chunk(self, chunk_id: int, content: str) -> str:
            return f"idx:{chunk_id}"

        async def embed_text(self, content: str) -> list[float]:
            raise UpstreamTimeoutError("Gemini embedding timeout.")

    monkeypatch.setattr(mvp_module, "GeminiEmbeddingClient", FailingEmbeddingClient)

    created = await service._process_module_entity(module)

    assert created
    assert all(chunk.embedding_id for chunk in created)
    assert all(chunk.embedding_values is None for chunk in created)
    assert all(chunk.embedding_vector is None for chunk in created)


@pytest.mark.anyio
async def test_process_module_entity_commits_progress_for_large_module(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = DummySession()
    service = ModuleService(session)
    module = build_module()

    monkeypatch.setattr(
        mvp_module,
        "extract_text_from_path",
        lambda _path: " ".join(" ".join("panjang" for _ in range(12)) + "." for _ in range(500)),
    )

    class SuccessfulEmbeddingClient:
        async def index_chunk(self, chunk_id: int, content: str) -> str:
            return f"idx:{chunk_id}"

        async def embed_text(self, content: str) -> list[float]:
            return [0.1, 0.2, 0.3]

    monkeypatch.setattr(mvp_module, "GeminiEmbeddingClient", SuccessfulEmbeddingClient)

    created = await service._process_module_entity(module)

    assert len(created) > 10
    assert session.commit_count >= 2
    progress_updates = [update for update in session.updates if update.get("processing_status") == "processing"]
    assert progress_updates
    assert progress_updates[-1]["chunk_count"] == len(created)
