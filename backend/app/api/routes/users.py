from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.models.users import User
from app.schemas.users import UserCreate, UserUpdate
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("/admin/users", response_model=SuccessResponse)
async def list_users(service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(User))


@router.post("/admin/users", response_model=SuccessResponse)
async def create_user(
    payload: UserCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_user(payload.model_dump(), actor=current_user))


@router.get("/admin/users/{id}", response_model=SuccessResponse)
async def get_user(id: UUID, service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.get_row(User, id))


@router.put("/admin/users/{id}", response_model=SuccessResponse)
async def update_user(
    id: UUID,
    payload: UserUpdate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_user(id, payload.model_dump(), actor=current_user)
    )


@router.delete("/admin/users/{id}", response_model=SuccessResponse)
async def delete_user(
    id: UUID,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_user(id, actor=current_user))
