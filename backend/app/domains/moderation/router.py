from __future__ import annotations

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.moderation.schemas import ModerationCheckRequest

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.post("/moderation/check", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def check_moderation(payload: ModerationCheckRequest) -> None:
    not_implemented("FR-MOD-001")


@router.get("/admin/moderation/violations", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_moderation_violations() -> None:
    not_implemented("FR-MOD-005")
