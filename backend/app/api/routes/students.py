from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.exceptions import BadRequestError
from app.core.rbac import require_roles
from app.models.students import Student
from app.schemas.students import StudentCreate, StudentImportRequest, StudentUpdate
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("", response_model=SuccessResponse)
async def list_students(service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(Student))


@router.post("", response_model=SuccessResponse)
async def create_student(
    payload: StudentCreate,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_student(payload.model_dump()))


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
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.update_student(id, payload.model_dump()))


@router.delete("/{id}", response_model=SuccessResponse)
async def delete_student(
    id: UUID, service: MvpService = Depends(get_mvp_service)
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_row(Student, id))
