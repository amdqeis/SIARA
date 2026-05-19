from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import require_roles
from app.models.teachers import Teacher
from app.schemas.teachers import TeacherCreate, TeacherUpdate
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("", response_model=SuccessResponse)
async def list_teachers(service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(Teacher))


@router.post("", response_model=SuccessResponse)
async def create_teacher(
    payload: TeacherCreate,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_teacher(payload.model_dump()))


@router.get("/{id}", response_model=SuccessResponse)
async def get_teacher(id: UUID, service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.get_row(Teacher, id))


@router.put("/{id}", response_model=SuccessResponse)
async def update_teacher(
    id: UUID,
    payload: TeacherUpdate,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.update_teacher(id, payload.model_dump()))


@router.delete("/{id}", response_model=SuccessResponse)
async def delete_teacher(
    id: UUID, service: MvpService = Depends(get_mvp_service)
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_row(Teacher, id))
