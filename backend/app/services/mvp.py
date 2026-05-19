from __future__ import annotations

from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any
from uuid import UUID

from sqlalchemy import asc, delete, desc, func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.constants import ExportType, MessageSenderType, ModuleStatus, UserRole
from app.core.exceptions import (
    BadRequestError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    RateLimitError,
)
from app.core.rbac import CurrentUser
from app.core.security import hash_password
from app.integrations.ai.client import GeminiAIClient
from app.integrations.vector.client import GeminiEmbeddingClient
from app.models.academic_years import AcademicYear
from app.models.chat import ChatMessage, ChatSession
from app.models.chat_limits import ChatLimit
from app.models.class_migrations import ClassMigration
from app.models.classes import SchoolClass
from app.models.exports import ExportLog
from app.models.module_processing import ModuleChunk
from app.models.modules import LearningModule
from app.models.students import Student
from app.models.subjects import ClassSubject, Subject
from app.models.teachers import Teacher
from app.models.users import User


def row_to_dict(row: object) -> dict[str, Any]:
    return {column.name: getattr(row, column.name) for column in row.__table__.columns}


class MvpService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_rows(self, model: type) -> list[dict[str, Any]]:
        rows = (await self.session.scalars(select(model))).all()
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
        """Paginated list with optional search, filter, and sorting."""
        stmt = select(model)
        count_stmt = select(func.count()).select_from(model)

        # Apply filters
        if filters:
            stmt = stmt.where(*filters)
            count_stmt = count_stmt.where(*filters)

        # Apply search across columns
        if search and search_columns:
            search_term = f"%{search}%"
            search_clauses = [col.ilike(search_term) for col in search_columns]
            stmt = stmt.where(or_(*search_clauses))
            count_stmt = count_stmt.where(or_(*search_clauses))

        total = await self.session.scalar(count_stmt) or 0

        # Sorting
        if sort_by and hasattr(model, sort_by):
            order_func = desc if sort_direction.lower() == "desc" else asc
            stmt = stmt.order_by(order_func(getattr(model, sort_by)))
        else:
            if hasattr(model, "created_at"):
                stmt = stmt.order_by(desc(model.created_at))

        # Pagination
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)

        rows = (await self.session.scalars(stmt)).all()
        return {
            "items": [row_to_dict(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def get_row(self, model: type, row_id: UUID) -> dict[str, Any]:
        row = await self.session.get(model, row_id)
        if row is None:
            raise NotFoundError("Data tidak ditemukan.")
        return row_to_dict(row)

    async def create_row(self, model: type, values: dict[str, Any]) -> dict[str, Any]:
        row = model(**values)
        self.session.add(row)
        await self._commit()
        await self.session.refresh(row)
        return row_to_dict(row)

    async def update_row(self, model: type, row_id: UUID, values: dict[str, Any]) -> dict[str, Any]:
        row = await self.session.get(model, row_id)
        if row is None:
            raise NotFoundError("Data tidak ditemukan.")
        for key, value in values.items():
            if value is not None:
                setattr(row, key, value)
        await self._commit()
        await self.session.refresh(row)
        return row_to_dict(row)

    async def delete_row(self, model: type, row_id: UUID) -> dict[str, Any]:
        row = await self.session.get(model, row_id)
        if row is None:
            raise NotFoundError("Data tidak ditemukan.")
        await self.session.delete(row)
        await self._commit()
        return {"deleted": True, "id": row_id}

    async def create_user(self, values: dict[str, Any]) -> dict[str, Any]:
        values = values.copy()
        password = values.pop("password")
        values["email"] = values["email"].lower()
        values["password_hash"] = hash_password(password)
        return await self.create_row(User, values)

    async def update_user(self, row_id: UUID, values: dict[str, Any]) -> dict[str, Any]:
        values = values.copy()
        if values.get("email") is not None:
            values["email"] = values["email"].lower()
        if values.get("password") is not None:
            values["password_hash"] = hash_password(values.pop("password"))
        else:
            values.pop("password", None)
        return await self.update_row(User, row_id, values)

    async def create_teacher(self, values: dict[str, Any]) -> dict[str, Any]:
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
        return row_to_dict(teacher)

    async def update_teacher(self, teacher_id: UUID, values: dict[str, Any]) -> dict[str, Any]:
        teacher = await self.session.get(Teacher, teacher_id, options=[selectinload(Teacher.user)])
        if teacher is None:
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
        return row_to_dict(teacher)

    async def create_student(self, values: dict[str, Any]) -> dict[str, Any]:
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
        return row_to_dict(student)

    async def update_student(self, student_id: UUID, values: dict[str, Any]) -> dict[str, Any]:
        student = await self.session.get(Student, student_id, options=[selectinload(Student.user)])
        if student is None:
            raise NotFoundError("Siswa tidak ditemukan.")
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
        return row_to_dict(student)

    async def activate_academic_year(self, year_id: UUID) -> dict[str, Any]:
        year = await self.session.get(AcademicYear, year_id)
        if year is None:
            raise NotFoundError("Tahun ajaran tidak ditemukan.")
        await self.session.execute(update(AcademicYear).values(is_active=False))
        year.is_active = True
        await self._commit()
        await self.session.refresh(year)
        return row_to_dict(year)

    async def list_student_subjects(self, current_user: CurrentUser) -> list[dict[str, Any]]:
        student = await self._student_for_user(current_user.id)
        rows = (
            await self.session.scalars(
                select(Subject)
                .join(ClassSubject, ClassSubject.subject_id == Subject.id)
                .where(ClassSubject.class_id == student.class_id)
            )
        ).all()
        return [row_to_dict(row) for row in rows]

    async def create_chat_session(
        self, current_user: CurrentUser, values: dict[str, Any]
    ) -> dict[str, Any]:
        student = await self._student_for_user(current_user.id)
        await self._ensure_subject_available(student.class_id, values["subject_id"])
        active_year = await self.session.scalar(
            select(AcademicYear).where(AcademicYear.is_active.is_(True))
        )
        if active_year is None:
            raise ConflictError("Tahun ajaran aktif belum tersedia.")
        session = ChatSession(
            student_id=student.id,
            class_id=student.class_id,
            subject_id=values["subject_id"],
            academic_year_id=active_year.id,
            title=values.get("title"),
        )
        self.session.add(session)
        await self._commit()
        await self.session.refresh(session)
        return row_to_dict(session)

    async def list_my_chat_sessions(self, current_user: CurrentUser) -> list[dict[str, Any]]:
        student = await self._student_for_user(current_user.id)
        rows = (
            await self.session.scalars(
                select(ChatSession).where(ChatSession.student_id == student.id)
            )
        ).all()
        return [row_to_dict(row) for row in rows]

    async def get_chat_session(self, current_user: CurrentUser, session_id: UUID) -> dict[str, Any]:
        student = await self._student_for_user(current_user.id)
        chat_session = await self.session.get(
            ChatSession,
            session_id,
            options=[selectinload(ChatSession.messages)],
        )
        if chat_session is None or chat_session.student_id != student.id:
            raise NotFoundError("Sesi chat tidak ditemukan.")
        data = row_to_dict(chat_session)
        data["messages"] = [row_to_dict(message) for message in chat_session.messages]
        return data

    async def create_chat_message(
        self,
        current_user: CurrentUser,
        session_id: UUID,
        message: str,
    ) -> dict[str, Any]:
        if not message.strip():
            raise BadRequestError("Pesan wajib diisi.")
        student = await self._student_for_user(current_user.id)
        chat_session = await self.session.get(ChatSession, session_id)
        if chat_session is None or chat_session.student_id != student.id:
            raise NotFoundError("Sesi chat tidak ditemukan.")

        await self._consume_chat_limit(student.id)
        contexts = await self._retrieve_context(
            chat_session.class_id, chat_session.subject_id, message
        )
        answer = await GeminiAIClient().generate_answer(message, contexts)

        user_message = ChatMessage(
            chat_session_id=session_id,
            sender_type=MessageSenderType.STUDENT,
            message=message.strip(),
        )
        ai_message = ChatMessage(
            chat_session_id=session_id,
            sender_type=MessageSenderType.AI,
            message=answer,
        )
        self.session.add_all([user_message, ai_message])
        await self._commit()
        return {"question": row_to_dict(user_message), "answer": row_to_dict(ai_message)}

    async def process_module(self, module_id: UUID, force_reindex: bool = False) -> dict[str, Any]:
        module = await self.session.get(LearningModule, module_id)
        if module is None:
            raise NotFoundError("Modul tidak ditemukan.")
        if module.status != ModuleStatus.PUBLISHED:
            raise ConflictError("Hanya modul published yang dapat diproses untuk AI.")
        if force_reindex:
            await self.session.execute(
                delete(ModuleChunk).where(ModuleChunk.module_id == module_id)
            )

        text = self._extract_text(module.file_url)
        chunks = self._chunk_text(text)
        if not chunks:
            raise BadRequestError("File modul tidak memiliki teks yang dapat diproses.")

        embedding_client = GeminiEmbeddingClient()
        created = []
        for content in chunks:
            chunk = ModuleChunk(module_id=module_id, content=content)
            self.session.add(chunk)
            await self.session.flush()
            chunk.embedding_id = await embedding_client.index_chunk(chunk.id, content)
            chunk.embedding_values = await embedding_client.embed_text(content)
            created.append(chunk)
        await self._commit()
        return {"processed_chunks": len(created)}

    async def get_my_chat_limit(self, current_user: CurrentUser) -> dict[str, Any]:
        student = await self._student_for_user(current_user.id)
        limit = await self._get_or_create_limit(student.id, date.today())
        return row_to_dict(limit) | {"remaining": max(limit.limit_count - limit.used_count, 0)}

    async def create_module_for_teacher(
        self,
        current_user: CurrentUser,
        values: dict[str, Any],
    ) -> dict[str, Any]:
        teacher = await self._teacher_for_user(current_user.id)
        values = values.copy()
        values["teacher_id"] = teacher.id
        values.setdefault("status", ModuleStatus.DRAFT)
        return await self.create_row(LearningModule, values)

    async def list_teacher_chat_history(
        self,
        current_user: CurrentUser,
        *,
        page: int = 1,
        page_size: int = 20,
        class_id: UUID | None = None,
        subject_id: UUID | None = None,
        student_id: UUID | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        """Teacher sees only chat sessions from assigned classes/subjects or homeroom."""
        from app.models.teaching_assignments import TeachingAssignment

        teacher = await self._teacher_for_user(current_user.id)

        # Get teacher's assigned (class_id, subject_id) pairs
        assignments = (
            await self.session.scalars(
                select(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher.id)
            )
        ).all()

        # Also check homeroom classes
        homeroom_classes = (
            await self.session.scalars(
                select(SchoolClass).where(SchoolClass.homeroom_teacher_id == teacher.id)
            )
        ).all()

        # Build OR condition: chat from assigned class+subject OR homeroom class
        scope_conditions = []
        for assignment in assignments:
            scope_conditions.append(
                (ChatSession.class_id == assignment.class_id)
                & (ChatSession.subject_id == assignment.subject_id)
            )
        for hc in homeroom_classes:
            scope_conditions.append(ChatSession.class_id == hc.id)

        if not scope_conditions:
            return {"items": [], "total": 0, "page": page, "page_size": page_size}

        filters = [or_(*scope_conditions)]
        if class_id is not None:
            filters.append(ChatSession.class_id == class_id)
        if subject_id is not None:
            filters.append(ChatSession.subject_id == subject_id)
        if student_id is not None:
            filters.append(ChatSession.student_id == student_id)
        if start_date is not None:
            filters.append(ChatSession.created_at >= start_date)
        if end_date is not None:
            filters.append(
                ChatSession.created_at
                < datetime.combine(end_date, datetime.max.time(), tzinfo=UTC)
            )

        return await self.list_rows_paginated(
            ChatSession,
            page=page,
            page_size=page_size,
            filters=filters,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def list_student_chat_history(
        self,
        current_user: CurrentUser,
        *,
        page: int = 1,
        page_size: int = 20,
        subject_id: UUID | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        """Student sees only their own chat sessions."""
        student = await self._student_for_user(current_user.id)
        filters = [ChatSession.student_id == student.id]
        if subject_id is not None:
            filters.append(ChatSession.subject_id == subject_id)
        if start_date is not None:
            filters.append(ChatSession.created_at >= start_date)
        if end_date is not None:
            filters.append(
                ChatSession.created_at
                < datetime.combine(end_date, datetime.max.time(), tzinfo=UTC)
            )
        return await self.list_rows_paginated(
            ChatSession,
            page=page,
            page_size=page_size,
            filters=filters,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def dashboard_summary(self) -> dict[str, Any]:
        return {
            "total_students": await self.session.scalar(select(func.count()).select_from(Student))
            or 0,
            "total_teachers": await self.session.scalar(select(func.count()).select_from(Teacher))
            or 0,
            "total_classes": await self.session.scalar(
                select(func.count()).select_from(SchoolClass)
            )
            or 0,
            "total_subjects": await self.session.scalar(select(func.count()).select_from(Subject))
            or 0,
            "generated_at": datetime.now(UTC).isoformat(),
        }

    async def preview_migration(
        self, from_class_id: UUID, student_ids: list[UUID]
    ) -> list[dict[str, Any]]:
        stmt = select(Student).where(Student.class_id == from_class_id)
        if student_ids:
            stmt = stmt.where(Student.id.in_(student_ids))
        rows = (await self.session.scalars(stmt)).all()
        return [row_to_dict(row) for row in rows]

    async def confirm_migration(
        self,
        current_user: CurrentUser,
        values: dict[str, Any],
    ) -> dict[str, Any]:
        students = await self.preview_migration(
            values["from_class_id"], values.get("student_ids", [])
        )
        for student_data in students:
            student = await self.session.get(Student, student_data["id"])
            if student is None:
                continue
            self.session.add(
                ClassMigration(
                    student_id=student.id,
                    from_class_id=values["from_class_id"],
                    to_class_id=values["to_class_id"],
                    academic_year_id=values["academic_year_id"],
                    migrated_by_admin_id=current_user.id,
                    reason=values.get("reason"),
                )
            )
            student.class_id = values["to_class_id"]
        await self._commit()
        return {"migrated_count": len(students)}

    async def create_chat_history_export(
        self,
        current_user: CurrentUser,
        filters: dict[str, Any],
    ) -> dict[str, Any]:
        export_dir = Path("exports")
        export_dir.mkdir(parents=True, exist_ok=True)
        file_path = export_dir / f"chat-history-{datetime.now(UTC).strftime('%Y%m%d%H%M%S')}.pdf"
        rows = await self.list_rows(ChatSession)
        self._write_pdf(file_path, rows)
        log = ExportLog(
            user_id=current_user.id,
            export_type=ExportType.CHAT_HISTORY_PDF,
            filter_payload=filters,
            file_url=str(file_path),
        )
        self.session.add(log)
        await self._commit()
        return row_to_dict(log)

    async def _student_for_user(self, user_id: UUID) -> Student:
        student = await self.session.scalar(select(Student).where(Student.user_id == user_id))
        if student is None:
            raise ForbiddenError("User bukan siswa aktif.")
        return student

    async def _teacher_for_user(self, user_id: UUID) -> Teacher:
        teacher = await self.session.scalar(select(Teacher).where(Teacher.user_id == user_id))
        if teacher is None:
            raise ForbiddenError("User bukan guru aktif.")
        return teacher

    async def _ensure_subject_available(self, class_id: UUID, subject_id: UUID) -> None:
        exists = await self.session.scalar(
            select(ClassSubject.id).where(
                ClassSubject.class_id == class_id,
                ClassSubject.subject_id == subject_id,
            )
        )
        if exists is None:
            raise ForbiddenError("Mata pelajaran tidak tersedia untuk kelas siswa.")

    async def _get_or_create_limit(self, student_id: UUID, limit_date: date) -> ChatLimit:
        limit = await self.session.scalar(
            select(ChatLimit).where(
                ChatLimit.student_id == student_id, ChatLimit.date == limit_date
            )
        )
        if limit is None:
            limit = ChatLimit(student_id=student_id, date=limit_date, limit_count=20, used_count=0)
            self.session.add(limit)
            await self._commit()
            await self.session.refresh(limit)
        return limit

    async def _consume_chat_limit(self, student_id: UUID) -> None:
        limit = await self._get_or_create_limit(student_id, date.today())
        if limit.used_count >= limit.limit_count:
            raise RateLimitError("Limit chat harian sudah habis.")
        limit.used_count += 1

    async def _retrieve_context(self, class_id: UUID, subject_id: UUID, query: str) -> list[str]:
        terms = [term for term in query.lower().split() if len(term) > 3][:5]
        filters = [
            LearningModule.class_id == class_id,
            LearningModule.subject_id == subject_id,
            LearningModule.status == ModuleStatus.PUBLISHED,
        ]
        if terms:
            filters.append(or_(*[ModuleChunk.content.ilike(f"%{term}%") for term in terms]))
        rows = (
            await self.session.scalars(
                select(ModuleChunk)
                .join(LearningModule, LearningModule.id == ModuleChunk.module_id)
                .where(*filters)
                .limit(5)
            )
        ).all()
        return [row.content for row in rows]

    @staticmethod
    def _extract_text(file_url: str) -> str:
        path = Path(file_url)
        if not path.exists() or not path.is_file():
            raise NotFoundError("File modul tidak ditemukan di storage.")
        return path.read_text(encoding="utf-8", errors="ignore")

    @staticmethod
    def _chunk_text(text: str, chunk_size: int = 1200) -> list[str]:
        normalized = " ".join(text.split())
        return [
            normalized[index : index + chunk_size]
            for index in range(0, len(normalized), chunk_size)
        ]

    @staticmethod
    def _write_pdf(file_path: Path, rows: list[dict[str, Any]]) -> None:
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
        except ImportError as exc:
            raise ConflictError("Dependency reportlab belum terinstall.") from exc

        pdf = canvas.Canvas(str(file_path), pagesize=A4)
        width, height = A4
        y = height - 48
        pdf.drawString(48, y, "Chat History Export")
        y -= 28
        for row in rows[:200]:
            line = (
                f"{row.get('id')} | student={row.get('student_id')} "
                f"| subject={row.get('subject_id')}"
            )
            pdf.drawString(48, y, line[:110])
            y -= 18
            if y < 48:
                pdf.showPage()
                y = height - 48
        pdf.save()

    async def _commit(self) -> None:
        try:
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            raise ConflictError("Data konflik dengan constraint database.") from exc

    async def _write_audit_log(
        self,
        *,
        user_id: UUID | None,
        action: str,
        target_type: str | None = None,
        target_id: UUID | None = None,
        description: str | None = None,
    ) -> None:
        """Write an audit log entry. Best-effort: errors are logged but not raised."""
        from app.models.audit_logs import AuditLog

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

