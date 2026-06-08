from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from app.api.routes.academic_years import router as academic_years_router
from app.api.routes.audit_logs import router as audit_logs_router
from app.api.routes.auth import router as auth_router
from app.api.routes.chat import router as chat_router
from app.api.routes.chat_history import router as chat_history_router
from app.api.routes.chat_limits import router as chat_limits_router
from app.api.routes.class_migrations import router as class_migrations_router
from app.api.routes.classes import router as classes_router
from app.api.routes.dashboards import router as dashboards_router
from app.api.routes.exports import router as exports_router
from app.api.routes.files import router as files_router
from app.api.routes.moderation import router as moderation_router
from app.api.routes.module_processing import router as module_processing_router
from app.api.routes.modules import router as modules_router
from app.api.routes.students import router as students_router
from app.api.routes.subjects import router as subjects_router
from app.api.routes.support import router as support_router
from app.api.routes.teacher_profile import router as teacher_profile_router
from app.api.routes.teachers import router as teachers_router
from app.api.routes.teaching_assignments import router as teaching_assignments_router
from app.api.routes.users import router as users_router
from app.common.health import build_health_response
from app.common.responses import HealthResponse

api_router = APIRouter()


@api_router.get("/health", response_model=HealthResponse, tags=["health"])
async def health() -> HealthResponse:
    return build_health_response()


class GeminiTestRequest(BaseModel):
    question: str
    context: list[str] = []


@api_router.post("/gemini-test", tags=["test (development)"])
async def test_gemini(payload: GeminiTestRequest) -> dict[str, str]:
    from app.integrations.ai.client import GeminiAIClient

    client = GeminiAIClient()
    answer = await client.generate_answer(payload.question, payload.context)
    return {"answer": answer}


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
api_router.include_router(teacher_profile_router, tags=["teacher profile"])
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
api_router.include_router(support_router, prefix="", tags=["support"])
