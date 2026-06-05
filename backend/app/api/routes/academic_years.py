from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_base_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.models.academic_years import AcademicYear
from app.schemas.academic_years import AcademicYearCreate, AcademicYearUpdate
from app.services.base_service import BaseService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("", response_model=SuccessResponse)
async def list_academic_years(service: BaseService = Depends(get_base_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(AcademicYear))


@router.post("", response_model=SuccessResponse)
async def create_academic_year(
    payload: AcademicYearCreate,
    service: BaseService = Depends(get_base_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_row(AcademicYear, payload.model_dump()))


@router.put("/{id}", response_model=SuccessResponse)
async def update_academic_year(
    id: int,
    payload: AcademicYearUpdate,
    service: BaseService = Depends(get_base_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.update_row(AcademicYear, id, payload.model_dump()))


@router.delete("/{id}", response_model=SuccessResponse)
async def delete_academic_year(
    id: int,
    service: BaseService = Depends(get_base_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_row(AcademicYear, id))


@router.patch("/{id}/activate", response_model=SuccessResponse)
async def activate_academic_year(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: BaseService = Depends(get_base_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.activate_academic_year(id, actor=current_user))
