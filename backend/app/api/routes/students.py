from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.exceptions import BadRequestError
from app.core.rbac import CurrentUser, require_roles
from app.schemas.students import StudentCreate, StudentUpdate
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
    return SuccessResponse(
        data=await service.list_students(
            page=page,
            page_size=page_size,
            search=search,
            class_id=class_id,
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
    return SuccessResponse(data=await service.create_student(payload.model_dump(), actor=current_user))


@router.post("/import", response_model=SuccessResponse)
async def import_students(
    file: UploadFile = File(...),
    dry_run: bool = Form(default=False),
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    if not file.filename.lower().endswith(".csv"):
        raise BadRequestError("Import siswa hanya mendukung file CSV.")
    return SuccessResponse(
        data=await service.import_students_from_csv(
            await file.read(),
            actor=current_user,
            dry_run=dry_run,
        )
    )


@router.get("/{id}", response_model=SuccessResponse)
async def get_student(id: UUID, service: MvpService = Depends(get_mvp_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.get_student_detail(id))


@router.put("/{id}", response_model=SuccessResponse)
async def update_student(
    id: UUID,
    payload: StudentUpdate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_student(id, payload.model_dump(), actor=current_user)
    )


@router.delete("/{id}", response_model=SuccessResponse)
async def delete_student(
    id: UUID,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_student(id, actor=current_user))
