from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.chat_limits.schemas import ChatLimitCreate, ChatLimitUpdate

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("/student/chat-limit", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def get_my_chat_limit() -> None:
    not_implemented("FR-LIMIT-002")


@router.get("/admin/chat-limits", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_chat_limits() -> None:
    not_implemented("FR-LIMIT-006")


@router.post("/admin/chat-limits", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_chat_limit(payload: ChatLimitCreate) -> None:
    not_implemented("FR-LIMIT-001")


@router.put("/admin/chat-limits/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def update_chat_limit(id: UUID, payload: ChatLimitUpdate) -> None:
    not_implemented("FR-LIMIT-001")
