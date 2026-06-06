"""
Teaching Assignment Service - Teacher subject assignment management
"""
from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.core.rbac import CurrentUser
from app.models.classes import SchoolClass
from app.models.teachers import Teacher
from app.models.teaching_assignments import TeachingAssignment
from app.models.users import User
from app.services.base_service import BaseService, row_to_dict


class TeachingAssignmentService(BaseService):
    """Service untuk Teaching Assignment management"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def list_teaching_assignments(self) -> list[dict[str, Any]]:
        stmt = (
            select(TeachingAssignment)
            .where(TeachingAssignment.deleted_at.is_(None))
            .options(
                selectinload(TeachingAssignment.teacher).selectinload(Teacher.user),
                selectinload(TeachingAssignment.school_class),
                selectinload(TeachingAssignment.subject),
                selectinload(TeachingAssignment.academic_year),
            )
            .order_by(
                TeachingAssignment.academic_year_id.desc(),
                TeachingAssignment.class_id.asc(),
                TeachingAssignment.subject_id.asc(),
                TeachingAssignment.id.asc(),
            )
        )
        rows = (await self.session.scalars(stmt)).all()
        return [self._serialize_assignment(row) for row in rows]

    async def list_my_teaching_assignments(
        self,
        current_user: CurrentUser,
    ) -> list[dict[str, Any]]:
        from app.services.user_service import UserService

        teacher = await UserService(self.session)._teacher_for_user(current_user.id)
        stmt = (
            select(TeachingAssignment)
            .where(
                TeachingAssignment.teacher_id == teacher.id,
                TeachingAssignment.deleted_at.is_(None),
            )
            .options(
                selectinload(TeachingAssignment.teacher).selectinload(Teacher.user),
                selectinload(TeachingAssignment.school_class).selectinload(SchoolClass.students),
                selectinload(TeachingAssignment.subject),
                selectinload(TeachingAssignment.academic_year),
            )
            .order_by(
                TeachingAssignment.academic_year_id.desc(),
                TeachingAssignment.class_id.asc(),
                TeachingAssignment.subject_id.asc(),
                TeachingAssignment.id.asc(),
            )
        )
        rows = (await self.session.scalars(stmt)).all()
        assignments = []
        for row in rows:
            serialized = self._serialize_assignment(row)
            school_class = row.school_class
            serialized["is_homeroom"] = (
                school_class.homeroom_teacher_id == teacher.id
                if school_class is not None
                else False
            )
            serialized["total_students"] = (
                len(school_class.students) if school_class is not None else 0
            )
            assignments.append(serialized)
        return assignments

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

    @staticmethod
    def _serialize_assignment(row: TeachingAssignment) -> dict[str, Any]:
        teacher = row.teacher
        teacher_user = teacher.user if teacher is not None else None
        school_class = row.school_class
        subject = row.subject
        academic_year = row.academic_year
        return row_to_dict(row) | {
            "teacher": {
                "id": teacher.id,
                "user_id": teacher.user_id,
                "name": getattr(teacher_user, "name", None),
                "nip": teacher.nip,
                "is_active": getattr(teacher_user, "is_active", None),
            }
            if teacher is not None
            else None,
            "teacher_name": getattr(teacher_user, "name", None),
            "teacher_nip": getattr(teacher, "nip", None),
            "class": {
                "id": school_class.id,
                "name": school_class.name,
                "grade_level": school_class.grade_level,
            }
            if school_class is not None
            else None,
            "class_name": getattr(school_class, "name", None),
            "subject": {
                "id": subject.id,
                "name": subject.name,
                "code": subject.code,
            }
            if subject is not None
            else None,
            "subject_name": getattr(subject, "name", None),
            "subject_code": getattr(subject, "code", None),
            "academic_year": {
                "id": academic_year.id,
                "name": academic_year.name,
                "is_active": academic_year.is_active,
                "start_date": academic_year.start_date.isoformat()
                if academic_year.start_date is not None
                else None,
                "end_date": academic_year.end_date.isoformat()
                if academic_year.end_date is not None
                else None,
            }
            if academic_year is not None
            else None,
            "academic_year_name": getattr(academic_year, "name", None),
        }
