"""
Shared Delete Service - Helper methods untuk delete operations yang shared antara services
"""
from __future__ import annotations

from sqlalchemy import delete, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_logs import AuditLog
from app.models.class_migrations import ClassMigration
from app.models.exports import ExportLog
from app.models.moderation_violations import ModerationViolation
from app.models.revoked_tokens import RevokedToken
from app.services.base_service import BaseService


class SharedDeleteService(BaseService):
    """Service untuk shared delete operations"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def _delete_school_user_references(self, user_id: int) -> None:
        """Delete atau nullify semua reference ke user yang dihapus"""
        await self.session.execute(
            update(AuditLog)
            .where(AuditLog.user_id == user_id)
            .values(user_id=None)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            update(ModerationViolation)
            .where(ModerationViolation.user_id == user_id)
            .values(user_id=None)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(ClassMigration)
            .where(ClassMigration.migrated_by_admin_id == user_id)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(ExportLog)
            .where(ExportLog.user_id == user_id)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(RevokedToken)
            .where(RevokedToken.user_id == user_id)
            .execution_options(synchronize_session=False)
        )
