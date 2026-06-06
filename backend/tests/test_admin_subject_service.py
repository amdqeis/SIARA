from __future__ import annotations

from datetime import UTC, datetime

import pytest

from app.core.constants import UserRole
from app.core.exceptions import ConflictError
from app.core.rbac import CurrentUser
from app.models.class_migrations import ClassMigration
from app.models.classes import SchoolClass
from app.models.students import Student
from app.models.subjects import ClassSubject, Subject
from app.models.teachers import Teacher
from app.models.users import User
from app.services.class_service import ClassService
from app.services.migration_export_moderation_service import MigrationService
from app.services.student_service import StudentService
from app.services.subject_service import SubjectService
from app.services.teacher_service import TeacherService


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

    service = StudentService(session)  # type: ignore[arg-type]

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

    service = TeacherService(session)  # type: ignore[arg-type]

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

    service = StudentService(session)  # type: ignore[arg-type]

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
    service = SubjectService(session)  # type: ignore[arg-type]

    with pytest.raises(ConflictError, match="Kode mata pelajaran sudah digunakan"):
        await service._assert_subject_uniqueness(name="Matematika", code="MTK")


@pytest.mark.anyio
async def test_delete_subject_rejects_when_used_by_teaching_assignment() -> None:
    session = FakeSession()
    subject = Subject(id=7, name="Matematika")
    session.get_handler = lambda model, row_id: subject if model is Subject and row_id == 7 else None

    def scalar_handler(query: str):
        if "FROM teaching_assignments" in query:
            return 21
        return None

    session.scalar_handler = scalar_handler
    service = SubjectService(session)  # type: ignore[arg-type]

    with pytest.raises(ConflictError, match="assignment guru"):
        await service.delete_subject(7, actor=admin_actor())

    assert subject.deleted_at is None
    assert session.commit_calls == 0


@pytest.mark.anyio
async def test_delete_subject_rejects_when_used_by_active_module() -> None:
    session = FakeSession()
    subject = Subject(id=7, name="Matematika")
    session.get_handler = lambda model, row_id: subject if model is Subject and row_id == 7 else None

    def scalar_handler(query: str):
        if "FROM teaching_assignments" in query:
            return None
        if "FROM modules" in query:
            return 31
        return None

    session.scalar_handler = scalar_handler
    service = SubjectService(session)  # type: ignore[arg-type]

    with pytest.raises(ConflictError, match="pada modul"):
        await service.delete_subject(7, actor=admin_actor())

    assert subject.deleted_at is None
    assert session.commit_calls == 0


@pytest.mark.anyio
async def test_delete_subject_rejects_when_used_by_chat_session() -> None:
    session = FakeSession()
    subject = Subject(id=7, name="Matematika")
    session.get_handler = lambda model, row_id: subject if model is Subject and row_id == 7 else None

    def scalar_handler(query: str):
        if "FROM teaching_assignments" in query:
            return None
        if "FROM modules" in query:
            return None
        if "FROM chat_sessions" in query:
            return 41
        return None

    session.scalar_handler = scalar_handler
    service = SubjectService(session)  # type: ignore[arg-type]

    with pytest.raises(ConflictError, match="histori chat"):
        await service.delete_subject(7, actor=admin_actor())

    assert subject.deleted_at is None
    assert session.commit_calls == 0


@pytest.mark.anyio
async def test_delete_subject_soft_deletes_active_class_links_when_unused() -> None:
    session = FakeSession()
    subject = Subject(id=7, name="Matematika")
    active_row = ClassSubject(id=1, class_id=1, subject_id=7)
    active_row_two = ClassSubject(id=2, class_id=3, subject_id=7)
    session.get_handler = lambda model, row_id: subject if model is Subject and row_id == 7 else None
    session.scalar_handler = lambda _query: None
    session.scalars_handler = (
        lambda query: [active_row, active_row_two] if "FROM class_subjects" in query else []
    )
    service = SubjectService(session)  # type: ignore[arg-type]

    result = await service.delete_subject(7, actor=admin_actor())

    assert result == {"deleted": True, "id": 7, "detached_class_count": 2}
    assert subject.deleted_at is not None
    assert active_row.deleted_at is not None
    assert active_row_two.deleted_at is not None
    assert session.commit_calls >= 2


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
    service = ClassService(session)  # type: ignore[arg-type]

    async def fake_require_subject_method(self, _subject_id: int):
        return Subject(id=7, name="Matematika")

    monkeypatch.setattr(SubjectService, "_require_subject", fake_require_subject_method)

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


@pytest.mark.anyio
async def test_list_admin_classes_includes_homeroom_teacher_and_subject_counts() -> None:
    session = FakeSession()
    teacher_user = User(
        id=11,
        name="Bu Wali",
        email="wali@example.com",
        password_hash="x",
        role=UserRole.TEACHER,
        is_active=True,
    )
    teacher = Teacher(id=3, user_id=11, nip="NIP-3")
    teacher.user = teacher_user
    school_class = SchoolClass(
        id=7,
        name="7 Zubair",
        grade_level=7,
        homeroom_teacher_id=3,
        academic_year_id=1,
    )
    school_class.homeroom_teacher = teacher
    school_class.class_subjects = [
        ClassSubject(id=1, class_id=7, subject_id=2),
        ClassSubject(id=2, class_id=7, subject_id=5, deleted_at=datetime.now(UTC)),
        ClassSubject(id=3, class_id=7, subject_id=4),
    ]
    session.scalar_handler = lambda query: 1 if "count" in query.lower() else None
    session.scalars_handler = lambda query: [school_class] if "FROM classes" in query else []

    service = ClassService(session)  # type: ignore[arg-type]

    result = await service.list_admin_classes(page=1, page_size=20)

    assert result["total"] == 1
    item = result["items"][0]
    assert item["homeroom_teacher"] == {
        "id": 3,
        "user_id": 11,
        "name": "Bu Wali",
        "nip": "NIP-3",
    }
    assert item["homeroom_teacher_name"] == "Bu Wali"
    assert item["subject_count"] == 2
    assert item["assigned_subject_ids"] == [2, 4]


@pytest.mark.anyio
async def test_preview_migration_rejects_same_source_and_target_class() -> None:
    service = MigrationService(FakeSession())  # type: ignore[arg-type]

    with pytest.raises(ConflictError, match="tidak boleh sama"):
        await service.preview_migration(
            from_class_id=1,
            to_class_id=1,
            mode="selected",
            student_ids=[8],
        )


@pytest.mark.anyio
async def test_preview_migration_returns_students_from_source_class(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = FakeSession()
    student_user_1 = User(
        id=18,
        name="Siswa Migrasi 1",
        email="siswa1@example.com",
        password_hash="x",
        role=UserRole.STUDENT,
        is_active=True,
    )
    student_user_2 = User(
        id=19,
        name="Siswa Migrasi 2",
        email="siswa2@example.com",
        password_hash="x",
        role=UserRole.STUDENT,
        is_active=True,
    )
    source_class = SchoolClass(id=1, name="Kelas 1", grade_level=7, academic_year_id=1)
    student_1 = Student(id=8, user_id=18, nis="NIS-8", class_id=1)
    student_1.user = student_user_1
    student_1.school_class = source_class
    student_2 = Student(id=9, user_id=19, nis="NIS-9", class_id=1)
    student_2.user = student_user_2
    student_2.school_class = source_class
    session.scalars_handler = lambda query: [student_1, student_2] if "FROM students" in query else []

    async def fake_require_class(self, class_id: int):
        return SchoolClass(id=class_id, name=f"Kelas {class_id}", grade_level=7, academic_year_id=1)

    monkeypatch.setattr(ClassService, "_require_class", fake_require_class)
    service = MigrationService(session)  # type: ignore[arg-type]

    result = await service.preview_migration(
        from_class_id=1,
        to_class_id=2,
        mode="all",
        student_ids=[],
    )

    assert result == [
        {
            "id": 8,
            "user_id": 18,
            "nis": "NIS-8",
            "class_id": 1,
            "gender": None,
            "date_of_birth": None,
            "phone": None,
            "address": None,
            "deleted_at": None,
            "created_at": None,
            "updated_at": None,
            "user": {
                "id": 18,
                "name": "Siswa Migrasi 1",
                "email": "siswa1@example.com",
                "password_hash": "x",
                "role": UserRole.STUDENT,
                "is_active": True,
                "created_at": None,
                "updated_at": None,
            },
            "class": {
                "id": 1,
                "name": "Kelas 1",
                "grade_level": 7,
                "homeroom_teacher_id": None,
                "academic_year_id": 1,
                "deleted_at": None,
                "created_at": None,
                "updated_at": None,
            },
            "name": "Siswa Migrasi 1",
            "email": "siswa1@example.com",
            "is_active": True,
        },
        {
            "id": 9,
            "user_id": 19,
            "nis": "NIS-9",
            "class_id": 1,
            "gender": None,
            "date_of_birth": None,
            "phone": None,
            "address": None,
            "deleted_at": None,
            "created_at": None,
            "updated_at": None,
            "user": {
                "id": 19,
                "name": "Siswa Migrasi 2",
                "email": "siswa2@example.com",
                "password_hash": "x",
                "role": UserRole.STUDENT,
                "is_active": True,
                "created_at": None,
                "updated_at": None,
            },
            "class": {
                "id": 1,
                "name": "Kelas 1",
                "grade_level": 7,
                "homeroom_teacher_id": None,
                "academic_year_id": 1,
                "deleted_at": None,
                "created_at": None,
                "updated_at": None,
            },
            "name": "Siswa Migrasi 2",
            "email": "siswa2@example.com",
            "is_active": True,
        }
    ]


@pytest.mark.anyio
async def test_confirm_migration_updates_student_class_and_records_history(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = FakeSession()
    student = Student(id=8, user_id=18, nis="NIS-8", class_id=1)
    session.get_handler = lambda model, row_id: student if model is Student and row_id == 8 else None

    async def fake_preview_migration(self, from_class_id, to_class_id, mode, student_ids):
        assert (from_class_id, to_class_id, mode, student_ids) == (1, 2, "all", [])
        return [{"id": 8}]

    monkeypatch.setattr(MigrationService, "preview_migration", fake_preview_migration)
    service = MigrationService(session)  # type: ignore[arg-type]

    result = await service.confirm_migration(
        admin_actor(),
        {
            "from_class_id": 1,
            "to_class_id": 2,
            "academic_year_id": 3,
            "mode": "all",
            "student_ids": [],
            "reason": "Naik kelas",
        },
    )

    migrations = [item for item in session.added if isinstance(item, ClassMigration)]
    assert result == {"migrated_count": 1}
    assert student.class_id == 2
    assert len(migrations) == 1
    assert migrations[0].student_id == 8
    assert migrations[0].from_class_id == 1
    assert migrations[0].to_class_id == 2
    assert migrations[0].academic_year_id == 3
    assert migrations[0].migrated_by_admin_id == admin_actor().id
    assert migrations[0].reason == "Naik kelas"
