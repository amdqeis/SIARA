from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from app.api.routes.deps import get_mvp_service
from app.core.exceptions import NotFoundError
from app.core.rbac import CurrentUser, get_current_user
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/files/modules/{id}/download")
async def download_module_file(
    id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    service: MvpService = Depends(get_mvp_service),
) -> FileResponse:
    file_url = await service.authorize_module_download(current_user, id)
    if not file_url:
        raise NotFoundError("File modul tidak tersedia.")
    return FileResponse(file_url)
