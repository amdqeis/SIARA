"""
User Service - CRUD operations dan helper methods untuk User management
"""
from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.core.rbac import CurrentUser
from app.core.security import hash_password
from app.models.students import Student
from app.models.teachers import Teacher
from app.models.users import User
from app.services.base_service import BaseService, row_to_dict


class UserService(BaseService):
    """Service untuk User management - CRUD operations dan utilities"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def list_rows(self, model: type) -> list[dict[str, Any]]:
        """List semua rows dari model dengan soft delete check"""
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
        """List rows dengan pagination, search, filter, dan sorting"""
        from sqlalchemy import func, or_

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
        rows = (
            await self.session.scalars(
                stmt.offset((page - 1) * page_size).limit(page_size)
            )
        ).all()

        return {
            "items": [row_to_dict(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def get_row(self, model: type, row_id: int) -> dict[str, Any]:
        """Get single row by id"""
        row = await self.session.get(model, row_id)
        if row is None or (hasattr(row, "deleted_at") and row.deleted_at is not None):
            raise NotFoundError("Data tidak ditemukan.")
        return row_to_dict(row)

    async def create_row(self, model: type, values: dict[str, Any]) -> dict[str, Any]:
        """Create new row"""
        row = model(**values)
        self.session.add(row)
        await self._commit()
        await self.session.refresh(row)
        return row_to_dict(row)

    async def update_row(
        self, model: type, row_id: int, values: dict[str, Any]
    ) -> dict[str, Any]:
        """Update existing row"""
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
        """Delete row (soft delete atau hard delete tergantung model)"""
        from datetime import UTC, datetime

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

    async def create_user(
        self, values: dict[str, Any], actor: CurrentUser | None = None
    ) -> dict[str, Any]:
        """Create admin user"""
        from app.core.constants import UserRole

        values = values.copy()
        if values.get("role") != UserRole.ADMIN:
            raise NotFoundError(
                "Gunakan endpoint teacher/student agar role dan profil tetap sinkron."
            )
        password = values.pop("password")
        values["email"] = values["email"].lower()
        values["password_hash"] = hash_password(password)
        data = await self.create_row(User, values)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="CREATE_USER",
            target_type="users",
            target_id=data["id"],
            description=f"Membuat user {data['email']}",
        )
        return data

    async def update_user(
        self,
        row_id: int,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Update user"""
        from app.core.constants import UserRole

        values = values.copy()
        if values.get("email") is not None:
            values["email"] = values["email"].lower()
        if values.get("role") is not None and values["role"] != UserRole.ADMIN:
            raise NotFoundError(
                "Perubahan role ke teacher/student harus melalui profil terkait."
            )
        if values.get("password") is not None:
            values["password_hash"] = hash_password(values.pop("password"))
        else:
            values.pop("password", None)
        data = await self.update_row(User, row_id, values)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="UPDATE_USER",
            target_type="users",
            target_id=row_id,
        )
        return data

    async def delete_user(
        self, row_id: int, actor: CurrentUser | None = None
    ) -> dict[str, Any]:
        """Delete user"""
        data = await self.delete_row(User, row_id)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="DELETE_USER",
            target_type="users",
            target_id=row_id,
        )
        return data

    async def _student_for_user(self, user_id: int) -> Student:
        """Get student dari user_id dengan validation"""
        student = await self.session.scalar(
            select(Student)
            .join(User, Student.user_id == User.id)
            .where(
                Student.user_id == user_id,
                Student.deleted_at.is_(None),
                User.is_active.is_(True),
            )
        )
        if student is None:
            raise ForbiddenError("User bukan siswa aktif.")
        return student

    async def _teacher_for_user(self, user_id: int) -> Teacher:
        """Get teacher dari user_id dengan validation"""
        teacher = await self.session.scalar(
            select(Teacher)
            .join(User, Teacher.user_id == User.id)
            .where(
                Teacher.user_id == user_id,
                Teacher.deleted_at.is_(None),
                User.is_active.is_(True),
            )
        )
        if teacher is None:
            raise ForbiddenError("User bukan guru aktif.")
        return teacher
