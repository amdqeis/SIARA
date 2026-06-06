from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from app.api.routes.deps import get_export_service, get_module_service
from app.core.exceptions import NotFoundError
from app.core.rbac import CurrentUser, get_current_user
from app.integrations.storage.client import LocalStorageClient
from app.services.migration_export_moderation_service import ExportService
from app.services.module_service import ModuleService

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/files/modules/{id}/download")
async def download_module_file(
    id: int,
    current_user: CurrentUser = Depends(get_current_user),
    service: ModuleService = Depends(get_module_service),
) -> FileResponse:
    file_metadata = await service.authorize_module_download(current_user, id)
    if not file_metadata.get("file_path"):
        raise NotFoundError("File modul tidak tersedia.")
    resolved = LocalStorageClient.resolve_module_path(file_metadata["file_path"])
    return FileResponse(resolved, media_type=file_metadata["mime_type"], filename=resolved.name)


@router.get("/files/exports/{id}/download")
async def download_export_file(
    id: int,
    current_user: CurrentUser = Depends(get_current_user),
    service: ExportService = Depends(get_export_service),
) -> FileResponse:
    file_metadata = await service.authorize_export_download(current_user, id)
    resolved = Path(file_metadata["file_path"]).resolve(strict=False)
    if not resolved.exists() or not resolved.is_file():
        raise NotFoundError("File export tidak tersedia.")
    return FileResponse(
        resolved,
        media_type=file_metadata["mime_type"],
        filename=file_metadata["filename"],
    )
