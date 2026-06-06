"""
Chat History Service - Chat history viewing dan analytics
"""
from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.constants import MessageSenderType, UserRole
from app.core.rbac import CurrentUser
from app.models.chat import ChatMessage, ChatSession
from app.models.classes import SchoolClass
from app.models.students import Student
from app.models.subjects import Subject
from app.models.teachers import Teacher
from app.models.teaching_assignments import TeachingAssignment
from app.models.users import User
from app.services.base_service import BaseService, row_to_dict


class ChatHistoryService(BaseService):
    """Service untuk chat history viewing dan analytics"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def list_admin_chat_history(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        student_id: int | None = None,
        class_id: int | None = None,
        subject_id: int | None = None,
        teacher_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        search: str | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        """List chat history untuk admin"""
        filters = self._build_chat_history_filters(
            student_id=student_id,
            class_id=class_id,
            subject_id=subject_id,
            start_date=start_date,
            end_date=end_date,
        )
        stmt = select(ChatSession).options(
            selectinload(ChatSession.messages),
            selectinload(ChatSession.subject),
            selectinload(ChatSession.school_class),
            selectinload(ChatSession.student).selectinload(Student.user),
        )
        if filters:
            stmt = stmt.where(*filters)

        if teacher_id is not None:
            teacher_scope = await self._teacher_scope_conditions(teacher_id)
            if not teacher_scope:
                return {
                    "items": [],
                    "total": 0,
                    "page": page,
                    "page_size": page_size,
                }
            stmt = stmt.where(or_(*teacher_scope))

        stmt = self._apply_chat_search(stmt, search)
        return await self._paginate_chat_sessions(
            stmt,
            page=page,
            page_size=page_size,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def list_teacher_chat_history(
        self,
        current_user: CurrentUser,
        *,
        scope: str = "all",
        page: int = 1,
        page_size: int = 20,
        class_id: int | None = None,
        subject_id: int | None = None,
        student_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        search: str | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        """List chat history untuk teacher"""
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        teacher = await user_service._teacher_for_user(current_user.id)
        scope_conditions = await self._teacher_scope_conditions(teacher.id, scope)

        if not scope_conditions:
            return {"items": [], "total": 0, "page": page, "page_size": page_size}

        filters = [
            or_(*scope_conditions),
            *self._build_chat_history_filters(
                student_id=student_id,
                class_id=class_id,
                subject_id=subject_id,
                start_date=start_date,
                end_date=end_date,
            ),
        ]
        stmt = select(ChatSession).options(
            selectinload(ChatSession.messages),
            selectinload(ChatSession.subject),
            selectinload(ChatSession.school_class),
            selectinload(ChatSession.student).selectinload(Student.user),
        ).where(*filters)

        stmt = self._apply_chat_search(stmt, search)
        return await self._paginate_chat_sessions(
            stmt,
            page=page,
            page_size=page_size,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def list_student_chat_history(
        self,
        current_user: CurrentUser,
        *,
        page: int = 1,
        page_size: int = 20,
        subject_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        search: str | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        """List chat history untuk student (own only)"""
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        student = await user_service._student_for_user(current_user.id)
        filters = [
            ChatSession.student_id == student.id,
            *self._build_chat_history_filters(
                subject_id=subject_id,
                start_date=start_date,
                end_date=end_date,
            ),
        ]
        stmt = select(ChatSession).options(
            selectinload(ChatSession.messages),
            selectinload(ChatSession.subject),
            selectinload(ChatSession.school_class),
            selectinload(ChatSession.student).selectinload(Student.user),
        ).where(*filters)

        stmt = self._apply_chat_search(stmt, search)
        return await self._paginate_chat_sessions(
            stmt,
            page=page,
            page_size=page_size,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def dashboard_summary(self, current_user: CurrentUser) -> dict[str, Any]:
        """Get dashboard summary sesuai role"""
        if current_user.role == UserRole.ADMIN:
            return await self._admin_dashboard()
        if current_user.role == UserRole.TEACHER:
            return await self._teacher_dashboard(current_user)
        return await self._student_dashboard(current_user)

    async def _history_for_export(
        self,
        current_user: CurrentUser,
        filters: dict[str, Any],
    ) -> dict[str, Any]:
        """Build full chat history export payload."""
        def parse_date(value: Any) -> date | None:
            if not value:
                return None
            if isinstance(value, date):
                return value
            try:
                return date.fromisoformat(str(value))
            except ValueError:
                return None

        base_filters = {
            "student_id": filters.get("student_id"),
            "class_id": filters.get("class_id"),
            "subject_id": filters.get("subject_id"),
            "start_date": parse_date(filters.get("start_date")),
            "end_date": parse_date(filters.get("end_date")),
            "search": filters.get("search"),
            "sort_by": filters.get("sort_by"),
            "sort_direction": filters.get("sort_direction", "desc"),
            "scope": filters.get("scope", "all"),
        }

        page = 1
        page_size = 100
        items: list[dict[str, Any]] = []
        total = 0

        while True:
            if current_user.role == UserRole.ADMIN:
                result = await self.list_admin_chat_history(
                    page=page,
                    page_size=page_size,
                    student_id=base_filters["student_id"],
                    class_id=base_filters["class_id"],
                    subject_id=base_filters["subject_id"],
                    teacher_id=filters.get("teacher_id"),
                    start_date=base_filters["start_date"],
                    end_date=base_filters["end_date"],
                    search=base_filters["search"],
                    sort_by=base_filters["sort_by"],
                    sort_direction=base_filters["sort_direction"],
                )
            elif current_user.role == UserRole.TEACHER:
                result = await self.list_teacher_chat_history(
                    current_user,
                    scope=str(base_filters["scope"]),
                    page=page,
                    page_size=page_size,
                    class_id=base_filters["class_id"],
                    subject_id=base_filters["subject_id"],
                    student_id=base_filters["student_id"],
                    start_date=base_filters["start_date"],
                    end_date=base_filters["end_date"],
                    search=base_filters["search"],
                    sort_by=base_filters["sort_by"],
                    sort_direction=base_filters["sort_direction"],
                )
            else:
                result = await self.list_student_chat_history(
                    current_user,
                    page=page,
                    page_size=page_size,
                    subject_id=base_filters["subject_id"],
                    start_date=base_filters["start_date"],
                    end_date=base_filters["end_date"],
                    search=base_filters["search"],
                    sort_by=base_filters["sort_by"],
                    sort_direction=base_filters["sort_direction"],
                )

            batch = result.get("items", [])
            items.extend(batch)
            total = result.get("total", total)
            if not batch or len(items) >= total:
                break
            page += 1

        return {
            "items": items,
            "total": total,
            "filters": base_filters,
        }

    # ==== Helper Methods ====

    async def _teacher_scope_conditions(self, teacher_id: int, scope: str = "all") -> list[Any]:
        """Get teacher scope conditions by scope."""
        assignments = (
            await self.session.scalars(
                select(TeachingAssignment)
                .where(TeachingAssignment.teacher_id == teacher_id)
                .where(TeachingAssignment.deleted_at.is_(None))
            )
        ).all()
        homeroom_classes = (
            await self.session.scalars(
                select(SchoolClass)
                .where(SchoolClass.homeroom_teacher_id == teacher_id)
                .where(SchoolClass.deleted_at.is_(None))
            )
        ).all()

        scope_filters: list[Any] = []
        normalized_scope = (scope or "all").lower()

        if normalized_scope in {"all", "mapel"}:
            for assignment in assignments:
                scope_filters.append(
                    and_(
                        ChatSession.class_id == assignment.class_id,
                        ChatSession.subject_id == assignment.subject_id,
                    )
                )

        if normalized_scope in {"all", "wali"}:
            for school_class in homeroom_classes:
                scope_filters.append(ChatSession.class_id == school_class.id)

        return scope_filters

    def _build_chat_history_filters(
        self,
        *,
        student_id: int | None = None,
        class_id: int | None = None,
        subject_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[Any]:
        """Build chat history filters"""
        filters = []
        if student_id is not None:
            filters.append(ChatSession.student_id == student_id)
        if class_id is not None:
            filters.append(ChatSession.class_id == class_id)
        if subject_id is not None:
            filters.append(ChatSession.subject_id == subject_id)
        if start_date is not None:
            filters.append(ChatSession.created_at >= start_date)
        if end_date is not None:
            filters.append(
                ChatSession.created_at
                < datetime.combine(end_date, datetime.max.time(), tzinfo=UTC)
            )
        return filters

    def _apply_chat_search(self, stmt, search: str | None):
        """Apply search ke chat messages"""
        if not search:
            return stmt
        term = f"%{search}%"
        return stmt.where(
            or_(
                ChatSession.title.ilike(term),
                ChatSession.student.has(
                    Student.user.has(User.name.ilike(term))
                ),
                ChatSession.subject.has(
                    Subject.name.ilike(term)
                ),
                ChatSession.school_class.has(
                    SchoolClass.name.ilike(term)
                ),
                select(ChatMessage.id)
                .where(
                    ChatMessage.chat_session_id == ChatSession.id,
                    ChatMessage.message.ilike(term),
                )
                .correlate(ChatSession)
                .exists(),
            )
        )

    async def _paginate_chat_sessions(
        self,
        stmt,
        *,
        page: int,
        page_size: int,
        sort_by: str | None,
        sort_direction: str,
    ) -> dict[str, Any]:
        """Paginate chat sessions"""
        count_stmt = select(func.count()).select_from(
            stmt.order_by(None).subquery()
        )
        total = await self.session.scalar(count_stmt) or 0
        stmt = self._apply_sorting(stmt, ChatSession, sort_by, sort_direction)
        rows = (
            await self.session.scalars(
                stmt.offset((page - 1) * page_size).limit(page_size)
            )
        ).unique().all()

        items = [self._serialize_chat_session(row) for row in rows]
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def _admin_dashboard(self) -> dict[str, Any]:
        """Admin dashboard summary"""
        from datetime import timedelta

        today = date.today()
        today_start = datetime.combine(today, datetime.min.time(), tzinfo=UTC)
        sessions_today = (
            await self.session.scalar(
                select(func.count())
                .select_from(ChatSession)
                .where(ChatSession.created_at >= today_start)
            )
            or 0
        )

        top_student_row = (
            await self.session.execute(
                select(ChatSession.student_id, func.count(ChatSession.id).label("total"))
                .group_by(ChatSession.student_id)
                .order_by(desc("total"))
                .limit(1)
            )
        ).first()

        popular_subject_row = (
            await self.session.execute(
                select(ChatSession.subject_id, func.count(ChatSession.id).label("total"))
                .group_by(ChatSession.subject_id)
                .order_by(desc("total"))
                .limit(1)
            )
        ).first()

        trend = []
        for offset in range(6, -1, -1):
            day = today - timedelta(days=offset)
            start = datetime.combine(day, datetime.min.time(), tzinfo=UTC)
            end = start + timedelta(days=1)
            total = (
                await self.session.scalar(
                    select(func.count())
                    .select_from(ChatSession)
                    .where(
                        ChatSession.created_at >= start,
                        ChatSession.created_at < end,
                    )
                )
                or 0
            )
            trend.append({"date": day.isoformat(), "total_sessions": total})

        return {
            "total_students": (
                await self.session.scalar(select(func.count()).select_from(Student))
                or 0
            ),
            "total_teachers": (
                await self.session.scalar(select(func.count()).select_from(Teacher))
                or 0
            ),
            "total_classes": (
                await self.session.scalar(select(func.count()).select_from(SchoolClass))
                or 0
            ),
            "total_chats_today": sessions_today,
            "most_active_student_id": getattr(
                top_student_row, "student_id", None
            ),
            "most_active_student_total": getattr(top_student_row, "total", 0),
            "most_popular_subject_id": getattr(
                popular_subject_row, "subject_id", None
            ),
            "most_popular_subject_total": getattr(
                popular_subject_row, "total", 0
            ),
            "chat_trend": trend,
            "generated_at": datetime.now(UTC).isoformat(),
        }

    async def _teacher_dashboard(self, current_user: CurrentUser) -> dict[str, Any]:
        """Teacher dashboard summary"""
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        teacher = await user_service._teacher_for_user(current_user.id)
        scope = await self._teacher_scope_conditions(teacher.id)

        chat_total = 0
        student_total = 0

        if scope:
            chat_total = (
                await self.session.scalar(
                    select(func.count())
                    .select_from(ChatSession)
                    .where(or_(*scope))
                )
                or 0
            )

            class_ids = {
                assignment.class_id
                for assignment in (
                    await self.session.scalars(
                        select(TeachingAssignment).where(
                            TeachingAssignment.teacher_id == teacher.id
                        )
                    )
                ).all()
            } | {
                school_class.id
                for school_class in (
                    await self.session.scalars(
                        select(SchoolClass).where(
                            SchoolClass.homeroom_teacher_id == teacher.id
                        )
                    )
                ).all()
            }

            if class_ids:
                student_total = (
                    await self.session.scalar(
                        select(func.count())
                        .select_from(Student)
                        .where(Student.class_id.in_(class_ids))
                    )
                    or 0
                )

        return {
            "teacher_id": teacher.id,
            "total_chats": chat_total,
            "total_students_in_scope": student_total,
            "total_assignments": (
                await self.session.scalar(
                    select(func.count())
                    .select_from(TeachingAssignment)
                    .where(TeachingAssignment.teacher_id == teacher.id)
                )
                or 0
            ),
            "total_modules": (
                await self.session.scalar(
                    select(func.count())
                    .select_from(TeachingAssignment)
                    .where(TeachingAssignment.teacher_id == teacher.id)
                )
                or 0
            ),
            "generated_at": datetime.now(UTC).isoformat(),
        }

    async def _student_dashboard(self, current_user: CurrentUser) -> dict[str, Any]:
        """Student dashboard summary"""
        from app.services.chat_service import ChatService
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        student = await user_service._student_for_user(current_user.id)

        chat_service = ChatService(self.session)
        limit = await chat_service._get_or_create_limit(
            student.id, date.today()
        )

        return {
            "student_id": student.id,
            "total_sessions": (
                await self.session.scalar(
                    select(func.count())
                    .select_from(ChatSession)
                    .where(ChatSession.student_id == student.id)
                )
                or 0
            ),
            "total_messages": (
                await self.session.scalar(
                    select(func.count())
                    .select_from(ChatMessage)
                    .join(
                        ChatSession,
                        ChatSession.id == ChatMessage.chat_session_id,
                    )
                    .where(ChatSession.student_id == student.id)
                )
                or 0
            ),
            "remaining_limit": max(limit.limit_count - limit.used_count, 0),
            "limit_used": limit.used_count,
            "limit_total": limit.limit_count,
            "generated_at": datetime.now(UTC).isoformat(),
        }

    def _serialize_chat_session(
        self, chat_session: ChatSession
    ) -> dict[str, Any]:
        """Serialize chat session"""
        data = row_to_dict(chat_session)
        messages = sorted(chat_session.messages, key=lambda item: item.created_at)

        serialized_messages = []
        for message in messages:
            msg_dict = row_to_dict(message)
            msg_dict["sender"] = (
                "student"
                if message.sender_type == MessageSenderType.STUDENT
                else "ai"
            )
            msg_dict["text"] = message.message
            msg_dict["time"] = (
                message.created_at.strftime("%H:%M")
                if message.created_at
                else ""
            )
            serialized_messages.append(msg_dict)

        data["messages"] = serialized_messages
        data["sentiment"] = "Neutral"
        student_messages = [
            message
            for message in messages
            if message.sender_type == MessageSenderType.STUDENT
        ]
        data["question_count"] = len(student_messages)
        data["last_question"] = (
            student_messages[-1].message if student_messages else None
        )

        # Add eager relations
        data["subject_name"] = "Mata Pelajaran Asing"
        data["subject_slug"] = ""
        if chat_session.subject:
            data["subject"] = row_to_dict(chat_session.subject)
            data["subject_name"] = chat_session.subject.name
            data["subject_slug"] = (
                chat_session.subject.code.lower()
                if getattr(chat_session.subject, "code", None)
                else chat_session.subject.name.lower()
            )

        data["class_name"] = "Kelas Asing"
        if chat_session.school_class:
            data["school_class"] = row_to_dict(chat_session.school_class)
            data["class_name"] = chat_session.school_class.name

        data["student_name"] = "Siswa Asing"
        data["student_initials"] = "SA"
        data["student_color"] = "#1a6b45"
        if chat_session.student:
            data["student"] = row_to_dict(chat_session.student)
            if chat_session.student.user:
                data["student_name"] = chat_session.student.user.name
                names = chat_session.student.user.name.split()
                data["student_initials"] = (
                    "".join(part[0] for part in names).upper()[:2]
                    if names
                    else "S"
                )
            colors = ["#1a6b45", "#5b21b6", "#0f766e", "#92400e", "#1e40af"]
            data["student_color"] = colors[chat_session.student.id % len(colors)]

        if chat_session.created_at:
            data["date"] = chat_session.created_at.strftime("%d %b, %H:%M")
        else:
            data["date"] = "-"

        data["topic"] = chat_session.title or "Sesi Chat Baru"

        return data
