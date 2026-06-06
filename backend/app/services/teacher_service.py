"""
Teacher Service - Teacher management dan operations
"""
from __future__ import annotations

from typing import Any

from sqlalchemy import delete, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import NotFoundError
from app.core.rbac import CurrentUser
from app.core.security import hash_password
from app.models.classes import SchoolClass
from app.models.module_processing import ModuleChunk
from app.models.modules import LearningModule
from app.models.teachers import Teacher
from app.models.teaching_assignments import TeachingAssignment
from app.models.users import User
from app.services.base_service import BaseService, row_to_dict


class TeacherService(BaseService):
    """Service untuk Teacher management"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def list_teachers(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        sort_by: str | None = None,
        sort_direction: str = "asc",
    ) -> dict[str, Any]:
        """List teachers dengan pagination dan search"""
        stmt = (
            select(Teacher)
            .join(User, Teacher.user_id == User.id)
            .where(Teacher.deleted_at.is_(None))
            .options(selectinload(Teacher.user))
        )
        count_stmt = (
            select(func.count())
            .select_from(Teacher)
            .join(User, Teacher.user_id == User.id)
            .where(Teacher.deleted_at.is_(None))
        )

        if search:
            term = f"%{search}%"
            clause = or_(
                Teacher.nip.ilike(term), User.name.ilike(term), User.email.ilike(term)
            )
            stmt = stmt.where(clause)
            count_stmt = count_stmt.where(clause)

        teacher_sort_map = {
            "name": User.name,
            "email": User.email,
            "nip": Teacher.nip,
            "created_at": Teacher.created_at,
        }
        stmt = self._apply_ordering(
            stmt, teacher_sort_map, sort_by, sort_direction, Teacher
        )

        total = await self.session.scalar(count_stmt) or 0
        rows = (
            await self.session.scalars(
                stmt.offset((page - 1) * page_size).limit(page_size)
            )
        ).all()

        return {
            "items": [self._serialize_teacher(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def get_teacher_detail(self, teacher_id: int) -> dict[str, Any]:
        """Get teacher detail dengan relasi"""
        teacher = await self._load_teacher_detail(teacher_id=teacher_id)
        return self._serialize_teacher(teacher, include_detail=True)

    async def get_my_profile(self, current_user: CurrentUser) -> dict[str, Any]:
        """Get logged in teacher profile"""
        teacher = await self._load_teacher_detail(
            user_id=current_user.id,
            require_active_user=True,
        )
        return self._serialize_teacher(teacher, include_detail=True)

    async def create_teacher(
        self,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Create teacher"""
        from app.core.constants import UserRole

        user = User(
            name=values["name"],
            email=values["email"].lower(),
            password_hash=hash_password(values["password"]),
            role=UserRole.TEACHER,
        )
        teacher = Teacher(
            user=user,
            nip=values["nip"],
            phone=values.get("phone"),
            address=values.get("address"),
        )
        self.session.add(teacher)
        await self._commit()
        await self.session.refresh(teacher)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="CREATE_TEACHER",
            target_type="teachers",
            target_id=teacher.id,
            description=f"Menambah guru: {values['name']}",
        )
        return self._serialize_teacher(teacher)

    async def update_teacher(
        self,
        teacher_id: int,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Update teacher"""
        teacher = await self.session.get(
            Teacher, teacher_id, options=[selectinload(Teacher.user)]
        )
        if teacher is None or teacher.deleted_at is not None:
            raise NotFoundError("Guru tidak ditemukan.")

        for field in ("nip", "phone", "address"):
            if values.get(field) is not None:
                setattr(teacher, field, values[field])

        for field in ("name", "email", "is_active"):
            if values.get(field) is not None:
                setattr(
                    teacher.user,
                    field,
                    values[field].lower() if field == "email" else values[field],
                )

        if values.get("password"):
            teacher.user.password_hash = hash_password(values["password"])

        await self._commit()
        await self.session.refresh(teacher)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="UPDATE_TEACHER",
            target_type="teachers",
            target_id=teacher_id,
        )
        return self._serialize_teacher(teacher)

    async def delete_teacher(
        self, teacher_id: int, actor: CurrentUser | None = None
    ) -> dict[str, Any]:
        """Delete teacher dengan cleanup"""
        teacher = await self.session.get(
            Teacher, teacher_id, options=[selectinload(Teacher.user)]
        )
        if teacher is None or teacher.deleted_at is not None:
            raise NotFoundError("Guru tidak ditemukan.")

        await self._hard_delete_teacher(teacher)
        await self._commit()

        data = {"deleted": True, "id": teacher_id}
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="DELETE_TEACHER",
            target_type="teachers",
            target_id=teacher_id,
        )
        return data

    async def _hard_delete_teacher(self, teacher: Teacher) -> None:
        """Hard delete teacher dan semua relasi"""
        from app.services.shared_delete_service import SharedDeleteService

        delete_service = SharedDeleteService(self.session)
        await delete_service._delete_school_user_references(teacher.user_id)

        module_ids = select(LearningModule.id).where(
            LearningModule.teacher_id == teacher.id
        )
        await self.session.execute(
            delete(ModuleChunk)
            .where(ModuleChunk.module_id.in_(module_ids))
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(LearningModule)
            .where(LearningModule.teacher_id == teacher.id)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(TeachingAssignment)
            .where(TeachingAssignment.teacher_id == teacher.id)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            update(SchoolClass)
            .where(SchoolClass.homeroom_teacher_id == teacher.id)
            .values(homeroom_teacher_id=None)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(Teacher)
            .where(Teacher.id == teacher.id)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(User)
            .where(User.id == teacher.user_id)
            .execution_options(synchronize_session=False)
        )

    def _serialize_teacher(
        self, teacher: Teacher, *, include_detail: bool = False
    ) -> dict[str, Any]:
        """Serialize teacher model"""
        data = row_to_dict(teacher)
        if teacher.user is not None:
            data["user"] = row_to_dict(teacher.user)
            data["name"] = teacher.user.name
            data["email"] = teacher.user.email
            data["is_active"] = teacher.user.is_active
            data["role"] = getattr(teacher.user.role, "value", teacher.user.role)

        if include_detail:
            data["homeroom_classes"] = [
                row_to_dict(row)
                | {
                    "academic_year_name": getattr(
                        getattr(row, "academic_year", None), "name", None
                    ),
                    "total_students": len(row.students) if getattr(row, "students", None) is not None else 0,
                }
                for row in teacher.homeroom_of_classes
            ]
            data["teaching_assignments"] = [
                row_to_dict(row)
                | {
                    "subject": row_to_dict(row.subject) if row.subject else None,
                    "class": row_to_dict(row.school_class) if row.school_class else None,
                    "academic_year": row_to_dict(row.academic_year)
                    if row.academic_year
                    else None,
                    "subject_name": getattr(row.subject, "name", None),
                    "subject_code": getattr(row.subject, "code", None),
                    "class_name": getattr(row.school_class, "name", None),
                    "academic_year_name": getattr(row.academic_year, "name", None),
                    "is_homeroom": bool(
                        row.school_class
                        and row.school_class.homeroom_teacher_id == teacher.id
                    ),
                    "total_students": len(row.school_class.students)
                    if getattr(row.school_class, "students", None) is not None
                    else 0,
                }
                for row in teacher.teaching_assignments
            ]

        return data

    async def _load_teacher_detail(
        self,
        *,
        teacher_id: int | None = None,
        user_id: int | None = None,
        require_active_user: bool = False,
    ) -> Teacher:
        """Load teacher detail dengan eager relations."""
        stmt = select(Teacher).where(Teacher.deleted_at.is_(None))
        if teacher_id is not None:
            stmt = stmt.where(Teacher.id == teacher_id)
        if user_id is not None:
            stmt = stmt.join(User, Teacher.user_id == User.id).where(User.id == user_id)
            if require_active_user:
                stmt = stmt.where(User.is_active.is_(True))

        stmt = stmt.options(
            selectinload(Teacher.user),
            selectinload(Teacher.homeroom_of_classes).selectinload(
                SchoolClass.academic_year
            ),
            selectinload(Teacher.homeroom_of_classes).selectinload(
                SchoolClass.students
            ),
            selectinload(Teacher.teaching_assignments).selectinload(
                TeachingAssignment.subject
            ),
            selectinload(Teacher.teaching_assignments).selectinload(
                TeachingAssignment.school_class
            ),
            selectinload(Teacher.teaching_assignments).selectinload(
                TeachingAssignment.academic_year
            ),
            selectinload(Teacher.teaching_assignments)
            .selectinload(TeachingAssignment.school_class)
            .selectinload(SchoolClass.students),
        ).execution_options(populate_existing=True)

        teacher = await self.session.scalar(stmt)
        if teacher is None:
            raise NotFoundError("Guru tidak ditemukan.")
        return teacher
