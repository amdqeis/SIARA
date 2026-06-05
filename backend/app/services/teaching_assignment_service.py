"""
Teaching Assignment Service - Teacher subject assignment management
"""
from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.core.rbac import CurrentUser
from app.models.teachers import Teacher
from app.models.teaching_assignments import TeachingAssignment
from app.models.users import User
from app.services.base_service import BaseService, row_to_dict


class TeachingAssignmentService(BaseService):
    """Service untuk Teaching Assignment management"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def create_teaching_assignment(
        self,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Create teaching assignment"""
        await self._validate_teaching_assignment_scope(
            values["teacher_id"],
            values["class_id"],
            values["subject_id"],
            values.get("academic_year_id"),
        )
        assignment = TeachingAssignment(**values)
        self.session.add(assignment)
        await self._commit()
        await self.session.refresh(assignment)
        data = row_to_dict(assignment)

        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="CREATE_TEACHING_ASSIGNMENT",
            target_type="teaching_assignments",
            target_id=data["id"],
        )
        return data

    async def update_teaching_assignment(
        self,
        assignment_id: int,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Update teaching assignment"""
        assignment = await self.session.get(TeachingAssignment, assignment_id)
        if assignment is None:
            raise NotFoundError("Assignment tidak ditemukan.")

        next_values = {
            "teacher_id": values.get("teacher_id") or assignment.teacher_id,
            "class_id": values.get("class_id") or assignment.class_id,
            "subject_id": values.get("subject_id") or assignment.subject_id,
            "academic_year_id": values.get("academic_year_id")
            or assignment.academic_year_id,
        }
        await self._validate_teaching_assignment_scope(
            next_values["teacher_id"],
            next_values["class_id"],
            next_values["subject_id"],
            next_values["academic_year_id"],
            assignment_id=assignment_id,
        )

        for key, value in values.items():
            if value is not None:
                setattr(assignment, key, value)

        await self._commit()
        await self.session.refresh(assignment)
        data = row_to_dict(assignment)

        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="UPDATE_TEACHING_ASSIGNMENT",
            target_type="teaching_assignments",
            target_id=assignment_id,
        )
        return data

    async def delete_teaching_assignment(
        self,
        assignment_id: int,
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Delete teaching assignment"""
        assignment = await self.session.get(TeachingAssignment, assignment_id)
        if assignment is None:
            raise NotFoundError("Assignment tidak ditemukan.")

        await self.session.delete(assignment)
        await self._commit()

        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="DELETE_TEACHING_ASSIGNMENT",
            target_type="teaching_assignments",
            target_id=assignment_id,
        )
        return {"deleted": True, "id": assignment_id}

    async def _validate_teaching_assignment_scope(
        self,
        teacher_id: int,
        class_id: int,
        subject_id: int,
        academic_year_id: int | None = None,
        assignment_id: int | None = None,
    ) -> None:
        """Validate teaching assignment scope"""
        from app.services.class_service import ClassService

        class_service = ClassService(self.session)
        await class_service._ensure_subject_available(class_id, subject_id)

        teacher = await self.session.scalar(
            select(Teacher)
            .join(User, Teacher.user_id == User.id)
            .where(
                Teacher.id == teacher_id,
                Teacher.deleted_at.is_(None),
                User.is_active.is_(True),
            )
        )
        if teacher is None:
            raise NotFoundError("Guru tidak ditemukan.")

        if academic_year_id is not None:
            duplicate_filters = [
                TeachingAssignment.teacher_id == teacher_id,
                TeachingAssignment.class_id == class_id,
                TeachingAssignment.subject_id == subject_id,
                TeachingAssignment.academic_year_id == academic_year_id,
                TeachingAssignment.deleted_at.is_(None),
            ]
            if assignment_id is not None:
                duplicate_filters.append(TeachingAssignment.id != assignment_id)

            duplicate = await self.session.scalar(
                select(TeachingAssignment.id).where(*duplicate_filters)
            )
            if duplicate is not None:
                raise ConflictError(
                    "Assignment guru sudah ada untuk kelas, mapel, dan tahun ajaran ini."
                )
