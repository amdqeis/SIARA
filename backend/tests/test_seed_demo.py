from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace

import pytest

from app.core.constants import ExportType, MessageSenderType, ModuleProcessingStatus, ModuleStatus, UserRole
from app.core.exceptions import BadRequestError
from app.core.security import hash_password, verify_password
from app.models.users import User
from app.scripts.seed_data import DEMO_CREDENTIALS, build_seed_blueprint
from app.scripts.seed_demo import (
    _clear_demo_modules,
    _ensure_non_production_seed,
    reset_database,
    seed_demo,
    seed_users_and_profiles,
)


def test_seed_blueprint_covers_expected_record_counts() -> None:
    blueprint = build_seed_blueprint()

    assert len(blueprint["academic_years"]) == 2
    assert len(blueprint["users"]) == 10
    assert len(blueprint["teachers"]) == 4
    assert len(blueprint["classes"]) == 8
    assert len(blueprint["subjects"]) == 3
    assert len(blueprint["class_subjects"]) == 9
    assert len(blueprint["teaching_assignments"]) == 7
    assert len(blueprint["students"]) == 5
    assert len(blueprint["modules"]) == 4
    assert len(blueprint["module_chunks"]) == 6
    assert len(blueprint["chat_sessions"]) == 4
    assert len(blueprint["chat_messages"]) == 10
    assert len(blueprint["chat_limits"]) == 2
    assert len(blueprint["class_migrations"]) == 1
    assert len(blueprint["audit_logs"]) == 4
    assert len(blueprint["export_logs"]) == 2
    assert len(blueprint["moderation_violations"]) == 1


def test_seed_blueprint_relations_and_constraints_are_coherent() -> None:
    blueprint = build_seed_blueprint()

    academic_year_ids = {row["id"] for row in blueprint["academic_years"]}
    subject_ids = {row["id"] for row in blueprint["subjects"]}
    user_ids = {row["id"] for row in blueprint["users"]}
    teacher_ids = {row["id"] for row in blueprint["teachers"]}
    class_ids = {row["id"] for row in blueprint["classes"]}
    student_ids = {row["id"] for row in blueprint["students"]}
    module_ids = {row["id"] for row in blueprint["modules"]}
    assignment_scope = {
        (row["class_id"], row["subject_id"]) for row in blueprint["class_subjects"]
    }

    assert sum(row["is_active"] for row in blueprint["academic_years"]) == 1
    assert {row["role"] for row in blueprint["users"]} == {
        UserRole.ADMIN,
        UserRole.TEACHER,
        UserRole.STUDENT,
    }

    assert all(row["user_id"] in user_ids for row in blueprint["teachers"])
    assert all(row["academic_year_id"] in academic_year_ids for row in blueprint["classes"])
    assert all(row["homeroom_teacher_id"] in teacher_ids for row in blueprint["classes"])
    assert [row["name"] for row in blueprint["classes"]] == [
        "7 Zubair",
        "7 Aisyah",
        "8 Abu Bakar",
        "8 Utsman",
        "8 Fatimah",
        "8 Hajar",
        "9 Umar",
        "9 Khadijah",
    ]

    for row in blueprint["class_subjects"]:
        assert row["class_id"] in class_ids
        assert row["subject_id"] in subject_ids

    for row in blueprint["teaching_assignments"]:
        assert row["teacher_id"] in teacher_ids
        assert row["class_id"] in class_ids
        assert row["subject_id"] in subject_ids
        assert row["academic_year_id"] in academic_year_ids
        assert (row["class_id"], row["subject_id"]) in assignment_scope

    for row in blueprint["students"]:
        assert row["user_id"] in user_ids
        assert row["class_id"] in class_ids

    for row in blueprint["modules"]:
        assert row["teacher_id"] in teacher_ids
        assert row["class_id"] in class_ids
        assert row["subject_id"] in subject_ids
        assert row["file_path"].startswith("modules/pdf/")
        assert row["original_filename"].endswith(".pdf")
        assert row["stored_filename"].endswith(".pdf")
        assert row["file_size"] > 0
        assert row["mime_type"] == "application/pdf"
        assert row["status"] in {ModuleStatus.PUBLISHED, ModuleStatus.ARCHIVED}
        assert row["processing_status"] in {
            ModuleProcessingStatus.PENDING.value,
            ModuleProcessingStatus.PROCESSED.value,
        }
        assert row["chunk_count"] >= 0
        if row["processing_status"] == ModuleProcessingStatus.PROCESSED.value:
            assert isinstance(row["processed_at"], datetime)
        assert (row["teacher_id"], row["class_id"], row["subject_id"]) in {
            (assignment["teacher_id"], assignment["class_id"], assignment["subject_id"])
            for assignment in blueprint["teaching_assignments"]
        }

    for row in blueprint["module_chunks"]:
        assert row["module_id"] in module_ids
        assert isinstance(row["embedding_values"], list)
        assert row["embedding_values"]

    for row in blueprint["chat_sessions"]:
        assert row["student_id"] in student_ids
        assert row["class_id"] in class_ids
        assert row["subject_id"] in subject_ids
        assert row["academic_year_id"] in academic_year_ids

    chat_session_ids = {row["id"] for row in blueprint["chat_sessions"]}
    for row in blueprint["chat_messages"]:
        assert row["chat_session_id"] in chat_session_ids
        assert row["sender_type"] in {MessageSenderType.STUDENT, MessageSenderType.AI}

    for row in blueprint["chat_limits"]:
        assert row["student_id"] in student_ids
        assert row["used_count"] <= row["limit_count"]

    migration = blueprint["class_migrations"][0]
    assert migration["student_id"] in student_ids
    assert migration["from_class_id"] in class_ids
    assert migration["to_class_id"] in class_ids
    assert migration["from_class_id"] != migration["to_class_id"]
    assert migration["migrated_by_admin_id"] in user_ids

    assert all(row["user_id"] in user_ids for row in blueprint["audit_logs"])
    assert all(row["user_id"] in user_ids for row in blueprint["export_logs"])
    assert all(row["export_type"] is ExportType.CHAT_HISTORY_PDF for row in blueprint["export_logs"])
    assert blueprint["moderation_violations"][0]["user_id"] in user_ids


def test_seed_demo_credentials_are_deterministic_and_hashable() -> None:
    blueprint = build_seed_blueprint()
    users_by_email = {row["email"]: row for row in blueprint["users"]}

    assert users_by_email[DEMO_CREDENTIALS["admin"]["email"]]["role"] is UserRole.ADMIN
    assert users_by_email[DEMO_CREDENTIALS["student_7a"]["email"]]["role"] is UserRole.STUDENT

    for credentials in DEMO_CREDENTIALS.values():
        hashed = hash_password(credentials["password"])
        assert verify_password(credentials["password"], hashed) is True
        assert hashed.startswith("$2")


@pytest.mark.asyncio
async def test_seed_users_and_profiles_uses_security_hash_password(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []

    def fake_hash_password(password: str) -> str:
        calls.append(password)
        return f"hashed:{password}"

    class DummySession:
        def __init__(self) -> None:
            self.added_users: list[User] = []
            self.flush_calls = 0

        def add_all(self, rows) -> None:
            for row in rows:
                if isinstance(row, User):
                    self.added_users.append(row)

        async def flush(self) -> None:
            self.flush_calls += 1

    blueprint = {
        "users": [
            {
                "id": 1,
                "name": "Admin",
                "email": "admin@example.com",
                "password": "secret-admin",
                "role": UserRole.ADMIN,
                "is_active": True,
            },
            {
                "id": 2,
                "name": "Siswa",
                "email": "siswa@example.com",
                "password": "secret-student",
                "role": UserRole.STUDENT,
                "is_active": True,
            },
        ],
        "teachers": [],
    }
    session = DummySession()

    monkeypatch.setattr("app.scripts.seed_demo.hash_password", fake_hash_password)

    await seed_users_and_profiles(session, blueprint)

    assert calls == ["secret-admin", "secret-student"]
    assert [user.password_hash for user in session.added_users] == [
        "hashed:secret-admin",
        "hashed:secret-student",
    ]
    assert session.flush_calls == 2


def test_legacy_password_hashes_are_not_supported() -> None:
    legacy_hash = "pbkdf2_sha256$390000$abcdef0123456789$deadbeef"

    assert verify_password("secret", legacy_hash) is False


def test_seed_blueprint_uses_non_versioned_api_paths() -> None:
    blueprint = build_seed_blueprint()

    assert blueprint["moderation_violations"][0]["path"] == "/api/moderation/check"


def test_clear_demo_modules_empties_modules_and_chunks_only() -> None:
    blueprint = build_seed_blueprint()

    cleared = _clear_demo_modules(blueprint)

    assert len(cleared["modules"]) == 0
    assert len(cleared["module_chunks"]) == 0
    assert len(cleared["users"]) == len(blueprint["users"])
    assert len(cleared["teachers"]) == len(blueprint["teachers"])


def test_seed_demo_blocks_production_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "app.scripts.seed_demo.get_settings",
        lambda: SimpleNamespace(app_env="production"),
    )

    with pytest.raises(BadRequestError, match="production"):
        _ensure_non_production_seed()


@pytest.mark.asyncio
async def test_reset_database_uses_metadata_drop_and_create(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    call_order: list[str] = []

    def fake_drop_all(connection) -> None:
        assert connection == "sync-connection"
        call_order.append("drop_all")

    def fake_create_all(connection) -> None:
        assert connection == "sync-connection"
        call_order.append("create_all")

    class DummyConnection:
        async def run_sync(self, fn) -> None:
            fn("sync-connection")

    class DummyBeginContext:
        async def __aenter__(self):
            return DummyConnection()

        async def __aexit__(self, exc_type, exc, tb):
            return False

    class DummyEngine:
        def begin(self):
            return DummyBeginContext()

    monkeypatch.setattr("app.scripts.seed_demo._get_engine", lambda: DummyEngine())
    monkeypatch.setattr("app.scripts.seed_demo.Base.metadata.drop_all", fake_drop_all)
    monkeypatch.setattr("app.scripts.seed_demo.Base.metadata.create_all", fake_create_all)

    await reset_database()

    assert call_order == ["drop_all", "create_all"]


@pytest.mark.asyncio
async def test_seed_demo_resets_schema_then_runs_seed_steps_in_order(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    call_order: list[str] = []

    async def fake_reset_database() -> None:
        call_order.append("drop_all")
        call_order.append("create_all")

    async def fake_seed_users_and_profiles(session, blueprint) -> None:
        assert blueprint == {"users": [{"id": "demo"}], "modules": [], "module_chunks": []}
        call_order.append("seed_users_and_profiles")

    async def fake_seed_academic_structure(session, blueprint) -> None:
        call_order.append("seed_academic_structure")

    async def fake_seed_learning_content(session, blueprint) -> None:
        call_order.append("seed_learning_content")

    async def fake_seed_student_activity(session, blueprint) -> None:
        call_order.append("seed_student_activity")

    async def fake_seed_operational_logs(session, blueprint) -> None:
        call_order.append("seed_operational_logs")

    async def fake_synchronize_primary_key_sequences(session) -> None:
        call_order.append("synchronize_primary_key_sequences")

    class DummySession:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def commit(self) -> None:
            call_order.append("commit")

    monkeypatch.setattr(
        "app.scripts.seed_demo.get_settings",
        lambda: SimpleNamespace(app_env="dev"),
    )
    monkeypatch.setattr(
        "app.scripts.seed_demo.build_seed_blueprint",
        lambda: {"users": [{"id": "demo"}]},
    )
    monkeypatch.setattr("app.scripts.seed_demo.reset_database", fake_reset_database)
    monkeypatch.setattr("app.scripts.seed_demo.seed_users_and_profiles", fake_seed_users_and_profiles)
    monkeypatch.setattr("app.scripts.seed_demo.seed_academic_structure", fake_seed_academic_structure)
    monkeypatch.setattr("app.scripts.seed_demo.seed_learning_content", fake_seed_learning_content)
    monkeypatch.setattr("app.scripts.seed_demo.seed_student_activity", fake_seed_student_activity)
    monkeypatch.setattr("app.scripts.seed_demo.seed_operational_logs", fake_seed_operational_logs)
    monkeypatch.setattr(
        "app.scripts.seed_demo.synchronize_primary_key_sequences",
        fake_synchronize_primary_key_sequences,
    )
    monkeypatch.setattr(
        "app.scripts.seed_demo.SEED_STEPS",
        (
            fake_seed_users_and_profiles,
            fake_seed_academic_structure,
            fake_seed_learning_content,
            fake_seed_student_activity,
            fake_seed_operational_logs,
        ),
    )
    monkeypatch.setattr(
        "app.scripts.seed_demo._get_session_factory",
        lambda: lambda: DummySession(),
    )

    await seed_demo()

    assert call_order == [
        "drop_all",
        "create_all",
        "seed_users_and_profiles",
        "seed_academic_structure",
        "seed_learning_content",
        "seed_student_activity",
        "seed_operational_logs",
        "synchronize_primary_key_sequences",
        "commit",
    ]
