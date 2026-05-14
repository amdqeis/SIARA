from __future__ import annotations

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("/admin/dashboard", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def get_admin_dashboard() -> None:
    not_implemented("FR-DASH-001")


@router.get("/teacher/dashboard", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def get_teacher_dashboard() -> None:
    not_implemented("FR-DASH-011")


@router.get("/student/dashboard", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def get_student_dashboard() -> None:
    not_implemented("FR-DASH-013")
