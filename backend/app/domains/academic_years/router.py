from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.academic_years.schemas import AcademicYearCreate, AcademicYearUpdate

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_academic_years() -> None:
    not_implemented("FR-YEAR-001")


@router.post("", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_academic_year(payload: AcademicYearCreate) -> None:
    not_implemented("FR-YEAR-002")


@router.put("/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def update_academic_year(id: UUID, payload: AcademicYearUpdate) -> None:
    not_implemented("FR-YEAR-003")


@router.delete("/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def delete_academic_year(id: UUID) -> None:
    not_implemented("FR-YEAR-003")


@router.patch("/{id}/activate", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def activate_academic_year(id: UUID) -> None:
    not_implemented("FR-YEAR-004")
