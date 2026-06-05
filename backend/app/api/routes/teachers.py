from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_teacher_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.schemas.teachers import TeacherCreate, TeacherUpdate
from app.services.teacher_service import TeacherService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("", response_model=SuccessResponse)
async def list_teachers(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="asc"),
    service: TeacherService = Depends(get_teacher_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_teachers(
            page=page,
            page_size=page_size,
            search=search,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )


@router.post("", response_model=SuccessResponse)
async def create_teacher(
    payload: TeacherCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: TeacherService = Depends(get_teacher_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_teacher(payload.model_dump(), actor=current_user))


@router.get("/{id}", response_model=SuccessResponse)
async def get_teacher(id: int, service: TeacherService = Depends(get_teacher_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.get_teacher_detail(id))


@router.put("/{id}", response_model=SuccessResponse)
async def update_teacher(
    id: int,
    payload: TeacherUpdate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: TeacherService = Depends(get_teacher_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_teacher(id, payload.model_dump(), actor=current_user)
    )


@router.delete("/{id}", response_model=SuccessResponse)
async def delete_teacher(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: TeacherService = Depends(get_teacher_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_teacher(id, actor=current_user))
