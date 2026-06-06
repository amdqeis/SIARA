from __future__ import annotations

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.services.audit_log_service import AuditLogService
from app.services.base_service import BaseService
from app.services.chat_history_service import ChatHistoryService
from app.services.chat_service import ChatService
from app.services.class_service import ClassService
from app.services.dashboard_service import DashboardService
from app.services.import_service import ImportService
from app.services.migration_export_moderation_service import ExportService, MigrationService, ModerationService
from app.services.module_service import ModuleService
from app.services.shared_delete_service import SharedDeleteService
from app.services.student_service import StudentService
from app.services.subject_service import SubjectService
from app.services.teacher_service import TeacherService
from app.services.teaching_assignment_service import TeachingAssignmentService
from app.services.user_service import UserService


def get_base_service(session: AsyncSession = Depends(get_session)) -> BaseService:
    return BaseService(session)

def get_user_service(session: AsyncSession = Depends(get_session)) -> UserService:
    return UserService(session)

def get_student_service(session: AsyncSession = Depends(get_session)) -> StudentService:
    return StudentService(session)

def get_teacher_service(session: AsyncSession = Depends(get_session)) -> TeacherService:
    return TeacherService(session)

def get_class_service(session: AsyncSession = Depends(get_session)) -> ClassService:
    return ClassService(session)

def get_subject_service(session: AsyncSession = Depends(get_session)) -> SubjectService:
    return SubjectService(session)

def get_module_service(session: AsyncSession = Depends(get_session)) -> ModuleService:
    return ModuleService(session)

def get_chat_service(session: AsyncSession = Depends(get_session)) -> ChatService:
    return ChatService(session)

def get_chat_history_service(session: AsyncSession = Depends(get_session)) -> ChatHistoryService:
    return ChatHistoryService(session)

def get_import_service(session: AsyncSession = Depends(get_session)) -> ImportService:
    return ImportService(session)

def get_migration_service(session: AsyncSession = Depends(get_session)) -> MigrationService:
    return MigrationService(session)

def get_export_service(session: AsyncSession = Depends(get_session)) -> ExportService:
    return ExportService(session)

def get_moderation_service(session: AsyncSession = Depends(get_session)) -> ModerationService:
    return ModerationService(session)

def get_dashboard_service(session: AsyncSession = Depends(get_session)) -> DashboardService:
    return DashboardService(session)

def get_audit_log_service(session: AsyncSession = Depends(get_session)) -> AuditLogService:
    return AuditLogService(session)

def get_teaching_assignment_service(session: AsyncSession = Depends(get_session)) -> TeachingAssignmentService:
    return TeachingAssignmentService(session)

def get_shared_delete_service(session: AsyncSession = Depends(get_session)) -> SharedDeleteService:
    return SharedDeleteService(session)
