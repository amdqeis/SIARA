from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import ModuleStatus, UserRole
from app.core.rbac import CurrentUser, require_roles
from app.models.modules import LearningModule
from app.schemas.modules import ModuleCreate, ModuleReviewRequest, ModuleUpdate
from app.services.mvp import MvpService

router = APIRouter()


@router.get("/teacher/modules", response_model=SuccessResponse)
async def list_teacher_modules(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="desc"),
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    teacher = await service._teacher_for_user(current_user.id)
    return SuccessResponse(
        data=await service.list_rows_paginated(
            LearningModule,
            page=page,
            page_size=page_size,
            filters=[LearningModule.teacher_id == teacher.id],
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )


@router.post("/teacher/modules", response_model=SuccessResponse)
async def create_teacher_module(
    payload: ModuleCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.create_module_for_teacher(current_user, payload.model_dump())
    )


@router.get("/teacher/modules/{id}", response_model=SuccessResponse)
async def get_teacher_module(
    id: UUID,
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.get_row(LearningModule, id) | {"user_id": current_user.id}
    )


@router.put("/teacher/modules/{id}", response_model=SuccessResponse)
async def update_teacher_module(
    id: UUID,
    payload: ModuleUpdate,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.update_row(LearningModule, id, payload.model_dump()))


@router.delete("/teacher/modules/{id}", response_model=SuccessResponse)
async def delete_teacher_module(
    id: UUID,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_row(LearningModule, id))


@router.get(
    "/admin/modules",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_admin_modules(service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(LearningModule))


@router.patch(
    "/admin/modules/{id}/approve",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def approve_module(
    id: UUID, service: MvpService = Depends(get_mvp_service)
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_row(LearningModule, id, {"status": ModuleStatus.PUBLISHED})
    )


@router.patch(
    "/admin/modules/{id}/reject",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def reject_module(
    id: UUID,
    payload: ModuleReviewRequest,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_row(LearningModule, id, {"status": ModuleStatus.REJECTED})
        | {"reason": payload.reason}
    )


@router.patch(
    "/admin/modules/{id}/archive",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def archive_module(
    id: UUID, service: MvpService = Depends(get_mvp_service)
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_row(LearningModule, id, {"status": ModuleStatus.ARCHIVED})
    )
