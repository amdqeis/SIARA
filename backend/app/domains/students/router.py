from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.students.schemas import StudentCreate, StudentImportRequest, StudentUpdate

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_students() -> None:
    not_implemented("FR-STUDENT-001")


@router.post("", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_student(payload: StudentCreate) -> None:
    not_implemented("FR-STUDENT-002")


@router.post("/import", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def import_students(payload: StudentImportRequest) -> None:
    not_implemented("FR-STUDENT-006")


@router.get("/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def get_student(id: UUID) -> None:
    not_implemented("FR-STUDENT-008")


@router.put("/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def update_student(id: UUID, payload: StudentUpdate) -> None:
    not_implemented("FR-STUDENT-003")


@router.delete("/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def delete_student(id: UUID) -> None:
    not_implemented("FR-STUDENT-005")
