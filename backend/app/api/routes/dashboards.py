from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.services.mvp import MvpService

router = APIRouter()


@router.get(
    "/admin/dashboard",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def get_admin_dashboard(
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.dashboard_summary(current_user))


@router.get(
    "/teacher/dashboard",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.TEACHER))],
)
async def get_teacher_dashboard(
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.dashboard_summary(current_user))


@router.get(
    "/student/dashboard",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.STUDENT))],
)
async def get_student_dashboard(
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.dashboard_summary(current_user))
