from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.services.mvp import MvpService

router = APIRouter()


@router.get(
    "/admin/chat-history",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_admin_chat_history(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    student_id: UUID | None = Query(default=None),
    class_id: UUID | None = Query(default=None),
    subject_id: UUID | None = Query(default=None),
    teacher_id: UUID | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="desc"),
    service: MvpService = Depends(get_mvp_service),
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
    class_id: UUID | None = Query(default=None),
    subject_id: UUID | None = Query(default=None),
    student_id: UUID | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="desc"),
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_teacher_chat_history(
            current_user,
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
    subject_id: UUID | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="desc"),
    current_user: CurrentUser = Depends(require_roles(UserRole.STUDENT)),
    service: MvpService = Depends(get_mvp_service),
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
