from __future__ import annotations

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("/admin/chat-history", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_admin_chat_history() -> None:
    not_implemented("FR-HISTORY-001")


@router.get("/teacher/chat-history", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_teacher_chat_history() -> None:
    not_implemented("FR-HISTORY-003")


@router.get("/student/chat-history", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_student_chat_history() -> None:
    not_implemented("FR-HISTORY-007")
