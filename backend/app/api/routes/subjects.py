from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_class_service, get_subject_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.models.subjects import Subject
from app.schemas.subjects import (
    ClassSubjectCreate,
    SubjectClassAssignRequest,
    SubjectCreate,
    SubjectUpdate,
)
from app.services.class_service import ClassService
from app.services.subject_service import SubjectService

router = APIRouter()


@router.get("/subjects", response_model=SuccessResponse)
async def list_subjects(service: SubjectService = Depends(get_subject_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(Subject))


@router.get(
    "/admin/subjects",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_admin_subjects(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="asc"),
    service: SubjectService = Depends(get_subject_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_admin_subjects(
            page=page,
            page_size=page_size,
            search=search,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )


@router.post(
    "/admin/subjects",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def create_subject(
    payload: SubjectCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: SubjectService = Depends(get_subject_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_subject(payload.model_dump(), actor=current_user))


@router.get(
    "/admin/subjects/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def get_admin_subject(
    id: int,
    service: SubjectService = Depends(get_subject_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.get_admin_subject_detail(id))


@router.put(
    "/admin/subjects/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def update_subject(
    id: int,
    payload: SubjectUpdate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: SubjectService = Depends(get_subject_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_subject(id, payload.model_dump(exclude_unset=True), actor=current_user)
    )


@router.delete(
    "/admin/subjects/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def delete_subject(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: SubjectService = Depends(get_subject_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_subject(id, actor=current_user))


@router.post(
    "/admin/class-subjects",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def assign_subject_to_class(
    payload: ClassSubjectCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: ClassService = Depends(get_class_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.create_class_subject(payload.model_dump(), actor=current_user)
    )


@router.post(
    "/admin/subjects/{id}/assign-classes",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def assign_subject_classes(
    id: int,
    payload: SubjectClassAssignRequest,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: ClassService = Depends(get_class_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.assign_subject_classes(
            subject_id=id,
            class_ids=payload.class_ids,
            actor=current_user,
        )
    )
