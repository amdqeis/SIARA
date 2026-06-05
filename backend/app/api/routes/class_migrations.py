from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_migration_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.schemas.class_migrations import MigrationConfirmRequest, MigrationPreviewRequest
from app.services.migration_export_moderation_service import MigrationService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.post("/admin/class-migrations/preview", response_model=SuccessResponse)
async def preview_class_migration(
    payload: MigrationPreviewRequest,
    service: MigrationService = Depends(get_migration_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.preview_migration(
            payload.from_class_id,
            payload.to_class_id,
            payload.mode,
            payload.student_ids,
        )
    )


@router.post("/admin/class-migrations", response_model=SuccessResponse)
async def confirm_class_migration(
    payload: MigrationConfirmRequest,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: MigrationService = Depends(get_migration_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.confirm_migration(current_user, payload.model_dump()))


@router.get("/admin/class-migrations", response_model=SuccessResponse)
async def list_class_migrations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: MigrationService = Depends(get_migration_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_class_migrations(page=page, page_size=page_size))
