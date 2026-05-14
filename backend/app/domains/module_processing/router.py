from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.module_processing.schemas import ModuleProcessRequest

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.post("/admin/modules/{id}/process", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def process_module(id: UUID, payload: ModuleProcessRequest) -> None:
    not_implemented("FR-VECTOR-001")


@router.get("/admin/modules/{id}/chunks", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_module_chunks(id: UUID) -> None:
    not_implemented("FR-VECTOR-003")
