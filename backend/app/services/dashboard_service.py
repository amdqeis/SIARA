from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from typing import Any

from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import UserRole
from app.core.rbac import CurrentUser
from app.models.chat import ChatMessage, ChatSession
from app.models.classes import SchoolClass
from app.models.modules import LearningModule
from app.models.students import Student
from app.models.subjects import Subject
from app.models.teachers import Teacher
from app.models.teaching_assignments import TeachingAssignment
from app.services.base_service import BaseService
from app.services.chat_history_service import ChatHistoryService
from app.services.chat_service import ChatService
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
        teacher = await self.user_service._teacher_for_user(current_user.id)
        scope = await self.chat_history_service._teacher_scope_conditions(teacher.id)
        chat_total = 0
        student_total = 0
        if scope:
            chat_total = await self.session.scalar(
                select(func.count()).select_from(ChatSession).where(or_(*scope))
            ) or 0
            class_ids = {
                assignment.class_id
                for assignment in (
                    await self.session.scalars(
                        select(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher.id)
                    )
                ).all()
            } | {
                school_class.id
                for school_class in (
                    await self.session.scalars(
                        select(SchoolClass).where(SchoolClass.homeroom_teacher_id == teacher.id)
                    )
                ).all()
            }
            if class_ids:
                student_total = await self.session.scalar(
                    select(func.count()).select_from(Student).where(Student.class_id.in_(class_ids))
                ) or 0
        return {
            "teacher_id": teacher.id,
            "total_chats": chat_total,
            "total_students_in_scope": student_total,
            "total_assignments": await self.session.scalar(
                select(func.count()).select_from(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher.id)
            ) or 0,
            "total_modules": await self.session.scalar(
                select(func.count()).select_from(LearningModule).where(LearningModule.teacher_id == teacher.id)
            ) or 0,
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
