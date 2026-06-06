from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.routes.deps import get_chat_service, get_class_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.exceptions import BadRequestError
from app.core.rbac import CurrentUser, require_roles
from app.schemas.chat import ChatMessageCreate, ChatSessionCreate
from app.services.chat_service import ChatService
from app.services.class_service import ClassService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.STUDENT))])


@router.get("/student/subjects", response_model=SuccessResponse)
async def list_student_subjects(
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    class_service: ClassService = Depends(get_class_service),
) -> SuccessResponse:
    return SuccessResponse(data=await class_service.list_student_subjects(current_user))


@router.get("/student/chat-sessions", response_model=SuccessResponse)
async def list_chat_sessions(
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: ChatService = Depends(get_chat_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_my_chat_sessions(current_user))


@router.post("/student/chat-sessions", response_model=SuccessResponse)
async def create_chat_session(
    payload: ChatSessionCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: ChatService = Depends(get_chat_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.create_chat_session(current_user, payload.model_dump())
    )


@router.get("/student/chat-sessions/{id}", response_model=SuccessResponse)
async def get_chat_session(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: ChatService = Depends(get_chat_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.get_chat_session(current_user, id))


@router.post("/student/chat-sessions/{id}/messages", response_model=SuccessResponse)
async def create_chat_message(
    id: int,
    payload: ChatMessageCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: ChatService = Depends(get_chat_service),
) -> SuccessResponse:
    if not payload.message.strip():
        raise BadRequestError("Pesan wajib diisi.")
    return SuccessResponse(
        data=await service.create_chat_message(
            current_user,
            id,
            payload.message,
        )
    )


@router.delete("/student/chat-sessions/{id}", response_model=SuccessResponse)
async def delete_chat_session(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: ChatService = Depends(get_chat_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.delete_chat_session(current_user, id)
    )
