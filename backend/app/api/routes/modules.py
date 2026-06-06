from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, Query, UploadFile
from pydantic import BaseModel, ValidationError

from app.api.routes.deps import get_module_service
from app.common.responses import SuccessResponse
from app.core.constants import ModuleStatus, UserRole
from app.core.exceptions import BadRequestError
from app.core.rbac import CurrentUser, require_roles
from app.schemas.modules import ModuleCreatePayload, ModuleUpdate
from app.services.module_service import ModuleService

router = APIRouter()


ALLOWED_MODULE_EXTENSIONS = {".pdf", ".docx", ".pptx"}


def _validate_module_upload_filename(filename: str | None) -> None:
    if (Path(filename or "").suffix.lower()) not in ALLOWED_MODULE_EXTENSIONS:
        raise BadRequestError("Upload modul hanya mendukung file PDF, DOCX, atau PPTX.")


def _parse_module_payload(payload: str, model: type[BaseModel]) -> dict[str, object]:
    try:
        return model.model_validate(json.loads(payload)).model_dump()
    except (json.JSONDecodeError, ValidationError) as exc:
        raise BadRequestError("Payload modul tidak valid.") from exc


@router.get("/teacher/modules", response_model=SuccessResponse)
async def list_teacher_modules(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    class_id: int | None = Query(default=None),
    subject_id: int | None = Query(default=None),
    status: ModuleStatus | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="desc"),
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: ModuleService = Depends(get_module_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_teacher_modules(
            current_user,
            page=page,
            page_size=page_size,
            class_id=class_id,
            subject_id=subject_id,
            status=status,
            start_date=start_date,
            end_date=end_date,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )


@router.post("/teacher/modules", response_model=SuccessResponse)
async def create_teacher_module(
    background_tasks: BackgroundTasks,
    payload: str = Form(...),
    file: UploadFile = File(...),
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: ModuleService = Depends(get_module_service),
) -> SuccessResponse:
    _validate_module_upload_filename(file.filename)
    data = _parse_module_payload(payload, ModuleCreatePayload)
    module = await service.create_module_for_teacher(
        current_user,
        data,
        filename=file.filename,
        content=await file.read(),
        content_type=file.content_type or "application/octet-stream",
    )
    if isinstance(service, ModuleService):
        background_tasks.add_task(ModuleService.process_module_background, module["id"])
    return SuccessResponse(
        data=module
    )


@router.get("/teacher/modules/{id}", response_model=SuccessResponse)
async def get_teacher_module(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: ModuleService = Depends(get_module_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.get_teacher_module(current_user, id))


@router.put("/teacher/modules/{id}", response_model=SuccessResponse)
async def update_teacher_module(
    id: int,
    background_tasks: BackgroundTasks,
    payload: str = Form(...),
    file: UploadFile | None = File(default=None),
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: ModuleService = Depends(get_module_service),
) -> SuccessResponse:
    if file is not None:
        _validate_module_upload_filename(file.filename)
    data = _parse_module_payload(payload, ModuleUpdate)
    module = await service.update_teacher_module(
        current_user,
        id,
        data,
        filename=file.filename if file is not None else None,
        content=await file.read() if file is not None else None,
        content_type=(file.content_type or "application/octet-stream") if file is not None else None,
    )
    if file is not None and isinstance(service, ModuleService):
        background_tasks.add_task(ModuleService.process_module_background, module["id"], True)
    return SuccessResponse(data=module)


@router.delete("/teacher/modules/{id}", response_model=SuccessResponse)
async def delete_teacher_module(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: ModuleService = Depends(get_module_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_teacher_module(current_user, id))


@router.get(
    "/admin/modules",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_admin_modules(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    class_id: int | None = Query(default=None),
    subject_id: int | None = Query(default=None),
    status: ModuleStatus | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="desc"),
    service: ModuleService = Depends(get_module_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_admin_modules(
            page=page,
            page_size=page_size,
            class_id=class_id,
            subject_id=subject_id,
            status=status,
            start_date=start_date,
            end_date=end_date,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )


@router.get(
    "/admin/modules/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def get_admin_module(id: int, service: ModuleService = Depends(get_module_service)) -> SuccessResponse:
    return SuccessResponse(data=await service.get_admin_module(id))


@router.patch(
    "/admin/modules/{id}/archive",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def archive_module(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: ModuleService = Depends(get_module_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.archive_module(id, current_user))


@router.delete(
    "/admin/modules/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def delete_admin_module(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: ModuleService = Depends(get_module_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_admin_module(id, current_user))
