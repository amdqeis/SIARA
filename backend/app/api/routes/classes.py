from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_class_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import require_roles
from app.schemas.classes import ClassCreate, ClassMigrationRequest, ClassUpdate
from app.services.class_service import ClassService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("", response_model=SuccessResponse)
async def list_classes(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: ClassService = Depends(get_class_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_admin_classes(page=page, page_size=page_size))


@router.post("", response_model=SuccessResponse)
async def create_class(
    payload: ClassCreate, service: ClassService = Depends(get_class_service)
) -> SuccessResponse:
    from app.models.classes import SchoolClass

    return SuccessResponse(data=await service.create_row(SchoolClass, payload.model_dump()))


@router.put("/{id}", response_model=SuccessResponse)
async def update_class(
    id: int,
    payload: ClassUpdate,
    service: ClassService = Depends(get_class_service),
) -> SuccessResponse:
    from app.models.classes import SchoolClass

    return SuccessResponse(data=await service.update_row(SchoolClass, id, payload.model_dump()))


@router.delete("/{id}", response_model=SuccessResponse)
async def delete_class(id: int, service: ClassService = Depends(get_class_service)) -> SuccessResponse:
    from app.models.classes import SchoolClass

    return SuccessResponse(data=await service.delete_row(SchoolClass, id))


@router.get("/{id}/students", response_model=SuccessResponse)
async def list_class_students(
    id: int,
    service: ClassService = Depends(get_class_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_students(page=1, page_size=200, class_id=id, sort_by="name")
    )


@router.post("/migrate", response_model=SuccessResponse)
async def migrate_class(payload: ClassMigrationRequest) -> SuccessResponse:
    return SuccessResponse(
        data={"message": "Gunakan /api/admin/class-migrations untuk migrasi MVP."}
    )
