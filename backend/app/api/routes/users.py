from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import FileResponse

from app.api.routes.deps import get_import_service, get_student_service, get_user_service
from app.common.responses import SuccessResponse
from app.common.school_user_import import (
    TEMPLATE_FILE_PATH,
    TEMPLATE_FILENAME,
    XLSX_MIME_TYPE,
)
from app.core.constants import UserRole
from app.core.exceptions import BadRequestError, NotFoundError
from app.core.rbac import CurrentUser, require_roles
from app.models.users import User
from app.schemas.users import BulkDeleteUsersRequest, UserCreate, UserUpdate
from app.services.import_service import ImportService
from app.services.student_service import StudentService
from app.services.user_service import UserService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("/admin/users", response_model=SuccessResponse)
async def list_users(service: UserService = Depends(get_user_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(User))


@router.post("/admin/users", response_model=SuccessResponse)
async def create_user(
    payload: UserCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: UserService = Depends(get_user_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_user(payload.model_dump(), actor=current_user))


@router.get("/admin/users/import/template")
async def download_school_user_import_template() -> FileResponse:
    if not TEMPLATE_FILE_PATH.is_file():
        raise NotFoundError(
            f"Template import belum tersedia di server. Taruh file di {TEMPLATE_FILE_PATH}."
        )
    return FileResponse(
        TEMPLATE_FILE_PATH,
        media_type=XLSX_MIME_TYPE,
        filename=TEMPLATE_FILENAME,
    )


@router.post("/admin/users/import", response_model=SuccessResponse)
async def import_school_users(
    file: UploadFile = File(...),
    dry_run: bool = Form(default=False),
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: ImportService = Depends(get_import_service),
) -> SuccessResponse:
    filename = (file.filename or "").lower()
    if not filename.endswith(".xlsx"):
        raise BadRequestError("Import user sekolah hanya mendukung file XLSX.")
    return SuccessResponse(
        data=await service.import_school_users_from_excel(
            await file.read(),
            actor=current_user,
            dry_run=dry_run,
        )
    )


@router.get("/admin/users/{id}", response_model=SuccessResponse)
async def get_user(id: int, service: UserService = Depends(get_user_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.get_row(User, id))


@router.put("/admin/users/{id}", response_model=SuccessResponse)
async def update_user(
    id: int,
    payload: UserUpdate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: UserService = Depends(get_user_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_user(id, payload.model_dump(), actor=current_user)
    )


@router.delete("/admin/users/{id}", response_model=SuccessResponse)
async def delete_user(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: UserService = Depends(get_user_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_user(id, actor=current_user))


@router.post("/admin/users/bulk-delete", response_model=SuccessResponse)
async def bulk_delete_users(
    payload: BulkDeleteUsersRequest,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: StudentService = Depends(get_student_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.bulk_delete_school_users(
            role=payload.role,
            ids=payload.ids,
            actor=current_user,
        )
    )
