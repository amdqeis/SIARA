from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.models.teachers import Teacher
from app.models.users import User
from app.schemas.teachers import TeacherCreate, TeacherUpdate
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("", response_model=SuccessResponse)
async def list_teachers(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="asc"),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_rows_paginated(
            Teacher,
            page=page,
            page_size=page_size,
            search=search,
            search_columns=[Teacher.nip, User.name, User.email] if search else None,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )


@router.post("", response_model=SuccessResponse)
async def create_teacher(
    payload: TeacherCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    data = await service.create_teacher(payload.model_dump())
    await service._write_audit_log(
        user_id=current_user.id,
        action="CREATE_TEACHER",
        target_type="teachers",
        target_id=data.get("id"),
        description=f"Menambah guru: {payload.name}",
    )
    return SuccessResponse(data=data)


@router.get("/{id}", response_model=SuccessResponse)
async def get_teacher(id: UUID, service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.get_row(Teacher, id))


@router.put("/{id}", response_model=SuccessResponse)
async def update_teacher(
    id: UUID,
    payload: TeacherUpdate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    data = await service.update_teacher(id, payload.model_dump())
    await service._write_audit_log(
        user_id=current_user.id,
        action="UPDATE_TEACHER",
        target_type="teachers",
        target_id=id,
    )
    return SuccessResponse(data=data)


@router.delete("/{id}", response_model=SuccessResponse)
async def delete_teacher(
    id: UUID,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    data = await service.delete_row(Teacher, id)
    await service._write_audit_log(
        user_id=current_user.id,
        action="DELETE_TEACHER",
        target_type="teachers",
        target_id=id,
    )
    return SuccessResponse(data=data)
