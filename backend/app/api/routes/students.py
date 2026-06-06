from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile

from app.api.routes.deps import get_import_service, get_student_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.exceptions import BadRequestError
from app.core.rbac import CurrentUser, require_roles
from app.schemas.students import StudentCreate, StudentUpdate
from app.services.import_service import ImportService
from app.services.student_service import StudentService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("", response_model=SuccessResponse)
async def list_students(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None),
    class_id: int | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="asc"),
    service: StudentService = Depends(get_student_service),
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
    service: StudentService = Depends(get_student_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.create_student(payload.model_dump(), actor=current_user))


@router.post("/import", response_model=SuccessResponse)
async def import_students(
    file: UploadFile = File(...),
    dry_run: bool = Form(default=False),
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: ImportService = Depends(get_import_service),
) -> SuccessResponse:
    filename = (file.filename or "").lower()
    content = await file.read()
    if filename.endswith(".csv"):
        data = await service.import_students_from_csv(
            content,
            actor=current_user,
            dry_run=dry_run,
        )
    elif filename.endswith(".xlsx"):
        data = await service.import_students_from_excel(
            content,
            actor=current_user,
            dry_run=dry_run,
        )
    else:
        raise BadRequestError("Import siswa hanya mendukung file CSV atau XLSX.")
    return SuccessResponse(
        data=data
    )


@router.get("/{id}", response_model=SuccessResponse)
async def get_student(id: int, service: StudentService = Depends(get_student_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.get_student_detail(id))


@router.put("/{id}", response_model=SuccessResponse)
async def update_student(
    id: int,
    payload: StudentUpdate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: StudentService = Depends(get_student_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_student(id, payload.model_dump(), actor=current_user)
    )


@router.delete("/{id}", response_model=SuccessResponse)
async def delete_student(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: StudentService = Depends(get_student_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_student(id, actor=current_user))
