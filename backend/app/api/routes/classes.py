from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import require_roles
from app.models.classes import SchoolClass
from app.models.students import Student
from app.schemas.classes import ClassCreate, ClassMigrationRequest, ClassUpdate
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("", response_model=SuccessResponse)
async def list_classes(service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(SchoolClass))


@router.post("", response_model=SuccessResponse)
async def create_class(
    payload: ClassCreate, service: MvpService = Depends(get_mvp_service)
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_row(SchoolClass, payload.model_dump()))


@router.put("/{id}", response_model=SuccessResponse)
async def update_class(
    id: UUID,
    payload: ClassUpdate,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.update_row(SchoolClass, id, payload.model_dump()))


@router.delete("/{id}", response_model=SuccessResponse)
async def delete_class(id: UUID, service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_row(SchoolClass, id))


@router.get("/{id}/students", response_model=SuccessResponse)
async def list_class_students(
    id: UUID,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    rows = await service.list_rows(Student)
    return SuccessResponse(data=[row for row in rows if row["class_id"] == id])


@router.post("/migrate", response_model=SuccessResponse)
async def migrate_class(payload: ClassMigrationRequest) -> SuccessResponse:
    return SuccessResponse(
        data={"message": "Gunakan /api/v1/admin/class-migrations untuk migrasi MVP."}
    )
