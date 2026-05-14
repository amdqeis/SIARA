from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.modules.schemas import ModuleCreate, ModuleReviewRequest, ModuleUpdate

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("/teacher/modules", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_teacher_modules() -> None:
    not_implemented("FR-MODULE-001")


@router.post("/teacher/modules", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_teacher_module(payload: ModuleCreate) -> None:
    not_implemented("FR-MODULE-002")


@router.get("/teacher/modules/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def get_teacher_module(id: UUID) -> None:
    not_implemented("FR-MODULE-001")


@router.put("/teacher/modules/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def update_teacher_module(id: UUID, payload: ModuleUpdate) -> None:
    not_implemented("FR-MODULE-006")


@router.delete("/teacher/modules/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def delete_teacher_module(id: UUID) -> None:
    not_implemented("FR-MODULE-007")


@router.get("/admin/modules", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_admin_modules() -> None:
    not_implemented("FR-MODULE-001")


@router.patch("/admin/modules/{id}/approve", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def approve_module(id: UUID) -> None:
    not_implemented("FR-MODULE-010")


@router.patch("/admin/modules/{id}/reject", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def reject_module(id: UUID, payload: ModuleReviewRequest) -> None:
    not_implemented("FR-MODULE-010")


@router.patch("/admin/modules/{id}/archive", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def archive_module(id: UUID) -> None:
    not_implemented("FR-MODULE-008")
