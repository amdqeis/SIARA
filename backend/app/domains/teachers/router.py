from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.teachers.schemas import TeacherCreate, TeacherUpdate

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_teachers() -> None:
    not_implemented("FR-TEACHER-001")


@router.post("", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_teacher(payload: TeacherCreate) -> None:
    not_implemented("FR-TEACHER-002")


@router.get("/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def get_teacher(id: UUID) -> None:
    not_implemented("FR-TEACHER-006")


@router.put("/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def update_teacher(id: UUID, payload: TeacherUpdate) -> None:
    not_implemented("FR-TEACHER-003")


@router.delete("/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def delete_teacher(id: UUID) -> None:
    not_implemented("FR-TEACHER-005")
