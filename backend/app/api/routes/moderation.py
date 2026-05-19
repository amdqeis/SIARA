from __future__ import annotations

from fastapi import APIRouter, Depends

from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import require_roles
from app.schemas.moderation import ModerationCheckRequest

router = APIRouter()

BLOCKED_TERMS = {"anjing", "bangsat", "bodoh"}


@router.post("/moderation/check", response_model=SuccessResponse)
async def check_moderation(payload: ModerationCheckRequest) -> SuccessResponse:
    normalized = payload.question.lower()
    blocked = sorted(term for term in BLOCKED_TERMS if term in normalized)
    return SuccessResponse(
        data={
            "allowed": not blocked,
            "reason": "Mengandung kata yang tidak diizinkan." if blocked else None,
        }
    )


@router.get(
    "/admin/moderation/violations",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_moderation_violations() -> SuccessResponse:
    return SuccessResponse(data=[])
