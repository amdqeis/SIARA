from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from typing import Any

from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.constants import UserRole
from app.core.rbac import CurrentUser
from app.models.chat import ChatMessage, ChatSession
from app.models.classes import SchoolClass
from app.models.modules import LearningModule
from app.models.students import Student
from app.models.subjects import Subject
from app.models.teachers import Teacher
from app.models.users import User
from app.services.base_service import BaseService
from app.services.chat_history_service import ChatHistoryService
from app.services.chat_service import ChatService
from app.services.teacher_service import TeacherService
from app.services.user_service import UserService


class DashboardService(BaseService):
    """Service untuk dashboard summary"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.user_service = UserService(session)
        self.chat_history_service = ChatHistoryService(session)
        self.chat_service = ChatService(session)

    async def dashboard_summary(self, current_user: CurrentUser) -> dict[str, Any]:
        """Get dashboard summary based on user role"""
        if current_user.role == UserRole.ADMIN:
            return await self._admin_dashboard()
        if current_user.role == UserRole.TEACHER:
            return await self._teacher_dashboard(current_user)
        return await self._student_dashboard(current_user)

    async def _admin_dashboard(self) -> dict[str, Any]:
        """Get admin dashboard summary"""
        today = date.today()
        today_start = datetime.combine(today, datetime.min.time(), tzinfo=UTC)
        sessions_today = await self.session.scalar(
            select(func.count()).select_from(ChatSession).where(ChatSession.created_at >= today_start)
        ) or 0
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
            total = await self.session.scalar(
                select(func.count()).select_from(ChatSession).where(
                    ChatSession.created_at >= start, ChatSession.created_at < end
                )
            ) or 0
            trend.append({"date": day.isoformat(), "total_sessions": total})
        return {
            "total_students": await self.session.scalar(select(func.count()).select_from(Student)) or 0,
            "total_teachers": await self.session.scalar(select(func.count()).select_from(Teacher)) or 0,
            "total_classes": await self.session.scalar(select(func.count()).select_from(SchoolClass)) or 0,
            "total_subjects": await self.session.scalar(select(func.count()).select_from(Subject)) or 0,
            "total_chats_today": sessions_today,
            "most_active_student_id": getattr(top_student_row, "student_id", None),
            "most_active_student_total": getattr(top_student_row, "total", 0),
            "most_popular_subject_id": getattr(popular_subject_row, "subject_id", None),
            "most_popular_subject_total": getattr(popular_subject_row, "total", 0),
            "chat_trend": trend,
            "generated_at": datetime.now(UTC).isoformat(),
        }

    async def _teacher_dashboard(self, current_user: CurrentUser) -> dict[str, Any]:
        """Get teacher dashboard summary"""
        teacher_service = TeacherService(self.session)
        profile = await teacher_service.get_my_profile(current_user)
        teacher_id = profile["id"]
        scope = await self.chat_history_service._teacher_scope_conditions(teacher_id)
        today_start = datetime.combine(date.today(), datetime.min.time(), tzinfo=UTC)

        assignment_rows = profile.get("teaching_assignments", [])
        homeroom_rows = profile.get("homeroom_classes", [])
        class_ids = {
            row["class_id"]
            for row in assignment_rows
            if row.get("class_id") is not None
        } | {
            row["id"]
            for row in homeroom_rows
            if row.get("id") is not None
        }
        subject_ids = {
            row["subject_id"]
            for row in assignment_rows
            if row.get("subject_id") is not None
        }

        total_chats = 0
        total_chat_today = 0
        recent_sessions: list[ChatSession] = []
        if scope:
            total_chats = (
                await self.session.scalar(
                    select(func.count()).select_from(ChatSession).where(or_(*scope))
                )
                or 0
            )
            total_chat_today = (
                await self.session.scalar(
                    select(func.count()).select_from(ChatSession).where(
                        or_(*scope),
                        ChatSession.created_at >= today_start,
                    )
                )
                or 0
            )
            recent_sessions = (
                await self.session.scalars(
                    select(ChatSession)
                    .where(or_(*scope))
                    .options(
                        selectinload(ChatSession.messages),
                        selectinload(ChatSession.subject),
                        selectinload(ChatSession.school_class),
                        selectinload(ChatSession.student).selectinload(Student.user),
                    )
                    .order_by(desc(ChatSession.created_at))
                    .limit(5)
                )
            ).unique().all()

        total_students_in_scope = 0
        if class_ids:
            total_students_in_scope = (
                await self.session.scalar(
                    select(func.count()).select_from(Student).where(
                        Student.class_id.in_(class_ids)
                    )
                )
                or 0
            )

        total_modules = (
            await self.session.scalar(
                select(func.count()).select_from(LearningModule).where(
                    LearningModule.teacher_id == teacher_id
                )
            )
            or 0
        )

        classes = [
            {
                "id": row.get("class_id"),
                "class_id": row.get("class_id"),
                "subject_id": row.get("subject_id"),
                "academic_year_id": row.get("academic_year_id"),
                "name": row.get("class_name") or row.get("class", {}).get("name") or "",
                "subject": row.get("subject_name") or row.get("subject", {}).get("name") or "",
                "academic_year": row.get("academic_year_name")
                or row.get("academic_year", {}).get("name")
                or "",
                "total_students": row.get("total_students", 0),
                "is_homeroom": bool(row.get("is_homeroom")),
            }
            for row in assignment_rows
        ]

        homeroom_classes = [
            await self._serialize_homeroom_class(class_row, today_start)
            for class_row in homeroom_rows
        ]

        activities = [
            self._serialize_teacher_activity(session_row)
            for session_row in recent_sessions
        ]
        chart_data = await self._teacher_chart_data(scope)

        stats = {
            "total_kelas": len(class_ids),
            "total_mapel": len(subject_ids),
            "total_modul": total_modules,
            "total_chat_today": total_chat_today,
            "total_students_in_scope": total_students_in_scope,
            "total_chats": total_chats,
        }

        return {
            "stats": stats,
            **stats,
            "teacher_id": teacher_id,
            "classes": classes,
            "homeroom": {
                "classes": homeroom_classes,
                "total_students": sum(item["total_students"] for item in homeroom_classes),
                "active_today": sum(item["active_today"] for item in homeroom_classes),
            },
            "activities": activities,
            "recent_activities": activities,
            "chart_data": chart_data,
            "generated_at": datetime.now(UTC).isoformat(),
        }

    async def _teacher_chart_data(self, scope: list[Any]) -> dict[str, list[Any]]:
        """Build teacher chart data."""
        labels: list[str] = []
        values: list[int] = []
        for offset in range(6, -1, -1):
            day = date.today() - timedelta(days=offset)
            start = datetime.combine(day, datetime.min.time(), tzinfo=UTC)
            end = start + timedelta(days=1)
            total = 0
            if scope:
                total = (
                    await self.session.scalar(
                        select(func.count()).select_from(ChatSession).where(
                            or_(*scope),
                            ChatSession.created_at >= start,
                            ChatSession.created_at < end,
                        )
                    )
                    or 0
                )
            labels.append(day.strftime("%d %b"))
            values.append(total)
        return {"labels": labels, "values": values}

    async def _serialize_homeroom_class(
        self, class_row: dict[str, Any], today_start: datetime
    ) -> dict[str, Any]:
        """Serialize homeroom class summary."""
        class_id = class_row["id"]
        active_today = (
            await self.session.scalar(
                select(func.count()).select_from(ChatSession).where(
                    ChatSession.class_id == class_id,
                    ChatSession.created_at >= today_start,
                )
            )
            or 0
        )
        top_row = (
            await self.session.execute(
                select(
                    Student.id,
                    User.name,
                    func.count(ChatSession.id).label("total"),
                )
                .join(User, Student.user_id == User.id)
                .join(ChatSession, ChatSession.student_id == Student.id)
                .where(ChatSession.class_id == class_id)
                .group_by(Student.id, User.name)
                .order_by(desc("total"))
                .limit(1)
            )
        ).first()
        return {
            "id": class_id,
            "class_name": class_row.get("name"),
            "academic_year": class_row.get("academic_year_name"),
            "total_students": class_row.get("total_students", 0),
            "active_today": active_today,
            "most_active": {
                "name": getattr(top_row, "name", None),
                "questions": getattr(top_row, "total", 0),
            },
        }

    def _serialize_teacher_activity(self, chat_session: ChatSession) -> dict[str, Any]:
        """Serialize teacher activity item."""
        data = self.chat_history_service._serialize_chat_session(chat_session)
        question_count = data.get("question_count", 0)
        data["type"] = "chat"
        data["text"] = (
            f"{data.get('student_name')} bertanya {question_count}x di {data.get('subject_name')}"
        )
        data["student"] = data.get("student_name")
        data["class"] = data.get("class_name")
        data["time"] = data.get("date")
        data["status"] = f"{question_count} pertanyaan"
        data["status_type"] = "success" if question_count else "info"
        return data

    async def admin_analytics(self, days: int = 7) -> dict[str, Any]:
        """Get admin analytics data for dashboard charts."""
        today = date.today()
        start_date = today - timedelta(days=days - 1)
        start_dt = datetime.combine(start_date, datetime.min.time(), tzinfo=UTC)

        # 1. Daily chat trend
        daily_labels: list[str] = []
        daily_values: list[int] = []

        for offset in range(days - 1, -1, -1):
            day = today - timedelta(days=offset)
            day_start = datetime.combine(day, datetime.min.time(), tzinfo=UTC)
            day_end = day_start + timedelta(days=1)
            total = await self.session.scalar(
                select(func.count()).select_from(ChatSession).where(
                    ChatSession.created_at >= day_start,
                    ChatSession.created_at < day_end,
                )
            ) or 0
            daily_labels.append(day.strftime("%d %b"))
            daily_values.append(total)

        # 2. Chat distribution per subject
        subject_rows = (
            await self.session.execute(
                select(
                    Subject.name,
                    func.count(ChatSession.id).label("total"),
                )
                .join(ChatSession, ChatSession.subject_id == Subject.id)
                .where(ChatSession.created_at >= start_dt)
                .group_by(Subject.name)
                .order_by(desc("total"))
                .limit(10)
            )
        ).all()
        subject_labels = [row.name for row in subject_rows]
        subject_values = [row.total for row in subject_rows]

        # 3. Chat distribution per class
        class_rows = (
            await self.session.execute(
                select(
                    SchoolClass.name,
                    func.count(ChatSession.id).label("total"),
                )
                .join(ChatSession, ChatSession.class_id == SchoolClass.id)
                .where(ChatSession.created_at >= start_dt)
                .group_by(SchoolClass.name)
                .order_by(desc("total"))
                .limit(10)
            )
        ).all()
        class_labels = [row.name for row in class_rows]
        class_values = [row.total for row in class_rows]

        # 4. Hourly activity distribution (all time or last N days)
        hourly_rows = (
            await self.session.execute(
                select(
                    func.extract("hour", ChatSession.created_at).label("hour"),
                    func.count(ChatSession.id).label("total"),
                )
                .where(ChatSession.created_at >= start_dt)
                .group_by("hour")
                .order_by("hour")
            )
        ).all()
        hourly_map = {int(row.hour): row.total for row in hourly_rows}
        hourly_labels = [f"{h:02d}:00" for h in range(24)]
        hourly_values = [hourly_map.get(h, 0) for h in range(24)]

        # 5. Messages per day (student questions only)
        msg_values: list[int] = []
        for offset in range(days - 1, -1, -1):
            day = today - timedelta(days=offset)
            day_start = datetime.combine(day, datetime.min.time(), tzinfo=UTC)
            day_end = day_start + timedelta(days=1)
            total = await self.session.scalar(
                select(func.count()).select_from(ChatMessage)
                .join(ChatSession, ChatSession.id == ChatMessage.chat_session_id)
                .where(
                    ChatMessage.created_at >= day_start,
                    ChatMessage.created_at < day_end,
                    ChatMessage.sender_type == "student",
                )
            ) or 0
            msg_values.append(total)

        return {
            "daily_trend": {"labels": daily_labels, "values": daily_values},
            "message_trend": {"labels": daily_labels, "values": msg_values},
            "subject_distribution": {"labels": subject_labels, "values": subject_values},
            "class_distribution": {"labels": class_labels, "values": class_values},
            "hourly_activity": {"labels": hourly_labels, "values": hourly_values},
            "period_days": days,
            "generated_at": datetime.now(UTC).isoformat(),
        }

    async def _student_dashboard(self, current_user: CurrentUser) -> dict[str, Any]:
        """Get student dashboard summary"""
        student = await self.user_service._student_for_user(current_user.id)
        limit = await self.chat_service._get_or_create_limit(student.id, date.today())
        return {
            "student_id": student.id,
            "total_sessions": await self.session.scalar(
                select(func.count()).select_from(ChatSession).where(ChatSession.student_id == student.id)
            ) or 0,
            "total_messages": await self.session.scalar(
                select(func.count()).select_from(ChatMessage).join(
                    ChatSession, ChatSession.id == ChatMessage.chat_session_id
                ).where(ChatSession.student_id == student.id)
            ) or 0,
            "remaining_limit": max(limit.limit_count - limit.used_count, 0),
            "limit_used": limit.used_count,
            "limit_total": limit.limit_count,
            "generated_at": datetime.now(UTC).isoformat(),
        }
