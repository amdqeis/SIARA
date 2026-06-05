from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_moderation_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, get_optional_current_user, require_roles
from app.schemas.moderation import ModerationCheckRequest
from app.services.migration_export_moderation_service import ModerationService

router = APIRouter()


@router.post("/moderation/check", response_model=SuccessResponse)
async def check_moderation(
    payload: ModerationCheckRequest,
    current_user: CurrentUser | None = Depends(get_optional_current_user),
    service: ModerationService = Depends(get_moderation_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.check_moderation(payload.question, current_user))


@router.get(
    "/admin/moderation/violations",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_moderation_violations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: ModerationService = Depends(get_moderation_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_moderation_violations(page=page, page_size=page_size)
    )
