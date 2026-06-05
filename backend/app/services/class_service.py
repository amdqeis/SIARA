"""
Class Service - School class dan subject management
"""
from __future__ import annotations

from typing import Any

from sqlalchemy import asc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import ForbiddenError, NotFoundError
from app.core.rbac import CurrentUser
from app.models.classes import SchoolClass
from app.models.subjects import ClassSubject, Subject
from app.models.teachers import Teacher
from app.services.base_service import BaseService, row_to_dict


class ClassService(BaseService):
    """Service untuk School class management"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def _require_class(self, class_id: int) -> SchoolClass:
        """Get class atau raise NotFoundError"""
        school_class = await self.session.get(SchoolClass, class_id)
        if school_class is None or school_class.deleted_at is not None:
            raise NotFoundError("Kelas tidak ditemukan.")
        return school_class

    async def _ensure_subject_available(
        self, class_id: int, subject_id: int
    ) -> None:
        """Ensure subject tersedia untuk class"""
        exists = await self.session.scalar(
            select(ClassSubject.id).where(
                ClassSubject.class_id == class_id,
                ClassSubject.subject_id == subject_id,
                ClassSubject.deleted_at.is_(None),
            )
        )
        if exists is None:
            raise ForbiddenError("Mata pelajaran tidak tersedia untuk kelas siswa.")

    async def list_admin_classes(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
    ) -> dict[str, Any]:
        """List classes for admin with display relations."""
        stmt = (
            select(SchoolClass)
            .where(SchoolClass.deleted_at.is_(None))
            .options(
                selectinload(SchoolClass.homeroom_teacher).selectinload(Teacher.user),
                selectinload(SchoolClass.class_subjects),
            )
            .order_by(asc(SchoolClass.grade_level), asc(SchoolClass.name), asc(SchoolClass.id))
        )
        total = await self.session.scalar(
            select(func.count()).select_from(SchoolClass).where(SchoolClass.deleted_at.is_(None))
        ) or 0
        rows = (
            await self.session.scalars(
                stmt.offset((page - 1) * page_size).limit(page_size)
            )
        ).all()
        return {
            "items": [self._serialize_admin_class(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def list_student_subjects(self, current_user: CurrentUser) -> list[dict[str, Any]]:
        """List subjects untuk siswa berdasarkan kelasnya"""
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        student = await user_service._student_for_user(current_user.id)

        rows = (
            await self.session.scalars(
                select(Subject)
                .join(ClassSubject, ClassSubject.subject_id == Subject.id)
                .where(ClassSubject.class_id == student.class_id)
                .order_by(asc(Subject.name))
            )
        ).all()
        return [row_to_dict(row) for row in rows]

    async def list_students(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        class_id: int | None = None,
        sort_by: str | None = None,
    ) -> dict[str, Any]:
        """List students for class routes."""
        from app.services.student_service import StudentService

        student_service = StudentService(self.session)
        return await student_service.list_students(
            page=page,
            page_size=page_size,
            class_id=class_id,
            sort_by=sort_by,
        )

    async def create_class_subject(
        self,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Create atau restore class-subject link"""
        from app.services.subject_service import SubjectService

        subject_service = SubjectService(self.session)
        await self._require_class(values["class_id"])
        await subject_service._require_subject(values["subject_id"])

        existing = await self.session.scalar(
            select(ClassSubject).where(
                ClassSubject.class_id == values["class_id"],
                ClassSubject.subject_id == values["subject_id"],
            )
        )
        if existing is None:
            class_subject = ClassSubject(**values)
            self.session.add(class_subject)
            await self._commit()
            await self.session.refresh(class_subject)
            data = row_to_dict(class_subject)
        else:
            existing.deleted_at = None
            await self._commit()
            await self.session.refresh(existing)
            data = row_to_dict(existing)

        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="ASSIGN_CLASS_SUBJECT",
            target_type="class_subjects",
            target_id=data["id"],
        )
        return data

    async def assign_subject_classes(
        self,
        *,
        subject_id: int,
        class_ids: list[int],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Sync class assignments untuk subject"""
        from datetime import UTC, datetime

        from app.services.subject_service import SubjectService

        subject_service = SubjectService(self.session)
        await subject_service._require_subject(subject_id)

        normalized_class_ids = sorted({int(class_id) for class_id in class_ids})
        if normalized_class_ids:
            existing_classes = (
                await self.session.scalars(
                    select(SchoolClass).where(
                        SchoolClass.id.in_(normalized_class_ids),
                        SchoolClass.deleted_at.is_(None),
                    )
                )
            ).all()
            if len(existing_classes) != len(normalized_class_ids):
                raise NotFoundError("Sebagian kelas tidak ditemukan.")

        assignment_rows = (
            await self.session.scalars(
                select(ClassSubject).where(ClassSubject.subject_id == subject_id)
            )
        ).all()

        now = datetime.now(UTC)
        active_rows = {
            row.class_id: row for row in assignment_rows if row.deleted_at is None
        }
        archived_rows = {
            row.class_id: row for row in assignment_rows if row.deleted_at is not None
        }
        next_ids = set(normalized_class_ids)
        current_ids = set(active_rows)

        added_count = 0
        removed_count = 0

        for class_id in sorted(current_ids - next_ids):
            active_rows[class_id].deleted_at = now
            removed_count += 1

        for class_id in sorted(next_ids - current_ids):
            archived = archived_rows.get(class_id)
            if archived is not None:
                archived.deleted_at = None
            else:
                self.session.add(
                    ClassSubject(class_id=class_id, subject_id=subject_id)
                )
            added_count += 1

        await self._commit()
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="SYNC_SUBJECT_CLASSES",
            target_type="subjects",
            target_id=subject_id,
            description=(
                f"Sinkron relasi kelas-mapel untuk subject={subject_id}: "
                f"+{added_count} -{removed_count}"
            ),
        )

        return {
            "subject_id": subject_id,
            "assigned_count": len(normalized_class_ids),
            "added_count": added_count,
            "removed_count": removed_count,
            "class_ids": normalized_class_ids,
        }

    @staticmethod
    def _serialize_admin_class(row: SchoolClass) -> dict[str, Any]:
        data = row_to_dict(row)
        teacher = row.homeroom_teacher
        teacher_user = teacher.user if teacher is not None else None
        if teacher is not None:
            data["homeroom_teacher"] = {
                "id": teacher.id,
                "user_id": teacher.user_id,
                "name": getattr(teacher_user, "name", None),
                "nip": teacher.nip,
            }
            data["homeroom_teacher_name"] = getattr(teacher_user, "name", None)
        else:
            data["homeroom_teacher"] = None
            data["homeroom_teacher_name"] = None

        active_subject_ids = sorted(
            link.subject_id
            for link in row.class_subjects
            if link.deleted_at is None
        )
        data["assigned_subject_ids"] = active_subject_ids
        data["subject_count"] = len(active_subject_ids)
        return data
