from __future__ import annotations

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_audit_logs() -> None:
    not_implemented("FR-AUDIT-004")
