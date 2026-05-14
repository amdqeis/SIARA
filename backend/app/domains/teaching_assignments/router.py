from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.teaching_assignments.schemas import (
    TeachingAssignmentCreate,
    TeachingAssignmentUpdate,
)

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("/admin/teaching-assignments", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_teaching_assignments() -> None:
    not_implemented("FR-ASSIGN-001")


@router.post("/admin/teaching-assignments", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_teaching_assignment(payload: TeachingAssignmentCreate) -> None:
    not_implemented("FR-ASSIGN-002")


@router.put("/admin/teaching-assignments/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def update_teaching_assignment(id: UUID, payload: TeachingAssignmentUpdate) -> None:
    not_implemented("FR-ASSIGN-003")


@router.delete("/admin/teaching-assignments/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def delete_teaching_assignment(id: UUID) -> None:
    not_implemented("FR-ASSIGN-004")


@router.get("/teacher/teaching-assignments", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_my_teaching_assignments() -> None:
    not_implemented("FR-ASSIGN-006")
