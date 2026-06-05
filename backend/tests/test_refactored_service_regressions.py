from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import pytest

from app.core.constants import MessageSenderType, UserRole
from app.core.rbac import CurrentUser
from app.models.chat import ChatMessage, ChatSession
from app.models.chat_limits import ChatLimit
from app.models.classes import SchoolClass
from app.models.modules import LearningModule
from app.models.students import Student
from app.models.subjects import Subject
from app.models.teachers import Teacher
from app.models.users import User
from app.services.chat_history_service import ChatHistoryService
from app.services.chat_service import ChatService
from app.services.module_service import ModuleService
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

    async def fake_generate_ai_answer(question: str, contexts: list[str]) -> tuple[str, int]:
        assert question == "Jelaskan fotosintesis"
        assert contexts == ["Materi fotosintesis"]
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
