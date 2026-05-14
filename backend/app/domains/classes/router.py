from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.classes.schemas import ClassCreate, ClassMigrationRequest, ClassUpdate

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_classes() -> None:
    not_implemented("FR-CLASS-001")


@router.post("", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_class(payload: ClassCreate) -> None:
    not_implemented("FR-CLASS-002")


@router.put("/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def update_class(id: UUID, payload: ClassUpdate) -> None:
    not_implemented("FR-CLASS-003")


@router.delete("/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def delete_class(id: UUID) -> None:
    not_implemented("FR-CLASS-004")


@router.get("/{id}/students", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_class_students(id: UUID) -> None:
    not_implemented("FR-CLASS-006")


@router.post("/migrate", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def migrate_class(payload: ClassMigrationRequest) -> None:
    not_implemented("FR-MIGRATION-008")
