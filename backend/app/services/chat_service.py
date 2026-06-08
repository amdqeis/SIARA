"""
Chat Service - Student chat sessions dan messages
"""

from __future__ import annotations

import logging
from datetime import date
from typing import Any

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.constants import MessageSenderType
from app.core.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.core.rbac import CurrentUser
from app.models.chat import ChatMessage, ChatSession
from app.models.chat_limits import ChatLimit
from app.models.students import Student
from app.services.base_service import BaseService, row_to_dict

logger = logging.getLogger(__name__)

_FOLLOW_UP_CUES = {
    "buatkan",
    "bikinkan",
    "ubah",
    "jadikan",
    "ringkas",
    "parafrase",
    "tanpa poin",
    "jangan poin",
    "dalam bentuk paragraf",
    "lebih singkat",
    "lebih panjang",
    "latihan soal",
    "buat soal",
    "buat pertanyaan",
    "kunci jawaban",
    "pembahasan",
    "yang tadi",
    "materi ini",
    "jawaban tadi",
    "lanjutkan",
    "versi",
    # skenario koreksi jawaban
    "apakah jawaban",
    "koreksi jawaban",
    "cek jawaban",
    "periksa jawaban",
    "benar tidak",
    "benar atau salah",
    "jawaban saya",
    "nilai jawaban",
    "betul tidak",
}


class ChatService(BaseService):
    """Service untuk Chat session management"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def create_chat_session(
        self,
        current_user: CurrentUser,
        values: dict[str, Any],
    ) -> dict[str, Any]:
        """Create chat session untuk student"""
        from app.models.academic_years import AcademicYear
        from app.services.class_service import ClassService
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        student = await user_service._student_for_user(current_user.id)

        class_service = ClassService(self.session)
        await class_service._ensure_subject_available(student.class_id, values["subject_id"])

        active_year = await self.session.scalar(select(AcademicYear).where(AcademicYear.is_active.is_(True)))
        if active_year is None:
            raise ConflictError("Tahun ajaran aktif belum tersedia.")

        chat_session = ChatSession(
            student_id=student.id,
            class_id=student.class_id,
            subject_id=values["subject_id"],
            academic_year_id=active_year.id,
            title=values.get("title") or "Sesi Chat Baru",
        )
        self.session.add(chat_session)
        await self._commit()
        await self.session.refresh(chat_session)
        await self._write_audit_log(
            user_id=current_user.id,
            action="CREATE_CHAT_SESSION",
            target_type="chat_sessions",
            target_id=chat_session.id,
        )
        return row_to_dict(chat_session)

    async def list_my_chat_sessions(self, current_user: CurrentUser) -> list[dict[str, Any]]:
        """List chat sessions student"""
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        student = await user_service._student_for_user(current_user.id)
        rows = (
            await self.session.scalars(
                select(ChatSession).where(ChatSession.student_id == student.id).order_by(desc(ChatSession.updated_at))
            )
        ).all()
        return [row_to_dict(row) for row in rows]

    async def get_chat_session(self, current_user: CurrentUser, session_id: int) -> dict[str, Any]:
        """Get chat session detail"""
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        student = await user_service._student_for_user(current_user.id)
        chat_session = await self.session.get(
            ChatSession,
            session_id,
            options=[selectinload(ChatSession.messages)],
        )
        if chat_session is None or chat_session.student_id != student.id:
            raise NotFoundError("Sesi chat tidak ditemukan.")

        data = row_to_dict(chat_session)
        data["messages"] = [row_to_dict(message) for message in chat_session.messages]
        return data

    async def delete_chat_session(self, current_user: CurrentUser, session_id: int) -> dict[str, Any]:
        """Delete a student-owned chat session."""
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        student = await user_service._student_for_user(current_user.id)
        chat_session = await self.session.get(ChatSession, session_id)
        if chat_session is None or chat_session.student_id != student.id:
            raise NotFoundError("Sesi chat tidak ditemukan.")

        await self.session.delete(chat_session)
        await self._commit()
        await self._write_audit_log(
            user_id=current_user.id,
            action="DELETE_CHAT_SESSION",
            target_type="chat_sessions",
            target_id=session_id,
        )
        return {"deleted": True, "id": session_id}

    async def create_chat_message(
        self,
        current_user: CurrentUser,
        session_id: int,
        message: str,
        *,
        request_path: str = "/api/student/chat-sessions/{id}/messages",
    ) -> dict[str, Any]:
        """Create chat message dan generate AI response"""
        from app.services.migration_export_moderation_service import ModerationService
        from app.services.user_service import UserService

        normalized_message = message.strip()
        if not normalized_message:
            raise BadRequestError("Pesan wajib diisi.")

        user_service = UserService(self.session)
        student = await user_service._student_for_user(current_user.id)

        chat_session = await self.session.get(ChatSession, session_id)
        if chat_session is None or chat_session.student_id != student.id:
            raise NotFoundError("Sesi chat tidak ditemukan.")

        # Update title if it is still the default 'Sesi Chat Baru' or empty
        if chat_session.title == "Sesi Chat Baru" or not chat_session.title:
            title_text = normalized_message.strip()
            if len(title_text) > 30:
                chat_session.title = title_text[:27] + "..."
            else:
                chat_session.title = title_text

        # Check moderation
        moderation_service = ModerationService(self.session)
        if normalized_message:
            moderation = moderation_service._moderate_question(normalized_message)
        else:
            moderation = None

        if moderation is not None:
            await moderation_service._log_moderation_violation(
                current_user=current_user,
                question=normalized_message,
                violation_type=moderation["type"],
                reason=moderation["reason"],
                path=request_path,
            )
            raise ForbiddenError(moderation["reason"])

        # Consume limit
        await self._consume_chat_limit(student.id)

        recent_chat_context = await self._get_recent_chat_context(session_id, limit=6)
        retrieval_query = self._build_retrieval_query(
            normalized_message,
            recent_chat_context,
        )

        # Retrieve context
        contexts = await self._retrieve_context(
            chat_session.class_id,
            chat_session.subject_id,
            retrieval_query,
        )

        # Generate AI answer
        answer: str
        answer_tokens: int

        if contexts:
            answer, answer_tokens = await self._generate_ai_answer(
                normalized_message,
                contexts,
                recent_chat_context,
            )
        else:
            answer = (
                "Maaf, saya belum menemukan bagian materi yang cocok di modul ini. "
                "Coba sebutkan topik atau kata kunci materi yang lebih spesifik."
            )
            answer_tokens = 0

        # Save messages
        user_message = ChatMessage(
            chat_session_id=session_id,
            sender_type=MessageSenderType.STUDENT,
            message=normalized_message,
            token_used=None,
        )
        ai_message = ChatMessage(
            chat_session_id=session_id,
            sender_type=MessageSenderType.AI,
            message=answer,
            token_used=answer_tokens,
        )
        self.session.add_all([user_message, ai_message])
        await self._commit()

        await self._write_audit_log(
            user_id=current_user.id,
            action="SEND_CHAT_MESSAGE",
            target_type="chat_sessions",
            target_id=session_id,
        )

        return {
            "question": row_to_dict(user_message),
            "answer": row_to_dict(ai_message),
            "context_count": len(contexts),
        }

    async def get_my_chat_limit(self, current_user: CurrentUser) -> dict[str, Any]:
        """Get chat limit untuk student hari ini"""
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        student = await user_service._student_for_user(current_user.id)
        limit = await self._get_or_create_limit(student.id, date.today())
        return row_to_dict(limit) | {"remaining": max(limit.limit_count - limit.used_count, 0)}

    async def list_chat_limits(self, *, page: int = 1, page_size: int = 20) -> dict[str, Any]:
        """List semua chat limits"""
        stmt = (
            select(ChatLimit)
            .options(
                selectinload(ChatLimit.student).selectinload(Student.user),
                selectinload(ChatLimit.student).selectinload(Student.school_class),
            )
            .order_by(desc(ChatLimit.date))
        )
        total = await self.session.scalar(select(func.count()).select_from(ChatLimit)) or 0
        rows = (await self.session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()

        return {
            "items": [self._serialize_chat_limit(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    @staticmethod
    def _serialize_chat_limit(row: ChatLimit) -> dict[str, Any]:
        remaining = max(row.limit_count - row.used_count, 0)
        usage_percent = round((row.used_count / row.limit_count) * 100) if row.limit_count else 0
        data = row_to_dict(row)
        data["remaining"] = remaining
        data["usage_percent"] = usage_percent
        data["student_name"] = getattr(getattr(row.student, "user", None), "name", None)
        data["student_email"] = getattr(getattr(row.student, "user", None), "email", None)
        data["student_nis"] = getattr(row.student, "nis", None)
        data["class_name"] = getattr(getattr(row.student, "school_class", None), "name", None)
        return data

    # ==== Helper Methods ====

    async def _get_or_create_limit(self, student_id: int, limit_date: date) -> ChatLimit:
        """Get atau create chat limit untuk tanggal"""
        limit = await self.session.scalar(
            select(ChatLimit).where(ChatLimit.student_id == student_id, ChatLimit.date == limit_date)
        )
        if limit is None:
            limit = ChatLimit(
                student_id=student_id,
                date=limit_date,
                limit_count=self.settings.default_daily_chat_limit,
                used_count=0,
            )
            self.session.add(limit)
            await self._commit()
            await self.session.refresh(limit)
        return limit

    async def _consume_chat_limit(self, student_id: int) -> None:
        """Consume one chat limit"""
        from app.core.exceptions import RateLimitError

        limit = await self._get_or_create_limit(student_id, date.today())
        if limit.used_count >= limit.limit_count:
            raise RateLimitError("Limit chat harian sudah habis.")
        limit.used_count += 1

    async def _get_recent_chat_context(
        self,
        session_id: int,
        *,
        limit: int = 6,
    ) -> list[dict[str, str]]:
        """Get recent chat turns for follow-up understanding and AI prompt context.

        Limit default=6 diselaraskan dengan _MAX_CHAT_TURNS di client.py.
        Pesan diambil tanpa dipotong di sini; pemotongan karakter dilakukan di
        _trim_chat_context (client.py) dengan batas berbeda untuk pesan siswa vs AI.
        """
        if not hasattr(self.session, "scalars"):
            return []

        rows = (
            await self.session.scalars(
                select(ChatMessage)
                .where(ChatMessage.chat_session_id == session_id)
                .order_by(desc(ChatMessage.created_at), desc(ChatMessage.id))
                .limit(limit)
            )
        ).all()

        context: list[dict[str, str]] = []
        for row in reversed(rows):
            sender_value = getattr(row.sender_type, "value", str(row.sender_type)).lower()
            message = (row.message or "").strip()
            if not message:
                continue
            context.append({"sender": sender_value, "message": message})

        return context

    @staticmethod
    def _looks_like_follow_up(normalized_message: str) -> bool:
        if any(cue in normalized_message for cue in _FOLLOW_UP_CUES):
            return True

        short_reference_tokens = {
            "ini",
            "itu",
            "tadi",
            "sebelumnya",
            "di atas",
        }
        words = normalized_message.split()
        return len(words) <= 10 and any(token in normalized_message for token in short_reference_tokens)

    def _build_retrieval_query(
        self,
        normalized_message: str,
        recent_chat_context: list[dict[str, str]],
    ) -> str:
        """Expand follow-up instructions so retrieval stays anchored to previous topic."""
        cleaned = " ".join(normalized_message.split())
        if not cleaned:
            return normalized_message

        lowered = cleaned.lower()
        if not self._looks_like_follow_up(lowered):
            return cleaned

        last_student_question = ""
        for turn in reversed(recent_chat_context):
            if turn.get("sender") != MessageSenderType.STUDENT.value:
                continue
            candidate = (turn.get("message") or "").strip()
            if candidate:
                last_student_question = candidate
                break

        if not last_student_question:
            return cleaned

        return f"Topik sebelumnya: {last_student_question}\nInstruksi lanjutan: {cleaned}"

    async def _retrieve_context(self, class_id: int, subject_id: int, query: str) -> list[str]:
        """Retrieve context dari module chunks"""
        from app.core.constants import ModuleProcessingStatus, ModuleStatus
        from app.models.module_processing import ModuleChunk
        from app.models.modules import LearningModule

        query_embedding: list[float] | None = None
        try:
            from app.integrations.vector.client import GeminiEmbeddingClient

            query_embedding = await GeminiEmbeddingClient().embed_text(query)
        except Exception as exc:
            logger.warning(
                "Embedding query gagal, fallback ke keyword search: %s: %s",
                exc.__class__.__name__,
                str(exc)[:200],
            )
            query_embedding = None

        filters = [
            LearningModule.class_id == class_id,
            LearningModule.subject_id == subject_id,
            LearningModule.status == ModuleStatus.PUBLISHED,
            LearningModule.processing_status == ModuleProcessingStatus.PROCESSED.value,
            LearningModule.deleted_at.is_(None),
        ]
        stmt = select(ModuleChunk).join(LearningModule, LearningModule.id == ModuleChunk.module_id)

        if query_embedding:
            rows = (
                await self.session.scalars(
                    stmt.where(*filters, ModuleChunk.embedding_vector.is_not(None))
                    .order_by(ModuleChunk.embedding_vector.cosine_distance(query_embedding))
                    .limit(5)
                )
            ).all()
            if rows:
                return [row.content for row in rows]
            logger.info("Vector search returned 0 results, falling back to keyword search.")

        # Keyword search fallback
        terms = [term for term in query.lower().split() if len(term) > 3][:5]
        if terms:
            from sqlalchemy import or_

            stmt = stmt.where(or_(*[ModuleChunk.content.ilike(f"%{term}%") for term in terms]))

        rows = (await self.session.scalars(stmt.where(*filters).limit(5))).all()
        return [row.content for row in rows]

    async def _generate_ai_answer(
        self,
        question: str,
        contexts: list[str],
        recent_chat_context: list[dict[str, str]] | None = None,
    ) -> tuple[str, int]:
        """Generate AI answer dengan token tracking"""
        from app.core.exceptions import (
            BadRequestError,
            UpstreamServiceError,
            UpstreamTimeoutError,
        )
        from app.integrations.ai.client import GeminiAIClient

        try:
            from app.utils.token_utils import TokenEstimator

            response = await GeminiAIClient().generate_answer_with_usage(
                question,
                contexts,
                chat_context=recent_chat_context,
            )
            if response.usage.total_tokens is not None:
                total_tokens = response.usage.total_tokens
            else:
                total_tokens = TokenEstimator.estimate_tokens(question)
                total_tokens += TokenEstimator.estimate_tokens("\n".join(contexts))
                if recent_chat_context:
                    total_tokens += TokenEstimator.estimate_tokens(
                        "\n".join(turn.get("message", "") for turn in recent_chat_context)
                    )
                total_tokens += TokenEstimator.estimate_response_tokens(response.text)
            return response.text, total_tokens

        except BadRequestError as exc:
            logger.error("AI config error: %s", exc)
            return ("Maaf, layanan AI belum dikonfigurasi dengan benar. Silakan hubungi administrator."), 0
        except UpstreamTimeoutError:
            logger.warning("AI request timeout for question: %.100s", question)
            return ("Maaf, layanan AI sedang lambat merespon. Silakan coba lagi dalam beberapa saat."), 0
        except UpstreamServiceError as exc:
            logger.error("AI service error: %s", exc)
            return ("Maaf, layanan AI sedang mengalami gangguan. Silakan coba lagi nanti."), 0
