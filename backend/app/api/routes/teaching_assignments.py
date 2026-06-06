from __future__ import annotations

from fastapi import APIRouter, Depends
from app.api.routes.deps import get_teaching_assignment_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.schemas.teaching_assignments import (
    TeachingAssignmentCreate,
    TeachingAssignmentUpdate,
)
from app.services.teaching_assignment_service import TeachingAssignmentService

router = APIRouter()


@router.get(
    "/admin/teaching-assignments",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_teaching_assignments(
    service: TeachingAssignmentService = Depends(get_teaching_assignment_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_teaching_assignments())


@router.post(
    "/admin/teaching-assignments",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def create_teaching_assignment(
    payload: TeachingAssignmentCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: TeachingAssignmentService = Depends(get_teaching_assignment_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.create_teaching_assignment(payload.model_dump(), actor=current_user)
    )


@router.put(
    "/admin/teaching-assignments/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def update_teaching_assignment(
    id: int,
    payload: TeachingAssignmentUpdate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: TeachingAssignmentService = Depends(get_teaching_assignment_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_teaching_assignment(id, payload.model_dump(), actor=current_user)
    )


@router.delete(
    "/admin/teaching-assignments/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def delete_teaching_assignment(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: TeachingAssignmentService = Depends(get_teaching_assignment_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_teaching_assignment(id, actor=current_user))


@router.get("/teacher/teaching-assignments", response_model=SuccessResponse)
async def list_my_teaching_assignments(
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: TeachingAssignmentService = Depends(get_teaching_assignment_service),
) -> SuccessResponse:
    assignments = await service.list_my_teaching_assignments(current_user)
    return SuccessResponse(data=assignments)
