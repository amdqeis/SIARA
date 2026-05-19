from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.models.chat_limits import ChatLimit
from app.schemas.chat_limits import ChatLimitCreate, ChatLimitUpdate
from app.services.mvp import MvpService

router = APIRouter()


@router.get("/student/chat-limit", response_model=SuccessResponse)
async def get_my_chat_limit(
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.get_my_chat_limit(current_user))


@router.get(
    "/admin/chat-limits",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_chat_limits(service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(ChatLimit))


@router.post(
    "/admin/chat-limits",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def create_chat_limit(
    payload: ChatLimitCreate,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_row(ChatLimit, payload.model_dump()))


@router.put(
    "/admin/chat-limits/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def update_chat_limit(
    id: UUID,
    payload: ChatLimitUpdate,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.update_row(ChatLimit, id, payload.model_dump()))
