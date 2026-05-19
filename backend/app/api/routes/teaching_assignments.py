from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.models.teaching_assignments import TeachingAssignment
from app.schemas.teaching_assignments import (
    TeachingAssignmentCreate,
    TeachingAssignmentUpdate,
)
from app.services.mvp import MvpService

router = APIRouter()


@router.get(
    "/admin/teaching-assignments",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_teaching_assignments(
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(TeachingAssignment))


@router.post(
    "/admin/teaching-assignments",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def create_teaching_assignment(
    payload: TeachingAssignmentCreate,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_row(TeachingAssignment, payload.model_dump()))


@router.put(
    "/admin/teaching-assignments/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def update_teaching_assignment(
    id: UUID,
    payload: TeachingAssignmentUpdate,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_row(TeachingAssignment, id, payload.model_dump())
    )


@router.delete(
    "/admin/teaching-assignments/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def delete_teaching_assignment(
    id: UUID,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_row(TeachingAssignment, id))


@router.get("/teacher/teaching-assignments", response_model=SuccessResponse)
async def list_my_teaching_assignments(
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    teacher = await service._teacher_for_user(current_user.id)
    return SuccessResponse(
        data=await service.list_rows_paginated(
            TeachingAssignment,
            filters=[TeachingAssignment.teacher_id == teacher.id],
        )
    )
