from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.models.subjects import Subject
from app.schemas.subjects import ClassSubjectCreate, SubjectCreate, SubjectUpdate
from app.services.mvp import MvpService

router = APIRouter()


@router.get("/subjects", response_model=SuccessResponse)
async def list_subjects(service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(Subject))


@router.post(
    "/admin/subjects",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def create_subject(
    payload: SubjectCreate,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_row(Subject, payload.model_dump()))


@router.put(
    "/admin/subjects/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def update_subject(
    id: UUID,
    payload: SubjectUpdate,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.update_row(Subject, id, payload.model_dump()))


@router.delete(
    "/admin/subjects/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def delete_subject(
    id: UUID, service: MvpService = Depends(get_mvp_service)
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_row(Subject, id))


@router.post(
    "/admin/class-subjects",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def assign_subject_to_class(
    payload: ClassSubjectCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.create_class_subject(payload.model_dump(), actor=current_user)
    )
