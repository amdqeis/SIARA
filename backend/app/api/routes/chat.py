from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.exceptions import BadRequestError
from app.core.rbac import CurrentUser, require_roles
from app.schemas.chat import ChatSessionCreate
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.STUDENT))])


@router.get("/student/subjects", response_model=SuccessResponse)
async def list_student_subjects(
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_student_subjects(current_user))


@router.get("/student/chat-sessions", response_model=SuccessResponse)
async def list_chat_sessions(
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_my_chat_sessions(current_user))


@router.post("/student/chat-sessions", response_model=SuccessResponse)
async def create_chat_session(
    payload: ChatSessionCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.create_chat_session(current_user, payload.model_dump())
    )


@router.get("/student/chat-sessions/{id}", response_model=SuccessResponse)
async def get_chat_session(
    id: UUID,
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.get_chat_session(current_user, id))


@router.post("/student/chat-sessions/{id}/messages", response_model=SuccessResponse)
async def create_chat_message(
    id: UUID,
    message: str | None = Form(default=None),
    file: UploadFile | None = File(default=None),
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    if not (message and message.strip()) and file is None:
        raise BadRequestError("Minimal kirim pesan atau file PDF.")
    return SuccessResponse(
        data=await service.create_chat_message(
            current_user,
            id,
            message or "",
            attachment=(
                {
                    "filename": file.filename,
                    "content": await file.read(),
                    "content_type": file.content_type or "application/octet-stream",
                }
                if file is not None
                else None
            ),
        )
    )
