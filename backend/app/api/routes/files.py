from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from app.api.routes.deps import get_mvp_service
from app.core.exceptions import NotFoundError
from app.core.rbac import get_current_user
from app.models.modules import LearningModule
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/files/modules/{id}/download")
async def download_module_file(
    id: UUID, service: MvpService = Depends(get_mvp_service)
) -> FileResponse:
    data = await service.get_row(LearningModule, id)
    file_url = data["file_url"]
    if not file_url:
        raise NotFoundError("File modul tidak tersedia.")
    return FileResponse(file_url)
