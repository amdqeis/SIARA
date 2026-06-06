"""
Base Service - Helper methods dan utilities yang digunakan oleh semua services
"""
from __future__ import annotations

import logging
from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import asc, desc
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import ConflictError
from app.integrations.storage.client import LocalStorageClient
from app.models.audit_logs import AuditLog

logger = logging.getLogger(__name__)


def row_to_dict(row: object) -> dict[str, Any]:
    """Convert SQLAlchemy model row to dictionary"""
    return {column.name: getattr(row, column.name) for column in row.__table__.columns}


class BaseService:
    """Base service dengan utility methods yang digunakan oleh semua services"""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.settings = get_settings()
        self.storage = LocalStorageClient()

    async def list_rows(self, model: type) -> list[dict[str, Any]]:
        from sqlalchemy import select
        stmt = select(model)
        if hasattr(model, "deleted_at"):
            stmt = stmt.where(model.deleted_at.is_(None))
        rows = (await self.session.scalars(stmt)).all()
        return [row_to_dict(row) for row in rows]

    async def list_rows_paginated(
        self,
        model: type,
        *,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        search_columns: list | None = None,
        filters: list | None = None,
        sort_by: str | None = None,
        sort_direction: str = "asc",
    ) -> dict[str, Any]:
        from sqlalchemy import func, or_, select
        stmt = select(model)
        count_stmt = select(func.count()).select_from(model)
        if hasattr(model, "deleted_at"):
            stmt = stmt.where(model.deleted_at.is_(None))
            count_stmt = count_stmt.where(model.deleted_at.is_(None))
        if filters:
            stmt = stmt.where(*filters)
            count_stmt = count_stmt.where(*filters)
        if search and search_columns:
            search_term = f"%{search}%"
            clauses = [column.ilike(search_term) for column in search_columns]
            stmt = stmt.where(or_(*clauses))
            count_stmt = count_stmt.where(or_(*clauses))
        total = await self.session.scalar(count_stmt) or 0
        stmt = self._apply_sorting(stmt, model, sort_by, sort_direction)
        rows = (await self.session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()
        return {"items": [row_to_dict(row) for row in rows], "total": total, "page": page, "page_size": page_size}

    async def get_row(self, model: type, row_id: int) -> dict[str, Any]:
        from app.core.exceptions import NotFoundError
        row = await self.session.get(model, row_id)
        if row is None or (hasattr(row, "deleted_at") and row.deleted_at is not None):
            raise NotFoundError("Data tidak ditemukan.")
        return row_to_dict(row)

    async def create_row(self, model: type, values: dict[str, Any]) -> dict[str, Any]:
        row = model(**values)
        self.session.add(row)
        await self._commit()
        await self.session.refresh(row)
        return row_to_dict(row)

    async def update_row(self, model: type, row_id: int, values: dict[str, Any]) -> dict[str, Any]:
        from app.core.exceptions import NotFoundError
        row = await self.session.get(model, row_id)
        if row is None or (hasattr(row, "deleted_at") and row.deleted_at is not None):
            raise NotFoundError("Data tidak ditemukan.")
        for key, value in values.items():
            if value is not None:
                setattr(row, key, value)
        await self._commit()
        await self.session.refresh(row)
        return row_to_dict(row)

    async def delete_row(self, model: type, row_id: int) -> dict[str, Any]:
        from app.core.exceptions import NotFoundError
        from app.models.users import User
        row = await self.session.get(model, row_id)
        if row is None or (hasattr(row, "deleted_at") and row.deleted_at is not None):
            raise NotFoundError("Data tidak ditemukan.")
        if isinstance(row, User):
            row.is_active = False
        elif hasattr(row, "deleted_at"):
            row.deleted_at = datetime.now(UTC)
        else:
            await self.session.delete(row)
        await self._commit()
        return {"deleted": True, "id": row_id}

    async def _commit(self) -> None:
        """Commit transaction dengan handling IntegrityError"""
        try:
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            raise ConflictError("Data konflik dengan constraint database.") from exc

    async def _write_audit_log(
        self,
        *,
        user_id: int | None,
        action: str,
        target_type: str | None = None,
        target_id: int | None = None,
        description: str | None = None,
    ) -> None:
        """Write audit log entry"""
        try:
            self.session.add(
                AuditLog(
                    user_id=user_id,
                    action=action,
                    target_type=target_type,
                    target_id=target_id,
                    description=description,
                )
            )
            await self.session.commit()
        except Exception:
            await self.session.rollback()

    @staticmethod
    def _apply_sorting(stmt, model: type, sort_by: str | None, sort_direction: str):
        """Apply sorting to statement"""
        if sort_by and hasattr(model, sort_by):
            order_func = desc if sort_direction.lower() == "desc" else asc
            return stmt.order_by(order_func(getattr(model, sort_by)))
        if hasattr(model, "created_at"):
            return stmt.order_by(desc(model.created_at))
        return stmt

    @staticmethod
    def _apply_ordering(
        stmt,
        sort_map: dict[str, Any],
        sort_by: str | None,
        sort_direction: str,
        fallback_model: type,
    ):
        """Apply ordering dengan custom sort map"""
        if sort_by and sort_by in sort_map:
            order_func = desc if sort_direction.lower() == "desc" else asc
            return stmt.order_by(order_func(sort_map[sort_by]))
        if hasattr(fallback_model, "created_at"):
            return stmt.order_by(desc(fallback_model.created_at))
        return stmt

    @staticmethod
    def _estimate_token_count(text: str) -> int:
        """Estimate token count dari text"""
        normalized = text.strip()
        if not normalized:
            return 0
        return max(1, len(normalized.split()) + len(normalized) // 12)

    @staticmethod
    def _cosine_similarity(
        query_values: list[float],
        candidate_values: list[float] | None,
    ) -> float | None:
        """Calculate cosine similarity antara dua vectors"""
        if not candidate_values or len(query_values) != len(candidate_values):
            return None
        query_norm = sum(value * value for value in query_values) ** 0.5
        candidate_norm = sum(value * value for value in candidate_values) ** 0.5
        if query_norm == 0 or candidate_norm == 0:
            return None
        dot_product = sum(
            left * right
            for left, right in zip(query_values, candidate_values, strict=False)
        )
        return dot_product / (query_norm * candidate_norm)

    @staticmethod
    def _int_or_none(value: Any) -> int | None:
        """Convert value ke int atau None"""
        if not value:
            return None
        return int(str(value))

    @staticmethod
    def _date_or_none(value: Any) -> date | None:
        """Convert value ke date atau None"""
        if not value:
            return None
        return date.fromisoformat(str(value))

    @staticmethod
    def _processing_error_message(exc: Exception) -> str:
        """Extract error message dari exception"""
        message = str(exc).strip()
        if message:
            return message[:500]
        return "Processing modul gagal."
