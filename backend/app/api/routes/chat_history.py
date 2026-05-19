from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import require_roles
from app.models.chat import ChatSession
from app.services.mvp import MvpService

router = APIRouter()


@router.get(
    "/admin/chat-history",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_admin_chat_history(
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(ChatSession))


@router.get(
    "/teacher/chat-history",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.TEACHER))],
)
async def list_teacher_chat_history(
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(ChatSession))


@router.get(
    "/student/chat-history",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.STUDENT))],
)
async def list_student_chat_history(
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(ChatSession))
