from __future__ import annotations

from fastapi import APIRouter

from app.common.health import build_health_response
from app.common.responses import HealthResponse
from app.domains.academic_years.router import router as academic_years_router
from app.domains.audit_logs.router import router as audit_logs_router
from app.domains.auth.router import router as auth_router
from app.domains.chat.router import router as chat_router
from app.domains.chat_history.router import router as chat_history_router
from app.domains.chat_limits.router import router as chat_limits_router
from app.domains.class_migrations.router import router as class_migrations_router
from app.domains.classes.router import router as classes_router
from app.domains.dashboards.router import router as dashboards_router
from app.domains.exports.router import router as exports_router
from app.domains.files.router import router as files_router
from app.domains.moderation.router import router as moderation_router
from app.domains.module_processing.router import router as module_processing_router
from app.domains.modules.router import router as modules_router
from app.domains.notifications.router import router as notifications_router
from app.domains.students.router import router as students_router
from app.domains.subjects.router import router as subjects_router
from app.domains.teachers.router import router as teachers_router
from app.domains.teaching_assignments.router import router as teaching_assignments_router
from app.domains.users.router import router as users_router

api_router = APIRouter()


@api_router.get("/health", response_model=HealthResponse, tags=["health"])
async def health() -> HealthResponse:
    return build_health_response()


api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(users_router, tags=["admin: users"])
api_router.include_router(teachers_router, prefix="/admin/teachers", tags=["admin: teachers"])
api_router.include_router(students_router, prefix="/admin/students", tags=["admin: students"])
api_router.include_router(classes_router, prefix="/admin/classes", tags=["admin: classes"])
api_router.include_router(subjects_router, tags=["subjects"])
api_router.include_router(
    teaching_assignments_router,
    tags=["teaching assignments"],
)
api_router.include_router(
    academic_years_router,
    prefix="/admin/academic-years",
    tags=["admin: academic years"],
)
api_router.include_router(modules_router, tags=["modules"])
api_router.include_router(module_processing_router, tags=["module processing"])
api_router.include_router(chat_router, tags=["student chat"])
api_router.include_router(chat_limits_router, tags=["chat limits"])
api_router.include_router(chat_history_router, tags=["chat history"])
api_router.include_router(exports_router, tags=["exports"])
api_router.include_router(class_migrations_router, tags=["class migrations"])
api_router.include_router(dashboards_router, tags=["dashboards"])
api_router.include_router(moderation_router, tags=["moderation"])
api_router.include_router(audit_logs_router, prefix="/admin/audit-logs", tags=["admin: audit logs"])
api_router.include_router(files_router, tags=["files"])
api_router.include_router(notifications_router, tags=["notifications"])
