"""
Student Service - Student management dan operations
"""
from __future__ import annotations

from typing import Any

from sqlalchemy import delete, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import BadRequestError, NotFoundError
from app.core.rbac import CurrentUser
from app.core.security import hash_password
from app.models.chat import ChatMessage, ChatSession
from app.models.chat_limits import ChatLimit
from app.models.class_migrations import ClassMigration
from app.models.students import Student
from app.models.users import User
from app.services.base_service import BaseService, row_to_dict


class StudentService(BaseService):
    """Service untuk Student management"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def list_students(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        class_id: int | None = None,
        sort_by: str | None = None,
        sort_direction: str = "asc",
    ) -> dict[str, Any]:
        """List students dengan pagination, search, dan filter"""
        stmt = (
            select(Student)
            .join(User, Student.user_id == User.id)
            .where(Student.deleted_at.is_(None))
            .options(selectinload(Student.user), selectinload(Student.school_class))
        )
        count_stmt = (
            select(func.count())
            .select_from(Student)
            .join(User, Student.user_id == User.id)
            .where(Student.deleted_at.is_(None))
        )

        if search:
            term = f"%{search}%"
            clause = or_(
                Student.nis.ilike(term), User.name.ilike(term), User.email.ilike(term)
            )
            stmt = stmt.where(clause)
            count_stmt = count_stmt.where(clause)

        if class_id is not None:
            stmt = stmt.where(Student.class_id == class_id)
            count_stmt = count_stmt.where(Student.class_id == class_id)

        student_sort_map = {
            "name": User.name,
            "email": User.email,
            "nis": Student.nis,
            "created_at": Student.created_at,
        }
        stmt = self._apply_ordering(
            stmt, student_sort_map, sort_by, sort_direction, Student
        )

        total = await self.session.scalar(count_stmt) or 0
        rows = (
            await self.session.scalars(
                stmt.offset((page - 1) * page_size).limit(page_size)
            )
        ).all()

        return {
            "items": [self._serialize_student(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def get_student_detail(self, student_id: int) -> dict[str, Any]:
        """Get student detail dengan relasi"""
        student = await self.session.get(
            Student,
            student_id,
            options=[
                selectinload(Student.user),
                selectinload(Student.school_class),
                selectinload(Student.chat_sessions).selectinload(ChatSession.messages),
                selectinload(Student.chat_limits),
            ],
        )
        if student is None or student.deleted_at is not None:
            raise NotFoundError("Siswa tidak ditemukan.")
        return self._serialize_student(student, include_detail=True)

    async def create_student(
        self,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Create student"""
        from app.core.constants import UserRole
        from app.services.class_service import ClassService

        class_service = ClassService(self.session)
        await class_service._require_class(values["class_id"])

        user = User(
            name=values["name"],
            email=values["email"].lower(),
            password_hash=hash_password(values["password"]),
            role=UserRole.STUDENT,
        )
        student = Student(
            user=user,
            nis=values["nis"],
            class_id=values["class_id"],
            gender=values.get("gender"),
            date_of_birth=values.get("date_of_birth"),
            phone=values.get("phone"),
            address=values.get("address"),
        )
        self.session.add(student)
        await self._commit()
        await self.session.refresh(student)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="CREATE_STUDENT",
            target_type="students",
            target_id=student.id,
            description=f"Menambah siswa: {values['name']}",
        )
        return self._serialize_student(student)

    async def update_student(
        self,
        student_id: int,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        """Update student"""
        from app.services.class_service import ClassService

        student = await self.session.get(
            Student, student_id, options=[selectinload(Student.user)]
        )
        if student is None or student.deleted_at is not None:
            raise NotFoundError("Siswa tidak ditemukan.")

        if values.get("class_id") is not None:
            class_service = ClassService(self.session)
            await class_service._require_class(values["class_id"])

        for field in ("nis", "class_id", "gender", "date_of_birth", "phone", "address"):
            if values.get(field) is not None:
                setattr(student, field, values[field])

        for field in ("name", "email", "is_active"):
            if values.get(field) is not None:
                setattr(
                    student.user,
                    field,
                    values[field].lower() if field == "email" else values[field],
                )

        if values.get("password"):
            student.user.password_hash = hash_password(values["password"])

        await self._commit()
        await self.session.refresh(student)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="UPDATE_STUDENT",
            target_type="students",
            target_id=student_id,
        )
        return self._serialize_student(student)

    async def delete_student(
        self, student_id: int, actor: CurrentUser | None = None
    ) -> dict[str, Any]:
        """Delete student dengan cleanup"""
        student = await self.session.get(
            Student, student_id, options=[selectinload(Student.user)]
        )
        if student is None or student.deleted_at is not None:
            raise NotFoundError("Siswa tidak ditemukan.")

        await self._hard_delete_student(student)
        await self._commit()

        data = {"deleted": True, "id": student_id}
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="DELETE_STUDENT",
            target_type="students",
            target_id=student_id,
        )
        return data

    async def bulk_delete_school_users(
        self,
        *,
        role: str,
        ids: list[int],
        actor: CurrentUser,
    ) -> dict[str, Any]:
        """Bulk delete teachers atau students"""
        from app.services.teacher_service import TeacherService

        unique_ids = sorted({int(item) for item in ids})
        if not unique_ids:
            raise BadRequestError("Pilih minimal satu pengguna untuk dihapus.")

        from app.models.teachers import Teacher

        model = Teacher if role == "teacher" else Student if role == "student" else None
        if model is None:
            raise BadRequestError("Role bulk delete hanya mendukung teacher atau student.")

        rows = (
            await self.session.scalars(
                select(model)
                .join(User, model.user_id == User.id)
                .where(model.id.in_(unique_ids), model.deleted_at.is_(None))
                .options(selectinload(model.user))
            )
        ).all()

        if len(rows) != len(unique_ids):
            raise NotFoundError("Sebagian pengguna tidak ditemukan atau sudah dihapus.")

        deleted_ids: list[int] = []
        skipped_current_user_count = 0

        for row in rows:
            if row.user_id == actor.id:
                skipped_current_user_count += 1
                continue

            if isinstance(row, model) and role == "teacher":
                teacher_service = TeacherService(self.session)
                await teacher_service._hard_delete_teacher(row)
            else:
                await self._hard_delete_student(row)
            deleted_ids.append(row.id)

        await self._commit()
        await self._write_audit_log(
            user_id=actor.id,
            action="BULK_DELETE_USERS",
            target_type="teachers" if role == "teacher" else "students",
            description=(
                f"Bulk delete {len(deleted_ids)} "
                f"{'guru' if role == 'teacher' else 'siswa'}"
            ),
        )

        return {
            "deleted_count": len(deleted_ids),
            "skipped_current_user_count": skipped_current_user_count,
            "deleted_ids": deleted_ids,
        }

    async def _hard_delete_student(self, student: Student) -> None:
        """Hard delete student dan semua relasi"""
        from app.services.shared_delete_service import SharedDeleteService

        delete_service = SharedDeleteService(self.session)
        await delete_service._delete_school_user_references(student.user_id)

        chat_session_ids = select(ChatSession.id).where(
            ChatSession.student_id == student.id
        )
        await self.session.execute(
            delete(ChatMessage)
            .where(ChatMessage.chat_session_id.in_(chat_session_ids))
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(ChatSession)
            .where(ChatSession.student_id == student.id)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(ChatLimit)
            .where(ChatLimit.student_id == student.id)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(ClassMigration)
            .where(ClassMigration.student_id == student.id)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(Student)
            .where(Student.id == student.id)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(User)
            .where(User.id == student.user_id)
            .execution_options(synchronize_session=False)
        )

    def _serialize_student(
        self, student: Student, *, include_detail: bool = False
    ) -> dict[str, Any]:
        """Serialize student model"""
        data = row_to_dict(student)
        if student.user is not None:
            data["user"] = row_to_dict(student.user)
            data["name"] = student.user.name
            data["email"] = student.user.email
            data["is_active"] = student.user.is_active

        if student.school_class is not None:
            data["class"] = row_to_dict(student.school_class)

        if include_detail:
            data["chat_session_count"] = len(student.chat_sessions)
            data["chat_message_count"] = sum(
                len(session.messages) for session in student.chat_sessions
            )
            latest_limit = (
                max(student.chat_limits, key=lambda item: item.date, default=None)
                if student.chat_limits
                else None
            )
            data["latest_chat_limit"] = (
                row_to_dict(latest_limit) if latest_limit else None
            )

        return data
