from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from app.core.exceptions import BadRequestError
from app.scripts.seed_demo_lite import build_lite_seed_blueprint, seed_demo_lite


def test_lite_seed_blueprint_keeps_only_core_profiles_and_minimum_fk() -> None:
    blueprint = build_lite_seed_blueprint()

    assert len(blueprint["academic_years"]) == 1
    assert len(blueprint["users"]) == 10
    assert len(blueprint["teachers"]) == 4
    assert len(blueprint["classes"]) == 8
    assert len(blueprint["students"]) == 5

    for key in (
        "subjects",
        "class_subjects",
        "teaching_assignments",
        "modules",
        "module_chunks",
        "chat_sessions",
        "chat_messages",
        "chat_limits",
        "class_migrations",
        "audit_logs",
        "export_logs",
        "moderation_violations",
    ):
        assert blueprint[key] == []


def test_lite_seed_blueprint_keeps_student_references_valid() -> None:
    blueprint = build_lite_seed_blueprint()

    academic_year_ids = {row["id"] for row in blueprint["academic_years"]}
    class_ids = {row["id"] for row in blueprint["classes"]}
    user_ids = {row["id"] for row in blueprint["users"]}
    teacher_ids = {row["id"] for row in blueprint["teachers"]}

    assert academic_year_ids == {2}
    assert class_ids == {1, 2, 3, 4, 5, 6, 7, 8}

    assert all(row["user_id"] in user_ids for row in blueprint["teachers"])
    assert all(row["homeroom_teacher_id"] in teacher_ids for row in blueprint["classes"])
    assert all(row["academic_year_id"] in academic_year_ids for row in blueprint["classes"])
    assert all(row["user_id"] in user_ids for row in blueprint["students"])
    assert all(row["class_id"] in class_ids for row in blueprint["students"])


def test_lite_seed_blocks_production_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "app.scripts.seed_demo.get_settings",
        lambda: SimpleNamespace(app_env="production"),
    )

    with pytest.raises(BadRequestError, match="production"):
        import asyncio

        asyncio.run(seed_demo_lite())


@pytest.mark.asyncio
async def test_seed_demo_lite_resets_schema_runs_core_steps_and_never_writes_module_files(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    call_order: list[str] = []

    async def fake_reset_database() -> None:
        call_order.append("drop_all")
        call_order.append("create_all")

    async def fake_seed_users_and_profiles(session, blueprint) -> None:
        assert blueprint["modules"] == []
        assert blueprint["module_chunks"] == []
        call_order.append("seed_users_and_profiles")

    async def fake_seed_academic_structure(session, blueprint) -> None:
        assert len(blueprint["academic_years"]) == 1
        assert len(blueprint["classes"]) == 8
        call_order.append("seed_academic_structure")

    async def fake_seed_student_activity(session, blueprint) -> None:
        assert len(blueprint["students"]) == 5
        assert blueprint["chat_sessions"] == []
        call_order.append("seed_student_activity")

    async def fake_synchronize_primary_key_sequences(session) -> None:
        call_order.append("synchronize_primary_key_sequences")

    class DummySession:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def commit(self) -> None:
            call_order.append("commit")

    def fail_if_module_file_written(self, data: bytes) -> int:
        raise AssertionError("seed_demo_lite tidak boleh membuat file modul.")

    monkeypatch.setattr(
        "app.scripts.seed_demo.get_settings",
        lambda: SimpleNamespace(app_env="dev"),
    )
    monkeypatch.setattr("app.scripts.seed_demo_lite.reset_database", fake_reset_database)
    monkeypatch.setattr(
        "app.scripts.seed_demo_lite.seed_users_and_profiles",
        fake_seed_users_and_profiles,
    )
    monkeypatch.setattr(
        "app.scripts.seed_demo_lite.seed_academic_structure",
        fake_seed_academic_structure,
    )
    monkeypatch.setattr(
        "app.scripts.seed_demo_lite.seed_student_activity",
        fake_seed_student_activity,
    )
    monkeypatch.setattr(
        "app.scripts.seed_demo_lite.synchronize_primary_key_sequences",
        fake_synchronize_primary_key_sequences,
    )
    monkeypatch.setattr(
        "app.scripts.seed_demo_lite._get_session_factory",
        lambda: lambda: DummySession(),
    )
    monkeypatch.setattr(Path, "write_bytes", fail_if_module_file_written)

    await seed_demo_lite()

    assert call_order == [
        "drop_all",
        "create_all",
        "seed_users_and_profiles",
        "seed_academic_structure",
        "seed_student_activity",
        "synchronize_primary_key_sequences",
        "commit",
    ]
