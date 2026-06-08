from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from app.core.constants import MessageSenderType, ModuleStatus, UserRole
from app.core.rbac import CurrentUser
from app.integrations.storage.client import StoredModuleFile
from app.models.academic_years import AcademicYear
from app.models.chat import ChatMessage, ChatSession
from app.models.chat_limits import ChatLimit
from app.models.classes import SchoolClass
from app.models.modules import LearningModule
from app.models.students import Student
from app.models.subjects import Subject
from app.models.teachers import Teacher
from app.models.teaching_assignments import TeachingAssignment
from app.models.users import User
from app.services.chat_history_service import ChatHistoryService
from app.services.chat_service import ChatService
from app.services.module_service import ModuleService
from app.services.teacher_service import TeacherService
from app.services.user_service import UserService


class DummyChatSession:
    def __init__(self, chat_session: ChatSession) -> None:
        self.chat_session = chat_session
        self.added_messages: list[ChatMessage] = []
        self.commit_count = 0
        self.rollback_count = 0
        self.audit_rows: list[Any] = []

    async def get(self, model: type, row_id: int, **kwargs: Any) -> ChatSession | None:
        assert model is ChatSession
        assert row_id == self.chat_session.id
        return self.chat_session

    def add_all(self, rows: list[ChatMessage]) -> None:
        for index, row in enumerate(rows, start=1):
            row.id = index
            self.added_messages.append(row)

    def add(self, row: Any) -> None:
        self.audit_rows.append(row)

    async def commit(self) -> None:
        self.commit_count += 1

    async def rollback(self) -> None:
        self.rollback_count += 1


class DummyTeacherSession:
    def __init__(self, teacher: Teacher) -> None:
        self.teacher = teacher
        self.scalar_calls: list[object] = []
        self.get_calls: list[object] = []

    async def scalar(self, stmt):  # type: ignore[no-untyped-def]
        self.scalar_calls.append(stmt)
        return self.teacher

    async def get(self, model: type, row_id: int, **kwargs: Any):  # type: ignore[no-untyped-def]
        self.get_calls.append((model, row_id, kwargs))
        raise AssertionError("TeacherService should not use session.get() here")


class ExplodingRelation:
    def __getattr__(self, name: str) -> object:
        raise AssertionError(f"lazy load accessed: {name}")


class ModuleSession:
    def __init__(self, *, get_results: list[LearningModule]) -> None:
        self.get_results = list(get_results)
        self.get_calls: list[tuple[type, int, dict[str, Any]]] = []
        self.commit_count = 0
        self.rollback_count = 0
        self.execute_calls: list[Any] = []
        self.added_rows: list[Any] = []

    def add(self, row: Any) -> None:
        self.added_rows.append(row)
        if isinstance(row, LearningModule) and row.id is None:
            row.id = 101
            row.__dict__["teacher"] = ExplodingRelation()
            row.__dict__["school_class"] = ExplodingRelation()
            row.__dict__["subject"] = ExplodingRelation()

    async def get(self, model: type, row_id: int, **kwargs: Any) -> LearningModule | None:
        self.get_calls.append((model, row_id, kwargs))
        if model is not LearningModule:
            return None
        if self.get_results:
            return self.get_results.pop(0)
        return None

    async def scalar(self, statement: Any) -> Any:
        self.get_calls.append((LearningModule, 0, {}))
        if self.get_results:
            return self.get_results.pop(0)
        return None

    async def execute(self, statement) -> None:  # type: ignore[no-untyped-def]
        self.execute_calls.append(statement)

    async def commit(self) -> None:
        self.commit_count += 1

    async def rollback(self) -> None:
        self.rollback_count += 1

    async def refresh(self, obj: Any) -> None:
        return None


def build_loaded_module(
    *,
    module_id: int,
    file_path: str,
    title: str = "Modul IPA",
    status: ModuleStatus = ModuleStatus.PUBLISHED,
) -> LearningModule:
    teacher_user = User(
        id=3,
        name="Bu Guru",
        email="guru@example.com",
        role=UserRole.TEACHER,
        password_hash="x",
    )
    teacher = Teacher(id=2, user_id=teacher_user.id, nip="G-1", user=teacher_user)
    school_class = SchoolClass(id=6, name="7A", grade_level=7, academic_year_id=1)
    subject = Subject(id=5, name="IPA", code="IPA")
    module = LearningModule(
        id=module_id,
        teacher_id=teacher.id,
        subject_id=subject.id,
        class_id=school_class.id,
        title=title,
        file_path=file_path,
        original_filename=Path(file_path).name,
        stored_filename=Path(file_path).name,
        file_size=123,
        mime_type="application/pdf",
        status=status,
        processing_status="processed" if status == ModuleStatus.ARCHIVED else "pending",
        processing_error=None,
        processed_at=None,
        chunk_count=2,
    )
    module.teacher = teacher
    module.school_class = school_class
    module.subject = subject
    return module


def build_exploding_module(*, module_id: int, file_path: str) -> LearningModule:
    module = build_loaded_module(
        module_id=module_id,
        file_path=file_path,
    )
    module.__dict__["teacher"] = ExplodingRelation()
    module.__dict__["school_class"] = ExplodingRelation()
    module.__dict__["subject"] = ExplodingRelation()
    return module


@pytest.mark.anyio
async def test_create_chat_message_uses_refactored_moderation_service_import(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    chat_session = ChatSession(
        id=7,
        student_id=11,
        class_id=3,
        subject_id=5,
        academic_year_id=1,
        title="Sesi IPA",
    )
    session = DummyChatSession(chat_session)
    service = ChatService(session)  # type: ignore[arg-type]

    async def fake_student_for_user(self: UserService, user_id: int) -> Any:
        assert user_id == 42
        return type("StudentRow", (), {"id": 11})()

    async def fake_consume_chat_limit(student_id: int) -> None:
        assert student_id == 11

    async def fake_retrieve_context(class_id: int, subject_id: int, query: str) -> list[str]:
        assert (class_id, subject_id, query) == (3, 5, "Jelaskan fotosintesis")
        return ["Materi fotosintesis"]

    async def fake_generate_ai_answer(
        question: str,
        contexts: list[str],
        recent_chat_context: list[dict[str, str]] | None = None,
    ) -> tuple[str, int]:
        assert question == "Jelaskan fotosintesis"
        assert contexts == ["Materi fotosintesis"]
        assert recent_chat_context == []
        return "Fotosintesis adalah proses tumbuhan membuat makanan.", 8

    monkeypatch.setattr(UserService, "_student_for_user", fake_student_for_user)
    monkeypatch.setattr(service, "_consume_chat_limit", fake_consume_chat_limit)
    monkeypatch.setattr(service, "_retrieve_context", fake_retrieve_context)
    monkeypatch.setattr(service, "_generate_ai_answer", fake_generate_ai_answer)

    result = await service.create_chat_message(
        CurrentUser(
            id=42,
            name="Siswa",
            email="siswa@example.com",
            role=UserRole.STUDENT,
        ),
        chat_session.id,
        " Jelaskan fotosintesis ",
    )

    assert result["context_count"] == 1
    assert result["question"]["sender_type"] == MessageSenderType.STUDENT
    assert result["question"]["message"] == "Jelaskan fotosintesis"
    assert result["answer"]["sender_type"] == MessageSenderType.AI
    assert session.commit_count == 2
    assert session.rollback_count == 0


def test_serialize_chat_session_uses_module_level_message_sender_type() -> None:
    created_at = datetime(2026, 6, 5, 9, 30, tzinfo=UTC)
    chat_session = ChatSession(
        id=9,
        student_id=11,
        class_id=3,
        subject_id=5,
        academic_year_id=1,
        title="Sesi IPA",
    )
    chat_session.messages = [
        ChatMessage(
            id=1,
            chat_session_id=chat_session.id,
            sender_type=MessageSenderType.STUDENT,
            message="Apa itu fotosintesis?",
            created_at=created_at,
        ),
        ChatMessage(
            id=2,
            chat_session_id=chat_session.id,
            sender_type=MessageSenderType.AI,
            message="Fotosintesis adalah proses tumbuhan membuat makanan.",
            token_used=8,
            created_at=created_at,
        ),
    ]

    result = ChatHistoryService(type("DummySession", (), {})())._serialize_chat_session(chat_session)  # type: ignore[arg-type]

    assert result["messages"][0]["sender"] == "student"
    assert result["messages"][1]["sender"] == "ai"
    assert result["question_count"] == 1
    assert result["last_question"] == "Apa itu fotosintesis?"


def test_module_serializer_includes_admin_display_fields() -> None:
    teacher_user = User(id=3, name="Bu Guru", email="guru@example.com", role=UserRole.TEACHER, password_hash="x")
    module = LearningModule(
        id=4,
        teacher_id=2,
        subject_id=5,
        class_id=6,
        title="Modul IPA",
        file_path="modules/pdf/2026/06/modul.pdf",
        original_filename="modul.pdf",
        stored_filename="modul.pdf",
        file_size=123,
        mime_type="application/pdf",
        status="published",
        processing_status="processed",
        chunk_count=2,
    )
    module.teacher = Teacher(id=2, user_id=3, nip="G-1", user=teacher_user)
    module.school_class = SchoolClass(id=6, name="7A", grade_level=7, academic_year_id=1)
    module.subject = Subject(id=5, name="IPA", code="IPA")

    result = ModuleService(type("DummySession", (), {})())._serialize_module(module)  # type: ignore[arg-type]

    assert result["teacher_name"] == "Bu Guru"
    assert result["class_name"] == "7A"
    assert result["subject_name"] == "IPA"


@pytest.mark.anyio
async def test_create_module_reloads_relations_before_serializing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    reload_module = build_loaded_module(
        module_id=101,
        file_path="modules/pdf/2026/06/modul-ipa-baru-acde1234.pdf",
        title="Modul IPA Baru",
    )
    session = ModuleSession(get_results=[reload_module])
    service = ModuleService(session)  # type: ignore[arg-type]

    class StorageStub:
        async def save_module(self, filename: str, content: bytes, content_type: str) -> StoredModuleFile:
            return StoredModuleFile(
                file_path="modules/pdf/2026/06/modul-ipa-baru-acde1234.pdf",
                original_filename=filename,
                stored_filename="modul-ipa-baru-acde1234.pdf",
                file_size=len(content),
                mime_type=content_type,
                absolute_path=Path("/tmp/modul-ipa-baru-acde1234.pdf"),
            )

        async def delete_module(self, relative_path: str) -> None:
            return None

        @staticmethod
        def build_public_url(relative_path: str) -> str:
            return f"/static/{relative_path}"

    service.storage = StorageStub()  # type: ignore[assignment]

    async def fake_teacher_for_user(self: UserService, user_id: int) -> Any:
        assert user_id == 42
        return type("TeacherRow", (), {"id": 2})()

    async def fake_validate_scope(self, teacher_id: int, class_id: int, subject_id: int) -> None:
        assert (teacher_id, class_id, subject_id) == (2, 6, 5)

    audit_calls: list[dict[str, Any]] = []

    async def fake_write_audit_log(**kwargs: Any) -> None:
        audit_calls.append(kwargs)

    monkeypatch.setattr(UserService, "_teacher_for_user", fake_teacher_for_user)
    monkeypatch.setattr(
        "app.services.teaching_assignment_service.TeachingAssignmentService._validate_teaching_assignment_scope",
        fake_validate_scope,
    )
    monkeypatch.setattr(service, "_write_audit_log", fake_write_audit_log)

    result = await service.create_module_for_teacher(
        CurrentUser(
            id=42,
            name="Guru",
            email="guru@example.com",
            role=UserRole.TEACHER,
        ),
        {
            "title": "Modul IPA Baru",
            "description": "Bab 1",
            "class_id": 6,
            "subject_id": 5,
        },
        filename="modul-ipa-baru.pdf",
        content=b"%PDF-1.4 baru",
        content_type="application/pdf",
    )

    assert result["teacher_name"] == "Bu Guru"
    assert result["class_name"] == "7A"
    assert result["subject_name"] == "IPA"
    assert result["file_url"] == "/static/modules/pdf/2026/06/modul-ipa-baru-acde1234.pdf"
    assert len(session.get_calls) == 1
    assert session.commit_count == 1
    assert audit_calls == [
        {
            "user_id": 42,
            "action": "UPLOAD_MODULE",
            "target_type": "modules",
            "target_id": 101,
            "description": "Upload modul Modul IPA Baru; processing dijalankan di background.",
        }
    ]


@pytest.mark.anyio
async def test_update_module_reloads_relations_before_serializing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stored_module = build_exploding_module(
        module_id=11,
        file_path="modules/pdf/2026/05/modul-ipa-lama.pdf",
    )
    reload_module = build_loaded_module(
        module_id=11,
        file_path="modules/pdf/2026/06/modul-ipa-revisi-acde1234.pdf",
        title="Modul IPA Revisi",
    )
    session = ModuleSession(get_results=[stored_module, reload_module])
    service = ModuleService(session)  # type: ignore[arg-type]

    class StorageStub:
        async def save_module(self, filename: str, content: bytes, content_type: str) -> StoredModuleFile:
            return StoredModuleFile(
                file_path="modules/pdf/2026/06/modul-ipa-revisi-acde1234.pdf",
                original_filename=filename,
                stored_filename="modul-ipa-revisi-acde1234.pdf",
                file_size=len(content),
                mime_type=content_type,
                absolute_path=Path("/tmp/modul-ipa-revisi-acde1234.pdf"),
            )

        async def delete_module(self, relative_path: str) -> None:
            return None

        @staticmethod
        def build_public_url(relative_path: str) -> str:
            return f"/static/{relative_path}"

    service.storage = StorageStub()  # type: ignore[assignment]

    async def fake_teacher_for_user(self: UserService, user_id: int) -> Any:
        assert user_id == 42
        return type("TeacherRow", (), {"id": 2})()

    audit_calls: list[dict[str, Any]] = []

    async def fake_write_audit_log(**kwargs: Any) -> None:
        audit_calls.append(kwargs)

    monkeypatch.setattr(UserService, "_teacher_for_user", fake_teacher_for_user)
    monkeypatch.setattr(service, "_write_audit_log", fake_write_audit_log)

    result = await service.update_teacher_module(
        CurrentUser(
            id=42,
            name="Guru",
            email="guru@example.com",
            role=UserRole.TEACHER,
        ),
        11,
        {"title": "Modul IPA Revisi", "description": "Revisi"},
        filename="modul-ipa-revisi.pdf",
        content=b"%PDF-1.4 revisi",
        content_type="application/pdf",
    )

    assert result["title"] == "Modul IPA Revisi"
    assert result["teacher_name"] == "Bu Guru"
    assert result["class_name"] == "7A"
    assert result["subject_name"] == "IPA"
    assert result["file_url"] == "/static/modules/pdf/2026/06/modul-ipa-revisi-acde1234.pdf"
    assert len(session.get_calls) == 2
    assert session.commit_count == 1
    assert audit_calls == [
        {
            "user_id": 42,
            "action": "UPDATE_MODULE",
            "target_type": "modules",
            "target_id": 11,
        }
    ]


@pytest.mark.anyio
async def test_archive_module_reloads_relations_before_serializing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stored_module = build_exploding_module(
        module_id=14,
        file_path="modules/pdf/2026/05/modul-arsip-lama.pdf",
    )
    reload_module = build_loaded_module(
        module_id=14,
        file_path="modules/pdf/2026/05/modul-arsip-lama.pdf",
        title="Modul Arsip",
        status=ModuleStatus.ARCHIVED,
    )
    session = ModuleSession(get_results=[stored_module, reload_module])
    service = ModuleService(session)  # type: ignore[arg-type]

    audit_calls: list[dict[str, Any]] = []

    async def fake_write_audit_log(**kwargs: Any) -> None:
        audit_calls.append(kwargs)

    monkeypatch.setattr(service, "_write_audit_log", fake_write_audit_log)

    result = await service.archive_module(
        14,
        CurrentUser(
            id=99,
            name="Admin",
            email="admin@example.com",
            role=UserRole.ADMIN,
        ),
    )

    assert result["status"] == ModuleStatus.ARCHIVED
    assert result["teacher_name"] == "Bu Guru"
    assert result["class_name"] == "7A"
    assert result["subject_name"] == "IPA"
    assert len(session.get_calls) == 2
    assert session.commit_count == 1
    assert audit_calls == [
        {
            "user_id": 99,
            "action": "ARCHIVE_MODULE",
            "target_type": "modules",
            "target_id": 14,
        }
    ]


def test_chat_limit_serializer_includes_student_display_fields() -> None:
    user = User(id=8, name="Siswa A", email="siswa@example.com", role=UserRole.STUDENT, password_hash="x")
    student = Student(id=9, user_id=8, nis="S-1", class_id=6, user=user)
    student.school_class = SchoolClass(id=6, name="7A", grade_level=7, academic_year_id=1)
    limit = ChatLimit(id=10, student_id=9, limit_count=100, used_count=75)
    limit.student = student

    result = ChatService._serialize_chat_limit(limit)

    assert result["student_name"] == "Siswa A"
    assert result["student_nis"] == "S-1"
    assert result["class_name"] == "7A"
    assert result["remaining"] == 25
    assert result["usage_percent"] == 75


@pytest.mark.anyio
async def test_teacher_profile_loads_with_eager_query(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    teacher_user = User(
        id=3,
        name="Bu Guru",
        email="guru@example.com",
        password_hash="x",
        role=UserRole.TEACHER,
        is_active=True,
    )
    academic_year = AcademicYear(
        id=1,
        name="2025/2026",
        start_date=datetime(2025, 7, 1, tzinfo=UTC).date(),
        end_date=datetime(2026, 6, 30, tzinfo=UTC).date(),
        is_active=True,
    )
    school_class = SchoolClass(
        id=6,
        name="7A",
        grade_level=7,
        academic_year_id=academic_year.id,
    )
    school_class.academic_year = academic_year
    school_class.students = []
    assignment_class = SchoolClass(
        id=7,
        name="8B",
        grade_level=8,
        academic_year_id=academic_year.id,
    )
    assignment_class.students = []
    subject = Subject(id=5, name="IPA", code="IPA")
    assignment = TeachingAssignment(
        id=10,
        teacher_id=2,
        class_id=assignment_class.id,
        subject_id=subject.id,
        academic_year_id=academic_year.id,
    )
    assignment.subject = subject
    assignment.school_class = assignment_class
    assignment.academic_year = academic_year
    teacher = Teacher(id=2, user_id=teacher_user.id, nip="G-1", phone="08123456789")
    teacher.user = teacher_user
    teacher.homeroom_of_classes = [school_class]
    teacher.teaching_assignments = [assignment]

    session = DummyTeacherSession(teacher)
    service = TeacherService(session)  # type: ignore[arg-type]

    result = await service.get_my_profile(
        CurrentUser(
            id=teacher_user.id,
            name=teacher_user.name,
            email=teacher_user.email,
            role=UserRole.TEACHER,
        )
    )

    assert len(session.get_calls) == 0
    assert len(session.scalar_calls) == 1
    stmt = session.scalar_calls[0]
    assert stmt._execution_options.get("populate_existing") is True
    assert "JOIN users" in str(stmt)
    assert result["name"] == "Bu Guru"
    assert result["homeroom_classes"][0]["academic_year_name"] == "2025/2026"
    assert result["teaching_assignments"][0]["subject_name"] == "IPA"


@pytest.mark.anyio
async def test_create_chat_message_updates_session_title(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    chat_session = ChatSession(
        id=7,
        student_id=11,
        class_id=3,
        subject_id=5,
        academic_year_id=1,
        title="Sesi Chat Baru",
    )
    session = DummyChatSession(chat_session)
    service = ChatService(session)  # type: ignore[arg-type]

    async def fake_student_for_user(self: UserService, user_id: int) -> Any:
        return type("StudentRow", (), {"id": 11})()

    async def fake_consume_chat_limit(student_id: int) -> None:
        pass

    async def fake_retrieve_context(class_id: int, subject_id: int, query: str) -> list[str]:
        return ["Konteks"]

    async def fake_generate_ai_answer(
        question: str,
        contexts: list[str],
        recent_chat_context: list[dict[str, str]] | None = None,
    ) -> tuple[str, int]:
        return "Jawaban", 5

    monkeypatch.setattr(UserService, "_student_for_user", fake_student_for_user)
    monkeypatch.setattr(service, "_consume_chat_limit", fake_consume_chat_limit)
    monkeypatch.setattr(service, "_retrieve_context", fake_retrieve_context)
    monkeypatch.setattr(service, "_generate_ai_answer", fake_generate_ai_answer)

    await service.create_chat_message(
        CurrentUser(id=42, name="Siswa", email="siswa@example.com", role=UserRole.STUDENT),
        chat_session.id,
        "Bagaimana cara memfaktorkan persamaan kuadrat?",
    )

    assert chat_session.title == "Bagaimana cara memfaktorkan..."


def test_build_retrieval_query_uses_previous_student_topic_for_follow_up() -> None:
    service = ChatService(type("DummySession", (), {})())  # type: ignore[arg-type]
    recent_chat_context = [
        {"sender": "student", "message": "Jelaskan jenis-jenis teks Bahasa Indonesia."},
        {"sender": "ai", "message": "Ada naratif, deskriptif, dan eksposisi."},
    ]

    query = service._build_retrieval_query(
        "Buatkan dalam bentuk beberapa paragraf saja",
        recent_chat_context,
    )

    assert "Topik sebelumnya: Jelaskan jenis-jenis teks Bahasa Indonesia." in query
    assert "Instruksi lanjutan: Buatkan dalam bentuk beberapa paragraf saja" in query


@pytest.mark.anyio
async def test_create_chat_message_follow_up_keeps_previous_topic_in_retrieval(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class ScalarResult:
        def __init__(self, rows: list[ChatMessage]) -> None:
            self._rows = rows

        def all(self) -> list[ChatMessage]:
            return self._rows

    class DummyChatSessionWithHistory(DummyChatSession):
        def __init__(self, chat_session: ChatSession, rows: list[ChatMessage]) -> None:
            super().__init__(chat_session)
            self._rows = rows

        async def scalars(self, stmt: Any) -> ScalarResult:  # type: ignore[override]
            return ScalarResult(self._rows)

    chat_session = ChatSession(
        id=7,
        student_id=11,
        class_id=3,
        subject_id=5,
        academic_year_id=1,
        title="Sesi Bahasa Indonesia",
    )
    history_rows = [
        ChatMessage(
            id=2,
            chat_session_id=7,
            sender_type=MessageSenderType.AI,
            message="Jenis teks meliputi naratif, deskriptif, dan eksposisi.",
        ),
        ChatMessage(
            id=1,
            chat_session_id=7,
            sender_type=MessageSenderType.STUDENT,
            message="Jelaskan jenis-jenis teks Bahasa Indonesia.",
        ),
    ]
    session = DummyChatSessionWithHistory(chat_session, history_rows)
    service = ChatService(session)  # type: ignore[arg-type]

    async def fake_student_for_user(self: UserService, user_id: int) -> Any:
        return type("StudentRow", (), {"id": 11})()

    async def fake_consume_chat_limit(student_id: int) -> None:
        return None

    async def fake_retrieve_context(class_id: int, subject_id: int, query: str) -> list[str]:
        assert "Topik sebelumnya: Jelaskan jenis-jenis teks Bahasa Indonesia." in query
        assert "Instruksi lanjutan: Buatkan dalam bentuk beberapa paragraf saja" in query
        return ["Naratif menyampaikan peristiwa secara kronologis."]

    async def fake_generate_ai_answer(
        question: str,
        contexts: list[str],
        recent_chat_context: list[dict[str, str]] | None = None,
    ) -> tuple[str, int]:
        assert question == "Buatkan dalam bentuk beberapa paragraf saja"
        assert contexts == ["Naratif menyampaikan peristiwa secara kronologis."]
        assert recent_chat_context is not None
        assert any(turn["sender"] == "student" and "jenis-jenis teks" in turn["message"] for turn in recent_chat_context)
        return "Naratif adalah teks yang menceritakan peristiwa secara runtut.", 9

    monkeypatch.setattr(UserService, "_student_for_user", fake_student_for_user)
    monkeypatch.setattr(service, "_consume_chat_limit", fake_consume_chat_limit)
    monkeypatch.setattr(service, "_retrieve_context", fake_retrieve_context)
    monkeypatch.setattr(service, "_generate_ai_answer", fake_generate_ai_answer)

    result = await service.create_chat_message(
        CurrentUser(id=42, name="Siswa", email="siswa@example.com", role=UserRole.STUDENT),
        chat_session.id,
        "Buatkan dalam bentuk beberapa paragraf saja",
    )

    assert result["context_count"] == 1
    assert result["answer"]["sender_type"] == MessageSenderType.AI


def test_trim_chat_context_ai_turn_gets_higher_char_limit() -> None:
    from app.integrations.ai.client import _MAX_CHARS_PER_AI_TURN, _MAX_CHARS_PER_STUDENT_TURN, GeminiAIClient

    long_ai_message = "A" * 2000
    long_student_message = "B" * 2000
    chat_context = [
        {"sender": "student", "message": long_student_message},
        {"sender": "ai", "message": long_ai_message},
    ]

    result = GeminiAIClient._trim_chat_context(chat_context)

    student_turn = next(t for t in result if t["role"] == "SISWA")
    ai_turn = next(t for t in result if t["role"] == "ASISTEN")

    assert len(student_turn["message"]) == _MAX_CHARS_PER_STUDENT_TURN
    assert len(ai_turn["message"]) == _MAX_CHARS_PER_AI_TURN
    assert _MAX_CHARS_PER_AI_TURN > _MAX_CHARS_PER_STUDENT_TURN


def test_trim_chat_context_ai_turn_preserved_for_3_questions() -> None:
    """Regression: AI question sets must not be truncated below their full length.

    This is the root cause of the answer-checking hallucination bug:
    3 multiple-choice questions are ~900 chars; if truncated to 400, the AI
    cannot see questions 2 and 3 when asked to check student answers.
    """
    from app.integrations.ai.client import _MAX_CHARS_PER_AI_TURN, GeminiAIClient

    # A realistic 3-question multiple-choice set (~900 chars)
    three_questions = (
        "1. Bagian dalam teks naratif yang berisi tentang munculnya masalah atau konflik "
        "yang dialami oleh tokoh disebut dengan...\n"
        "a. Orientasi\nb. Resolusi\nc. Komplikasi\nd. Deskripsi\n\n"
        "2. Manakah pernyataan berikut yang paling tepat mengenai perbedaan antara teks naratif "
        "dan teks deskriptif?\n"
        "a. Teks naratif bertujuan melukiskan objek\n"
        "b. Teks naratif memiliki struktur orientasi-komplikasi-resolusi\n"
        "c. Teks naratif selalu menggunakan pola kalimat yang rinci\n"
        "d. Teks naratif digunakan untuk laporan penelitian\n\n"
        "3. Dalam struktur teks laporan, bagian yang berfungsi untuk mengenalkan objek "
        "yang akan dilaporkan disebut dengan...\n"
        "a. Deskripsi bagian\nb. Pernyataan umum (klasifikasi)\nc. Resolusi\nd. Orientasi"
    )

    assert len(three_questions) < _MAX_CHARS_PER_AI_TURN, (
        "AI turn limit harus lebih besar dari panjang 3 soal pilihan ganda (sekitar 900 chars). "
        f"Saat ini _MAX_CHARS_PER_AI_TURN={_MAX_CHARS_PER_AI_TURN}, panjang soal={len(three_questions)}"
    )

    chat_context = [{"sender": "ai", "message": three_questions}]
    result = GeminiAIClient._trim_chat_context(chat_context)

    assert len(result) == 1
    # Pesan tidak dipotong — AI harus bisa melihat semua 3 soal
    assert result[0]["message"] == three_questions
