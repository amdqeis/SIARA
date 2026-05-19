from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.routes.deps import get_mvp_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import require_roles
from app.models.audit_logs import AuditLog
from app.services.mvp import MvpService

router = APIRouter(dependencies=[Depends(require_roles(UserRole.ADMIN))])


@router.get("", response_model=SuccessResponse)
async def list_audit_logs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user_id: UUID | None = Query(default=None),
    action: str | None = Query(default=None),
    target_type: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    sort_by: str | None = Query(default=None),
    sort_direction: str = Query(default="desc"),
    service: MvpService = Depends(get_mvp_service),
) -> SuccessResponse:
    filters = []
    if user_id is not None:
        filters.append(AuditLog.user_id == user_id)
    if action is not None:
        filters.append(AuditLog.action.ilike(f"%{action}%"))
    if target_type is not None:
        filters.append(AuditLog.target_type == target_type)
    if start_date is not None:
        filters.append(AuditLog.created_at >= start_date)
    if end_date is not None:
        from datetime import UTC, datetime

        end_dt = datetime.combine(end_date, datetime.max.time(), tzinfo=UTC)
        filters.append(AuditLog.created_at < end_dt)
    return SuccessResponse(
        data=await service.list_rows_paginated(
            AuditLog,
            page=page,
            page_size=page_size,
            filters=filters or None,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )
    )
