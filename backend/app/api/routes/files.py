from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from app.api.routes.deps import get_mvp_service
from app.core.exceptions import NotFoundError
from app.core.rbac import CurrentUser, get_current_user
from app.integrations.storage.client import LocalStorageClient
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/files/modules/{id}/download")
async def download_module_file(
    id: int,
    current_user: CurrentUser = Depends(get_current_user),
    service: MvpService = Depends(get_mvp_service),
) -> FileResponse:
    file_metadata = await service.authorize_module_download(current_user, id)
    if not file_metadata.get("file_path"):
        raise NotFoundError("File modul tidak tersedia.")
    resolved = LocalStorageClient.resolve_module_path(file_metadata["file_path"])
    return FileResponse(resolved, media_type=file_metadata["mime_type"], filename=resolved.name)
