from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.rbac import CurrentUser, get_current_user
from app.schemas.exports import ChatHistoryExportRequest
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.post("/exports/chat-history/pdf", response_model=SuccessResponse)
async def export_chat_history_pdf(
    payload: ChatHistoryExportRequest,
    current_user: CurrentUser = Depends(get_current_user),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.create_chat_history_export(current_user, payload.filters)
    )
