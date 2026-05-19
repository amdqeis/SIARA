from __future__ import annotations

from fastapi import APIRouter, Depends

from app.common.responses import SuccessResponse
from app.core.rbac import get_current_user

router = APIRouter()


@router.get("/notifications", response_model=SuccessResponse)
async def list_notifications(current_user=Depends(get_current_user)) -> SuccessResponse:
    return SuccessResponse(data={"items": [], "user_id": current_user.id})
