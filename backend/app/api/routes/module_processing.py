from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import require_roles
from app.schemas.module_processing import ModuleProcessRequest
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.post("/admin/modules/{id}/process", response_model=SuccessResponse)
async def process_module(
    id: UUID,
    payload: ModuleProcessRequest,
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.process_module(id, payload.force_reindex))


@router.get("/admin/modules/{id}/chunks", response_model=SuccessResponse)
async def list_module_chunks(
    id: UUID, service: MvpService = Depends(get_mvp_service)
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_module_chunks(id))
