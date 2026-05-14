from __future__ import annotations

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.exports.schemas import ChatHistoryExportRequest

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.post("/exports/chat-history/pdf", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def export_chat_history_pdf(payload: ChatHistoryExportRequest) -> None:
    not_implemented("FR-EXPORT-001")
