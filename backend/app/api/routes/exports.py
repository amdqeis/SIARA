from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_export_service
from app.common.responses import SuccessResponse
from app.core.rbac import CurrentUser, get_current_user
from app.schemas.exports import ChatHistoryExportRequest
from app.services.migration_export_moderation_service import ExportService

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.post("/exports/chat-history/pdf", response_model=SuccessResponse)
async def export_chat_history_pdf(
    payload: ChatHistoryExportRequest,
    current_user: CurrentUser = Depends(get_current_user),
    service: ExportService = Depends(get_export_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.create_chat_history_export(current_user, payload.filters)
    )
