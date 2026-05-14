from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.chat.schemas import ChatMessageCreate, ChatSessionCreate

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("/student/subjects", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_student_subjects() -> None:
    not_implemented("FR-CHAT-001")


@router.get("/student/chat-sessions", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_chat_sessions() -> None:
    not_implemented("FR-CHAT-013")


@router.post("/student/chat-sessions", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_chat_session(payload: ChatSessionCreate) -> None:
    not_implemented("FR-CHAT-003")


@router.get("/student/chat-sessions/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def get_chat_session(id: UUID) -> None:
    not_implemented("FR-CHAT-013")


@router.post("/student/chat-sessions/{id}/messages", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_chat_message(id: UUID, payload: ChatMessageCreate) -> None:
    not_implemented("FR-CHAT-004")
