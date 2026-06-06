"""
Subject Service - Subject dan academic year management
"""
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import and_, asc, desc, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    BadRequestError,
    ConflictError,
    NotFoundError,
)
from app.core.rbac import CurrentUser
from app.models.academic_years import AcademicYear
from app.models.chat import ChatSession
from app.models.classes import SchoolClass
from app.models.modules import LearningModule
from app.models.subjects import ClassSubject, Subject
from app.models.teaching_assignments import TeachingAssignment
from app.services.base_service import BaseService, row_to_dict


class SubjectService(BaseService):
    """Service untuk Subject management"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def _require_subject(self, subject_id: int) -> Subject:
        """Get subject atau raise NotFoundError"""
        subject = await self.session.get(Subject, subject_id)
        if subject is None or subject.deleted_at is not None:
            raise NotFoundError("Mata pelajaran tidak ditemukan.")
        return subject

    async def list_admin_subjects(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        sort_by: str | None = None,
        sort_direction: str = "asc",
    ) -> dict[str, Any]:
        """List subjects dengan assigned class count"""
        assigned_class_count = func.count(SchoolClass.id).label(
            "assigned_class_count"
        )
        stmt = (
            select(Subject, assigned_class_count)
            .outerjoin(
                ClassSubject,
                and_(
                    ClassSubject.subject_id == Subject.id,
                    ClassSubject.deleted_at.is_(None),
                ),
            )
            .outerjoin(
                SchoolClass,
                and_(
                    ClassSubject.class_id == SchoolClass.id,
                    SchoolClass.deleted_at.is_(None),
                ),
            )
            .where(Subject.deleted_at.is_(None))
            .group_by(Subject.id)
        )
        count_stmt = select(func.count(Subject.id)).where(Subject.deleted_at.is_(None))

        if search:
            term = f"%{search}%"
            clause = or_(Subject.name.ilike(term), Subject.code.ilike(term))
            stmt = stmt.where(clause)
            count_stmt = count_stmt.where(clause)

        order_func = desc if sort_direction.lower() == "desc" else asc
        sort_map = {
            "id": Subject.id,
            "name": Subject.name,
            "code": Subject.code,
            "assigned_class_count": assigned_class_count,
        }
        order_target = sort_map.get(sort_by or "", Subject.created_at)
        stmt = stmt.order_by(order_func(order_target), asc(Subject.id))

        total = await self.session.scalar(count_stmt) or 0
        rows = (
            await self.session.execute(
                stmt.offset((page - 1) * page_size).limit(page_size)
            )
        ).all()
        items = [
            self._serialize_subject_row(subject, assigned_class_count=count)
            for subject, count in rows
        ]
        return {"items": items, "total": total, "page": page, "page_size": page_size}

    async def get_admin_subject_detail(self, subject_id: int) -> dict[str, Any]:
        """Get subject detail dengan assigned classes"""

        subject = await self._require_subject(subject_id)
        assigned_rows = (
            await self.session.execute(
                select(ClassSubject.class_id, SchoolClass.name, SchoolClass.grade_level)
                .join(SchoolClass, ClassSubject.class_id == SchoolClass.id)
                .where(
                    ClassSubject.subject_id == subject_id,
                    ClassSubject.deleted_at.is_(None),
                    SchoolClass.deleted_at.is_(None),
                )
                .order_by(asc(SchoolClass.grade_level), asc(SchoolClass.name), asc(SchoolClass.id))
            )
        ).all()

        return {
            **self._serialize_subject_row(
                subject, assigned_class_count=len(assigned_rows)
            ),
            "assigned_class_ids": [row.class_id for row in assigned_rows],
            "assigned_classes": [
                {
                    "id": row.class_id,
                    "name": row.name,
                    "grade_level": row.grade_level,
                }
                for row in assigned_rows
            ],
        }

    async def create_subject(
        self,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Create subject"""
        normalized = self._normalize_subject_values(values)
        await self._assert_subject_uniqueness(
            name=normalized["name"],
            code=normalized.get("code"),
        )
        subject = Subject(**normalized)
        self.session.add(subject)
        await self._commit()
        await self.session.refresh(subject)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="CREATE_SUBJECT",
            target_type="subjects",
            target_id=subject.id,
            description=f"Membuat mata pelajaran {subject.name}",
        )
        return self._serialize_subject_row(subject, assigned_class_count=0)

    async def update_subject(
        self,
        subject_id: int,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Update subject"""
        subject = await self._require_subject(subject_id)
        normalized = self._normalize_subject_values(values, partial=True)
        await self._assert_subject_uniqueness(
            name=normalized.get("name"),
            code=normalized.get("code"),
            exclude_subject_id=subject_id,
        )
        for key, value in normalized.items():
            setattr(subject, key, value)
        await self._commit()
        await self.session.refresh(subject)
        detail = await self.get_admin_subject_detail(subject_id)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="UPDATE_SUBJECT",
            target_type="subjects",
            target_id=subject_id,
        )
        return detail

    async def delete_subject(
        self,
        subject_id: int,
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Delete subject dan detach dari classes"""
        subject = await self._require_subject(subject_id)
        await self._assert_subject_not_in_use(subject_id)
        active_links = (
            await self.session.scalars(
                select(ClassSubject).where(
                    ClassSubject.subject_id == subject_id,
                    ClassSubject.deleted_at.is_(None),
                )
            )
        ).all()
        now = datetime.now(UTC)
        for row in active_links:
            row.deleted_at = now
        subject.deleted_at = now
        await self._commit()
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="DELETE_SUBJECT",
            target_type="subjects",
            target_id=subject_id,
            description=f"Menghapus mata pelajaran {subject.name}",
        )
        return {
            "deleted": True,
            "id": subject_id,
            "detached_class_count": len(active_links),
        }

    async def _assert_subject_not_in_use(self, subject_id: int) -> None:
        active_assignment = await self.session.scalar(
            select(TeachingAssignment.id).where(
                TeachingAssignment.subject_id == subject_id,
                TeachingAssignment.deleted_at.is_(None),
            )
        )
        if active_assignment is not None:
            raise ConflictError(
                "Mata pelajaran masih dipakai pada assignment guru dan tidak bisa dihapus."
            )

        active_module = await self.session.scalar(
            select(LearningModule.id).where(
                LearningModule.subject_id == subject_id,
                LearningModule.deleted_at.is_(None),
            )
        )
        if active_module is not None:
            raise ConflictError(
                "Mata pelajaran masih dipakai pada modul dan tidak bisa dihapus."
            )

        active_chat_session = await self.session.scalar(
            select(ChatSession.id).where(ChatSession.subject_id == subject_id)
        )
        if active_chat_session is not None:
            raise ConflictError(
                "Mata pelajaran masih dipakai pada histori chat dan tidak bisa dihapus."
            )

    async def activate_academic_year(
        self,
        year_id: int,
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Activate academic year"""
        year = await self.session.get(AcademicYear, year_id)
        if year is None:
            raise NotFoundError("Tahun ajaran tidak ditemukan.")
        await self.session.execute(update(AcademicYear).values(is_active=False))
        year.is_active = True
        await self._commit()
        await self.session.refresh(year)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="ACTIVATE_ACADEMIC_YEAR",
            target_type="academic_years",
            target_id=year_id,
            description=f"Mengaktifkan tahun ajaran {year.name}",
        )
        return row_to_dict(year)

    def _normalize_subject_values(
        self, values: dict[str, Any], *, partial: bool = False
    ) -> dict[str, Any]:
        """Normalize subject values"""
        normalized: dict[str, Any] = {}
        if not partial or "name" in values:
            name = str(values.get("name") or "").strip()
            if not name:
                raise BadRequestError("Nama mata pelajaran wajib diisi.")
            normalized["name"] = name
        if "code" in values or not partial:
            raw_code = values.get("code")
            code = (
                str(raw_code).strip().upper()
                if raw_code is not None and str(raw_code).strip()
                else None
            )
            normalized["code"] = code
        if "description" in values:
            normalized["description"] = values.get("description")
        return normalized

    async def _assert_subject_uniqueness(
        self,
        *,
        name: str | None,
        code: str | None,
        exclude_subject_id: int | None = None,
    ) -> None:
        """Assert subject name dan code uniqueness"""
        if name is not None:
            filters = [Subject.name == name, Subject.deleted_at.is_(None)]
            if exclude_subject_id is not None:
                filters.append(Subject.id != exclude_subject_id)
            existing_name = await self.session.scalar(
                select(Subject.id).where(*filters)
            )
            if existing_name is not None:
                raise ConflictError("Nama mata pelajaran sudah digunakan.")

        if code is not None:
            filters = [
                Subject.code == code,
                Subject.deleted_at.is_(None),
            ]
            if exclude_subject_id is not None:
                filters.append(Subject.id != exclude_subject_id)
            existing_code = await self.session.scalar(
                select(Subject.id).where(*filters)
            )
            if existing_code is not None:
                raise ConflictError("Kode mata pelajaran sudah digunakan.")

    def _serialize_subject_row(
        self, subject: Subject, *, assigned_class_count: int
    ) -> dict[str, Any]:
        """Serialize subject model"""
        data = row_to_dict(subject)
        data["assigned_class_count"] = assigned_class_count
        return data
