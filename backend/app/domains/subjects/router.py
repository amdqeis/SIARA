from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.subjects.schemas import ClassSubjectCreate, SubjectCreate, SubjectUpdate

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("/subjects", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_subjects() -> None:
    not_implemented("FR-SUBJECT-001")


@router.post("/admin/subjects", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_subject(payload: SubjectCreate) -> None:
    not_implemented("FR-SUBJECT-002")


@router.put("/admin/subjects/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def update_subject(id: UUID, payload: SubjectUpdate) -> None:
    not_implemented("FR-SUBJECT-003")


@router.delete("/admin/subjects/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def delete_subject(id: UUID) -> None:
    not_implemented("FR-SUBJECT-004")


@router.post("/admin/class-subjects", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def assign_subject_to_class(payload: ClassSubjectCreate) -> None:
    not_implemented("FR-SUBJECT-005")
