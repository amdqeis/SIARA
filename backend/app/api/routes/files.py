from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("/files/modules/{id}/download", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def download_module_file(id: UUID) -> None:
    not_implemented("FR-FILE-005")
