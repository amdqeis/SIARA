from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_dashboard_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.services.dashboard_service import DashboardService

router = APIRouter()


@router.get(
    "/admin/dashboard",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def get_admin_dashboard(
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: DashboardService = Depends(get_dashboard_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.dashboard_summary(current_user))


@router.get(
    "/admin/dashboard/analytics",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def get_admin_analytics(
    days: int = Query(default=7, ge=1, le=90, description="Number of days to analyze"),
    service: DashboardService = Depends(get_dashboard_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.admin_analytics(days))


@router.get(
    "/teacher/dashboard",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.TEACHER))],
)
async def get_teacher_dashboard(
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: DashboardService = Depends(get_dashboard_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.dashboard_summary(current_user))


@router.get(
    "/student/dashboard",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.STUDENT))],
)
async def get_student_dashboard(
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: DashboardService = Depends(get_dashboard_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.dashboard_summary(current_user))

