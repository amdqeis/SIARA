from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_audit_log_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import require_roles
from app.services.audit_log_service import AuditLogService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("", response_model=SuccessResponse)
async def list_audit_logs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user_id: int | None = Query(default=None),
    role: UserRole | None = Query(default=None),
    action: str | None = Query(default=None),
    target_type: str | None = Query(default=None),
    target_id: int | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="desc"),
    service: AuditLogService = Depends(get_audit_log_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.list_audit_logs(
            page=page,
            page_size=page_size,
            user_id=user_id,
            role=role,
            action=action,
            target_type=target_type,
            target_id=target_id,
            start_date=start_date,
            end_date=end_date,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )
