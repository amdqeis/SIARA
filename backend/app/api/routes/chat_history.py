from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_chat_history_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.services.chat_history_service import ChatHistoryService

router = APIRouter()


@router.get(
    "/admin/chat-history",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_admin_chat_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    student_id: int | None = Query(default=None),
    class_id: int | None = Query(default=None),
    subject_id: int | None = Query(default=None),
    teacher_id: int | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="desc"),
    service: ChatHistoryService = Depends(get_chat_history_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_admin_chat_history(
            page=page,
            page_size=page_size,
            student_id=student_id,
            class_id=class_id,
            subject_id=subject_id,
            teacher_id=teacher_id,
            start_date=start_date,
            end_date=end_date,
            search=search,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )


@router.get(
    "/teacher/chat-history",
    response_model=SuccessResponse,
)
async def list_teacher_chat_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    scope: str = Query(default="all"),
    class_id: int | None = Query(default=None),
    subject_id: int | None = Query(default=None),
    student_id: int | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="desc"),
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: ChatHistoryService = Depends(get_chat_history_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_teacher_chat_history(
            current_user,
            scope=scope,
            page=page,
            page_size=page_size,
            class_id=class_id,
            subject_id=subject_id,
            student_id=student_id,
            start_date=start_date,
            end_date=end_date,
            search=search,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )


@router.get(
    "/student/chat-history",
    response_model=SuccessResponse,
)
async def list_student_chat_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    subject_id: int | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="desc"),
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: ChatHistoryService = Depends(get_chat_history_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_student_chat_history(
            current_user,
            page=page,
            page_size=page_size,
            subject_id=subject_id,
            start_date=start_date,
            end_date=end_date,
            search=search,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )
