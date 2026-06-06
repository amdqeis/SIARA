from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.constants import UserRole
from app.models.audit_logs import AuditLog
from app.models.users import User
from app.services.base_service import BaseService, row_to_dict


class AuditLogService(BaseService):
    """Service untuk audit log"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def list_audit_logs(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        user_id: int | None = None,
        role: UserRole | None = None,
        action: str | None = None,
        target_type: str | None = None,
        target_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        """List audit logs dengan filtering dan pagination"""
        stmt = (
            select(AuditLog)
            .join(User, AuditLog.user_id == User.id, isouter=True)
            .options(selectinload(AuditLog.user))
            .order_by(desc(AuditLog.created_at))
        )
        count_stmt = select(func.count()).select_from(AuditLog).join(User, AuditLog.user_id == User.id, isouter=True)
        filters = []
        if user_id is not None:
            filters.append(AuditLog.user_id == user_id)
        if role is not None:
            filters.append(User.role == role)
        if action:
            filters.append(AuditLog.action.ilike(f"%{action}%"))
        if target_type:
            filters.append(AuditLog.target_type == target_type)
        if target_id is not None:
            filters.append(AuditLog.target_id == target_id)
        if start_date is not None:
            filters.append(AuditLog.created_at >= start_date)
        if end_date is not None:
            filters.append(AuditLog.created_at < datetime.combine(end_date, datetime.max.time(), tzinfo=UTC))
        
        if filters:
            stmt = stmt.where(*filters)
            count_stmt = count_stmt.where(*filters)
        
        stmt = self._apply_sorting(stmt, AuditLog, sort_by, sort_direction)
        total = await self.session.scalar(count_stmt) or 0
        rows = (await self.session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()
        return {
            "items": [self._serialize_audit_log(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    @staticmethod
    def _serialize_audit_log(row: AuditLog) -> dict[str, Any]:
        data = row_to_dict(row)
        data["user_name"] = getattr(row.user, "name", None)
        data["user_email"] = getattr(row.user, "email", None)
        data["user_role"] = getattr(row.user, "role", None)
        return data
