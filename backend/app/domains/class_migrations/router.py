from __future__ import annotations

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.class_migrations.schemas import MigrationConfirmRequest, MigrationPreviewRequest

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.post("/admin/class-migrations/preview", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def preview_class_migration(payload: MigrationPreviewRequest) -> None:
    not_implemented("FR-MIGRATION-007")


@router.post("/admin/class-migrations", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def confirm_class_migration(payload: MigrationConfirmRequest) -> None:
    not_implemented("FR-MIGRATION-008")


@router.get("/admin/class-migrations", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_class_migrations() -> None:
    not_implemented("FR-MIGRATION-010")
