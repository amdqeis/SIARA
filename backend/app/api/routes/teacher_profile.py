from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_teacher_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.services.teacher_service import TeacherService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.TEACHER))])


@router.get("/teacher/profile", response_model=SuccessResponse)
async def get_my_teacher_profile(
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: TeacherService = Depends(get_teacher_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.get_my_profile(current_user))
