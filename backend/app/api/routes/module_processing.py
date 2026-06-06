from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_module_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import require_roles
from app.schemas.module_processing import ModuleProcessRequest
from app.services.module_service import ModuleService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.post("/admin/modules/{id}/process", response_model=SuccessResponse)
async def process_module(
    id: int,
    payload: ModuleProcessRequest,
    service: ModuleService = Depends(get_module_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.process_module(id, payload.force_reindex))


@router.get("/admin/modules/{id}/chunks", response_model=SuccessResponse)
async def list_module_chunks(
    id: int, service: ModuleService = Depends(get_module_service)
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_module_chunks(id))
