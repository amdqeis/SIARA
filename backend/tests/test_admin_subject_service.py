from __future__ import annotations

from datetime import UTC, datetime

import pytest

from app.core.constants import UserRole
from app.core.exceptions import ConflictError
from app.core.rbac import CurrentUser
from app.models.students import Student
from app.models.subjects import ClassSubject, Subject
from app.models.teachers import Teacher
from app.models.users import User
from app.services.mvp import MvpService


class FakeScalarResult:
    def __init__(self, values):
        self._values = values

    def all(self):
        return list(self._values)


class FakeSession:
    def __init__(self) -> None:
        self.scalar_handler = None
        self.scalars_handler = None
        self.get_handler = None
        self.added: list[object] = []
        self.executed: list[str] = []
        self.commit_calls = 0
        self.rollback_calls = 0
        self.refresh_calls = 0

    async def scalar(self, stmt):
        if self.scalar_handler is None:
            return None
        return self.scalar_handler(str(stmt))

    async def scalars(self, stmt):
        if self.scalars_handler is None:
            return FakeScalarResult([])
        return FakeScalarResult(self.scalars_handler(str(stmt)))

    async def get(self, model, row_id, **_kwargs):
        if self.get_handler is None:
            return None
        return self.get_handler(model, row_id)

    async def execute(self, stmt):
        self.executed.append(str(stmt))

    def add(self, value):
        self.added.append(value)

    async def commit(self):
        self.commit_calls += 1

    async def rollback(self):
        self.rollback_calls += 1

    async def refresh(self, _value):
        self.refresh_calls += 1


def admin_actor() -> CurrentUser:
    return CurrentUser(
        id=99,
        name="Admin",
        email="admin@example.com",
        role=UserRole.ADMIN,
        is_active=True,
    )


@pytest.mark.anyio
async def test_bulk_delete_school_users_hard_deletes_rows_and_skips_current_actor() -> None:
    session = FakeSession()
    teacher_a = Teacher(id=1, user_id=11, nip="NIP-1")
    teacher_a.user = User(id=11, name="Guru A", email="a@example.com", password_hash="x", role=UserRole.TEACHER, is_active=True)
    teacher_b = Teacher(id=2, user_id=99, nip="NIP-2")
    teacher_b.user = User(id=99, name="Guru B", email="b@example.com", password_hash="x", role=UserRole.TEACHER, is_active=True)
    session.scalars_handler = lambda query: [teacher_a, teacher_b] if "FROM teachers" in query else []

    service = MvpService(session)  # type: ignore[arg-type]

    result = await service.bulk_delete_school_users(role="teacher", ids=[1, 2], actor=admin_actor())

    assert result == {
        "deleted_count": 1,
        "skipped_current_user_count": 1,
        "deleted_ids": [1],
    }
    executed_sql = "\n".join(session.executed)
    assert teacher_a.deleted_at is None
    assert teacher_a.user.is_active is True
    assert teacher_b.deleted_at is None
    assert teacher_b.user.is_active is True
    assert "DELETE FROM modules" in executed_sql
    assert "DELETE FROM teaching_assignments" in executed_sql
    assert "UPDATE classes SET homeroom_teacher_id" in executed_sql
    assert "DELETE FROM teachers" in executed_sql
    assert "DELETE FROM users" in executed_sql
    assert "teachers.id = :id_1" in executed_sql
    assert "users.id = :id_1" in executed_sql
    assert session.commit_calls >= 1


@pytest.mark.anyio
async def test_delete_teacher_hard_deletes_profile_user_and_relations() -> None:
    session = FakeSession()
    teacher = Teacher(id=7, user_id=17, nip="NIP-7")
    teacher.user = User(id=17, name="Guru", email="guru@example.com", password_hash="x", role=UserRole.TEACHER, is_active=True)
    session.get_handler = lambda model, row_id: teacher if model is Teacher and row_id == 7 else None

    service = MvpService(session)  # type: ignore[arg-type]

    result = await service.delete_teacher(7, actor=admin_actor())

    executed_sql = "\n".join(session.executed)
    assert result == {"deleted": True, "id": 7}
    assert teacher.deleted_at is None
    assert teacher.user.is_active is True
    assert "UPDATE audit_logs SET user_id" in executed_sql
    assert "UPDATE moderation_violations SET user_id" in executed_sql
    assert "DELETE FROM export_logs" in executed_sql
    assert "DELETE FROM revoked_tokens" in executed_sql
    assert "DELETE FROM module_chunks" in executed_sql
    assert "DELETE FROM modules" in executed_sql
    assert "DELETE FROM teaching_assignments" in executed_sql
    assert "UPDATE classes SET homeroom_teacher_id" in executed_sql
    assert "DELETE FROM teachers" in executed_sql
    assert "DELETE FROM users" in executed_sql
    assert session.commit_calls >= 2


@pytest.mark.anyio
async def test_delete_student_hard_deletes_profile_user_and_relations() -> None:
    session = FakeSession()
    student = Student(id=8, user_id=18, nis="NIS-8", class_id=1)
    student.user = User(id=18, name="Siswa", email="siswa@example.com", password_hash="x", role=UserRole.STUDENT, is_active=True)
    session.get_handler = lambda model, row_id: student if model is Student and row_id == 8 else None

    service = MvpService(session)  # type: ignore[arg-type]

    result = await service.delete_student(8, actor=admin_actor())

    executed_sql = "\n".join(session.executed)
    assert result == {"deleted": True, "id": 8}
    assert student.deleted_at is None
    assert student.user.is_active is True
    assert "UPDATE audit_logs SET user_id" in executed_sql
    assert "UPDATE moderation_violations SET user_id" in executed_sql
    assert "DELETE FROM export_logs" in executed_sql
    assert "DELETE FROM revoked_tokens" in executed_sql
    assert "DELETE FROM chat_messages" in executed_sql
    assert "DELETE FROM chat_sessions" in executed_sql
    assert "DELETE FROM chat_limits" in executed_sql
    assert "DELETE FROM class_migrations" in executed_sql
    assert "DELETE FROM students" in executed_sql
    assert "DELETE FROM users" in executed_sql
    assert session.commit_calls >= 2


@pytest.mark.anyio
async def test_assert_subject_uniqueness_rejects_active_duplicate_code() -> None:
    session = FakeSession()

    def scalar_handler(query: str):
        if "subjects.name" in query:
            return None
        if "subjects.code" in query:
            return 12
        return None

    session.scalar_handler = scalar_handler
    service = MvpService(session)  # type: ignore[arg-type]

    with pytest.raises(ConflictError, match="Kode mata pelajaran sudah digunakan"):
        await service._assert_subject_uniqueness(name="Matematika", code="MTK")


@pytest.mark.anyio
async def test_assign_subject_classes_reuses_archived_rows_and_soft_deletes_removed_rows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = FakeSession()
    active_row = ClassSubject(id=1, class_id=1, subject_id=7)
    archived_row = ClassSubject(
        id=2,
        class_id=3,
        subject_id=7,
        deleted_at=datetime.now(UTC),
    )

    def scalars_handler(query: str):
        if "FROM class_subjects" in query:
            return [active_row, archived_row]
        if "FROM classes" in query:
            return []
        return []

    session.scalars_handler = scalars_handler
    service = MvpService(session)  # type: ignore[arg-type]

    async def fake_require_subject(_subject_id: int):
        return Subject(id=7, name="Matematika")

    monkeypatch.setattr(service, "_require_subject", fake_require_subject)

    async def fake_scalars(stmt):
        query = str(stmt)
        if "FROM classes" in query:
            class_a = type("ClassRow", (), {"id": 3, "deleted_at": None})()
            class_b = type("ClassRow", (), {"id": 5, "deleted_at": None})()
            return FakeScalarResult([class_a, class_b])
        return FakeScalarResult(scalars_handler(query))

    session.scalars = fake_scalars  # type: ignore[method-assign]

    result = await service.assign_subject_classes(subject_id=7, class_ids=[3, 5], actor=admin_actor())

    assert result["assigned_count"] == 2
    assert result["added_count"] == 2
    assert result["removed_count"] == 1
    assert active_row.deleted_at is not None
    assert archived_row.deleted_at is None
    class_subject_rows = [item for item in session.added if isinstance(item, ClassSubject)]
    assert len(class_subject_rows) == 1
    assert class_subject_rows[0].class_id == 5
