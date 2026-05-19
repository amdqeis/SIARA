from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.exceptions import BadRequestError
from app.core.rbac import CurrentUser, require_roles
from app.models.students import Student
from app.models.users import User
from app.schemas.students import StudentCreate, StudentImportRequest, StudentUpdate
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("", response_model=SuccessResponse)
async def list_students(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None),
    class_id: UUID | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="asc"),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    filters = []
    if class_id is not None:
        filters.append(Student.class_id == class_id)
    return SuccessResponse(
        data=await service.list_rows_paginated(
            Student,
            page=page,
            page_size=page_size,
            search=search,
            search_columns=[Student.nis, User.name, User.email] if search else None,
            filters=filters or None,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )


@router.post("", response_model=SuccessResponse)
async def create_student(
    payload: StudentCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    data = await service.create_student(payload.model_dump())
    await service._write_audit_log(
        user_id=current_user.id,
        action="CREATE_STUDENT",
        target_type="students",
        target_id=data.get("id"),
        description=f"Menambah siswa: {payload.name}",
    )
    return SuccessResponse(data=data)


@router.post("/import", response_model=SuccessResponse)
async def import_students(payload: StudentImportRequest) -> SuccessResponse:
    raise BadRequestError("Import siswa belum tersedia untuk file nyata pada MVP ini.")


@router.get("/{id}", response_model=SuccessResponse)
async def get_student(id: UUID, service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.get_row(Student, id))


@router.put("/{id}", response_model=SuccessResponse)
async def update_student(
    id: UUID,
    payload: StudentUpdate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    data = await service.update_student(id, payload.model_dump())
    await service._write_audit_log(
        user_id=current_user.id,
        action="UPDATE_STUDENT",
        target_type="students",
        target_id=id,
    )
    return SuccessResponse(data=data)


@router.delete("/{id}", response_model=SuccessResponse)
async def delete_student(
    id: UUID,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    data = await service.delete_row(Student, id)
    await service._write_audit_log(
        user_id=current_user.id,
        action="DELETE_STUDENT",
        target_type="students",
        target_id=id,
    )
    return SuccessResponse(data=data)
