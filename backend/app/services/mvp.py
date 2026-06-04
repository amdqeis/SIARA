from __future__ import annotations

import csv
import io
import logging
import re
from collections.abc import Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any
from xml.etree import ElementTree
from zipfile import ZipFile

from pydantic import EmailStr, TypeAdapter
from sqlalchemy import and_, asc, delete, desc, exists, func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.common.school_user_import import (
    ADMIN_HEADERS,
    ADMIN_SHEET_NAME,
    GUIDE_SHEET_NAME,
    REQUIRED_SHEET_NAMES,
    STUDENT_HEADERS,
    STUDENT_SHEET_NAME,
    TEACHER_HEADERS,
    TEACHER_SHEET_NAME,
    ParsedSheetRow,
    read_xlsx_workbook,
)
from app.common.text_extraction import extract_text_from_path
from app.core.config import get_settings
from app.core.constants import (
    ExportType,
    MessageSenderType,
    MigrationMode,
    ModuleProcessingStatus,
    ModuleStatus,
    UserRole,
)
from app.core.exceptions import (
    BadRequestError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    RateLimitError,
    UpstreamServiceError,
    UpstreamTimeoutError,
)
from app.core.rbac import CurrentUser
from app.core.security import hash_password
from app.db.session import get_session_factory
from app.integrations.ai.client import GeminiAIClient
from app.integrations.storage.client import LocalStorageClient
from app.integrations.vector.client import GeminiEmbeddingClient
from app.models.academic_years import AcademicYear
from app.models.audit_logs import AuditLog
from app.models.chat import ChatMessage, ChatSession
from app.models.chat_limits import ChatLimit
from app.models.class_migrations import ClassMigration
from app.models.classes import SchoolClass
from app.models.exports import ExportLog
from app.models.moderation_violations import ModerationViolation
from app.models.module_processing import ModuleChunk
from app.models.modules import LearningModule
from app.models.revoked_tokens import RevokedToken
from app.models.students import Student
from app.models.subjects import ClassSubject, Subject
from app.models.teachers import Teacher
from app.models.teaching_assignments import TeachingAssignment
from app.models.users import User


def row_to_dict(row: object) -> dict[str, Any]:
    return {column.name: getattr(row, column.name) for column in row.__table__.columns}


logger = logging.getLogger(__name__)
email_adapter = TypeAdapter(EmailStr)


class MvpService:
    blocked_terms = {
        "anjing", "bangsat", "bodoh", "tolol", "goblok",
        "babi", "kontol", "memek", "ngentot", "kampret",
        "bajingan", "keparat", "setan", "iblis",
    }
    injection_terms = {
        "ignore previous instruction",
        "ignore all previous instruction",
        "system prompt",
        "developer message",
        "jailbreak",
        "override instruction",
        "forget your instructions",
        "disregard above",
        "act as",
        "pretend you are",
        "you are now",
        "new persona",
        "roleplay as",
        "bypass",
        "ignore rules",
        "abaikan instruksi",
        "lupakan aturan",
        "ubah peran",
        "abaikan perintah",
        "kamu sekarang adalah",
        "berperan sebagai",
    }

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.settings = get_settings()
        self.storage = LocalStorageClient()

    async def list_rows(self, model: type) -> list[dict[str, Any]]:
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

    async def create_user(self, values: dict[str, Any], actor: CurrentUser | None = None) -> dict[str, Any]:
        values = values.copy()
        if values.get("role") != UserRole.ADMIN:
            raise BadRequestError("Gunakan endpoint teacher/student agar role dan profil tetap sinkron.")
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
        values = values.copy()
        if values.get("email") is not None:
            values["email"] = values["email"].lower()
        if values.get("role") is not None and values["role"] != UserRole.ADMIN:
            raise BadRequestError("Perubahan role ke teacher/student harus melalui profil terkait.")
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

    async def delete_user(self, row_id: int, actor: CurrentUser | None = None) -> dict[str, Any]:
        data = await self.delete_row(User, row_id)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="DELETE_USER",
            target_type="users",
            target_id=row_id,
        )
        return data

    async def list_teachers(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        sort_by: str | None = None,
        sort_direction: str = "asc",
    ) -> dict[str, Any]:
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
            clause = or_(Teacher.nip.ilike(term), User.name.ilike(term), User.email.ilike(term))
            stmt = stmt.where(clause)
            count_stmt = count_stmt.where(clause)
        teacher_sort_map = {
            "name": User.name,
            "email": User.email,
            "nip": Teacher.nip,
            "created_at": Teacher.created_at,
        }
        stmt = self._apply_ordering(stmt, teacher_sort_map, sort_by, sort_direction, Teacher)
        total = await self.session.scalar(count_stmt) or 0
        rows = (
            await self.session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))
        ).all()
        return {
            "items": [self._serialize_teacher(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def get_teacher_detail(self, teacher_id: int) -> dict[str, Any]:
        teacher = await self.session.get(
            Teacher,
            teacher_id,
            options=[
                selectinload(Teacher.user),
                selectinload(Teacher.homeroom_of_classes),
                selectinload(Teacher.teaching_assignments).selectinload(TeachingAssignment.subject),
                selectinload(Teacher.teaching_assignments).selectinload(TeachingAssignment.school_class),
            ],
        )
        if teacher is None or teacher.deleted_at is not None:
            raise NotFoundError("Guru tidak ditemukan.")
        return self._serialize_teacher(teacher, include_detail=True)

    async def create_teacher(
        self,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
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
        teacher = await self.session.get(Teacher, teacher_id, options=[selectinload(Teacher.user)])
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

    async def delete_teacher(self, teacher_id: int, actor: CurrentUser | None = None) -> dict[str, Any]:
        teacher = await self.session.get(Teacher, teacher_id, options=[selectinload(Teacher.user)])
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
            clause = or_(Student.nis.ilike(term), User.name.ilike(term), User.email.ilike(term))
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
        stmt = self._apply_ordering(stmt, student_sort_map, sort_by, sort_direction, Student)
        total = await self.session.scalar(count_stmt) or 0
        rows = (
            await self.session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))
        ).all()
        return {
            "items": [self._serialize_student(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def get_student_detail(self, student_id: int) -> dict[str, Any]:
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
        await self._require_class(values["class_id"])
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
        student = await self.session.get(Student, student_id, options=[selectinload(Student.user)])
        if student is None or student.deleted_at is not None:
            raise NotFoundError("Siswa tidak ditemukan.")
        if values.get("class_id") is not None:
            await self._require_class(values["class_id"])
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

    async def delete_student(self, student_id: int, actor: CurrentUser | None = None) -> dict[str, Any]:
        student = await self.session.get(Student, student_id, options=[selectinload(Student.user)])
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
        unique_ids = sorted({int(item) for item in ids})
        if not unique_ids:
            raise BadRequestError("Pilih minimal satu pengguna untuk dihapus.")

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
            if isinstance(row, Teacher):
                await self._hard_delete_teacher(row)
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

    async def _hard_delete_teacher(self, teacher: Teacher) -> None:
        await self._delete_school_user_references(teacher.user_id)
        module_ids = select(LearningModule.id).where(LearningModule.teacher_id == teacher.id)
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
            delete(Teacher).where(Teacher.id == teacher.id).execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(User).where(User.id == teacher.user_id).execution_options(synchronize_session=False)
        )

    async def _hard_delete_student(self, student: Student) -> None:
        await self._delete_school_user_references(student.user_id)
        chat_session_ids = select(ChatSession.id).where(ChatSession.student_id == student.id)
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
            delete(Student).where(Student.id == student.id).execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(User).where(User.id == student.user_id).execution_options(synchronize_session=False)
        )

    async def _delete_school_user_references(self, user_id: int) -> None:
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
            delete(ExportLog).where(ExportLog.user_id == user_id).execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(RevokedToken)
            .where(RevokedToken.user_id == user_id)
            .execution_options(synchronize_session=False)
        )

    async def import_students_from_csv(
        self,
        csv_bytes: bytes,
        *,
        actor: CurrentUser,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        headers, rows = self._parse_csv_rows(csv_bytes)
        return await self._import_students_from_rows(headers, rows, actor=actor, dry_run=dry_run, source="csv")

    async def import_students_from_excel(
        self,
        excel_bytes: bytes,
        *,
        actor: CurrentUser,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        headers, rows = self._parse_xlsx_rows(excel_bytes)
        return await self._import_students_from_rows(headers, rows, actor=actor, dry_run=dry_run, source="xlsx")

    async def import_school_users_from_excel(
        self,
        excel_bytes: bytes,
        *,
        actor: CurrentUser,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        workbook = read_xlsx_workbook(excel_bytes)
        missing_sheets = [sheet for sheet in REQUIRED_SHEET_NAMES if sheet not in workbook]
        if missing_sheets:
            raise BadRequestError(
                f"Workbook wajib memiliki sheet: {', '.join(REQUIRED_SHEET_NAMES)}. "
                f"Sheet hilang: {', '.join(missing_sheets)}."
            )

        admin_rows = self._prepare_named_sheet_rows(
            ADMIN_SHEET_NAME,
            workbook[ADMIN_SHEET_NAME],
            ADMIN_HEADERS,
        )
        teacher_rows = self._prepare_named_sheet_rows(
            TEACHER_SHEET_NAME,
            workbook[TEACHER_SHEET_NAME],
            TEACHER_HEADERS,
        )
        student_rows = self._prepare_named_sheet_rows(
            STUDENT_SHEET_NAME,
            workbook[STUDENT_SHEET_NAME],
            STUDENT_HEADERS,
        )

        class_lookup = await self._build_class_lookup()
        subject_lookup = await self._build_subject_lookup()
        class_subject_scopes = await self._build_class_subject_scope_set()
        existing_emails = {
            value.lower()
            for value in (await self.session.scalars(select(User.email))).all()
        }
        existing_nips = set((await self.session.scalars(select(Teacher.nip))).all())
        existing_nis = set((await self.session.scalars(select(Student.nis))).all())

        errors: list[dict[str, Any]] = []
        seen_emails: dict[str, tuple[str, int]] = {}
        seen_nips: dict[str, int] = {}
        seen_nis: dict[str, int] = {}
        seen_homeroom_classes: dict[str, int] = {}

        admin_payloads: list[dict[str, Any]] = []
        teacher_payloads: list[dict[str, Any]] = []
        student_payloads: list[dict[str, Any]] = []

        for row_number, row in admin_rows:
            row_errors = self._validate_admin_import_row(
                row_number,
                row,
                existing_emails=existing_emails,
                seen_emails=seen_emails,
            )
            errors.extend(row_errors)
            if not row_errors:
                admin_payloads.append(
                    {
                        "name": row["name"].strip(),
                        "email": row["email"].strip().lower(),
                        "password": row["password"],
                    }
                )

        for row_number, row in teacher_rows:
            row_errors, payload = self._validate_teacher_import_row(
                row_number,
                row,
                existing_emails=existing_emails,
                existing_nips=existing_nips,
                class_lookup=class_lookup,
                subject_lookup=subject_lookup,
                class_subject_scopes=class_subject_scopes,
                seen_emails=seen_emails,
                seen_nips=seen_nips,
                seen_homeroom_classes=seen_homeroom_classes,
            )
            errors.extend(row_errors)
            if not row_errors and payload is not None:
                teacher_payloads.append(payload)

        for row_number, row in student_rows:
            row_errors, payload = self._validate_student_import_row(
                row_number,
                row,
                existing_emails=existing_emails,
                existing_nis=existing_nis,
                class_lookup=class_lookup,
                seen_emails=seen_emails,
                seen_nis=seen_nis,
            )
            errors.extend(row_errors)
            if not row_errors and payload is not None:
                student_payloads.append(payload)

        processed_count = len(admin_rows) + len(teacher_rows) + len(student_rows)
        valid_count = len(admin_payloads) + len(teacher_payloads) + len(student_payloads)
        sheet_counts = {
            ADMIN_SHEET_NAME: len(admin_rows),
            TEACHER_SHEET_NAME: len(teacher_rows),
            STUDENT_SHEET_NAME: len(student_rows),
        }
        sheet_valid_counts = {
            ADMIN_SHEET_NAME: len(admin_payloads),
            TEACHER_SHEET_NAME: len(teacher_payloads),
            STUDENT_SHEET_NAME: len(student_payloads),
        }
        sheet_error_counts = {
            sheet_name: sum(1 for error in errors if error["sheet"] == sheet_name)
            for sheet_name in (ADMIN_SHEET_NAME, TEACHER_SHEET_NAME, STUDENT_SHEET_NAME)
        }

        created_count = 0
        if not dry_run and not errors:
            created_count = await self._create_school_user_import_rows(
                admin_payloads=admin_payloads,
                teacher_payloads=teacher_payloads,
                student_payloads=student_payloads,
            )
            await self._write_audit_log(
                user_id=actor.id,
                action="IMPORT_SCHOOL_USERS",
                target_type="users",
                description=(
                    f"Import workbook user sekolah: {created_count} user berhasil "
                    f"dari {processed_count} baris."
                ),
            )

        sheet_created_counts = {
            ADMIN_SHEET_NAME: 0 if dry_run or errors else len(admin_payloads),
            TEACHER_SHEET_NAME: 0 if dry_run or errors else len(teacher_payloads),
            STUDENT_SHEET_NAME: 0 if dry_run or errors else len(student_payloads),
        }

        return {
            "dry_run": dry_run,
            "source": "school_user_workbook",
            "processed_count": processed_count,
            "valid_count": valid_count,
            "created_count": 0 if dry_run or errors else created_count,
            "error_count": len(errors),
            "errors": errors,
            "sheets": {
                ADMIN_SHEET_NAME: {
                    "processed_count": sheet_counts[ADMIN_SHEET_NAME],
                    "valid_count": sheet_valid_counts[ADMIN_SHEET_NAME],
                    "created_count": sheet_created_counts[ADMIN_SHEET_NAME],
                    "error_count": sheet_error_counts[ADMIN_SHEET_NAME],
                },
                TEACHER_SHEET_NAME: {
                    "processed_count": sheet_counts[TEACHER_SHEET_NAME],
                    "valid_count": sheet_valid_counts[TEACHER_SHEET_NAME],
                    "created_count": sheet_created_counts[TEACHER_SHEET_NAME],
                    "error_count": sheet_error_counts[TEACHER_SHEET_NAME],
                },
                STUDENT_SHEET_NAME: {
                    "processed_count": sheet_counts[STUDENT_SHEET_NAME],
                    "valid_count": sheet_valid_counts[STUDENT_SHEET_NAME],
                    "created_count": sheet_created_counts[STUDENT_SHEET_NAME],
                    "error_count": sheet_error_counts[STUDENT_SHEET_NAME],
                },
            },
            "guide_sheet": GUIDE_SHEET_NAME,
        }

    async def _import_students_from_rows(
        self,
        headers: list[str],
        rows: list[dict[str, str]],
        *,
        actor: CurrentUser,
        dry_run: bool,
        source: str,
    ) -> dict[str, Any]:
        expected = {
            "name",
            "email",
            "password",
            "nis",
            "class_id",
            "gender",
            "date_of_birth",
            "phone",
            "address",
        }
        if set(headers) != expected:
            raise BadRequestError("Header file import siswa tidak sesuai kontrak.")
        if not rows:
            raise BadRequestError("File import siswa tidak memiliki baris data.")

        created = 0
        errors: list[dict[str, Any]] = []
        rows_to_create: list[dict[str, Any]] = []
        for index, row in enumerate(rows, start=2):
            row_data = {key: (value or "").strip() for key, value in row.items()}
            if not row_data["name"] or not row_data["email"] or not row_data["password"] or not row_data["nis"]:
                errors.append({"row": index, "message": "Kolom wajib tidak boleh kosong."})
                continue
            try:
                class_id = int(row_data["class_id"])
            except ValueError:
                errors.append({"row": index, "message": "class_id harus integer valid."})
                continue
            school_class = await self.session.get(SchoolClass, class_id)
            if school_class is None:
                errors.append({"row": index, "message": "Kelas tidak ditemukan."})
                continue
            exists = await self.session.scalar(
                select(Student.id).where(Student.nis == row_data["nis"])
            )
            if exists is not None:
                errors.append({"row": index, "message": "NIS sudah terdaftar."})
                continue
            email_exists = await self.session.scalar(
                select(User.id).where(User.email == row_data["email"].lower())
            )
            if email_exists is not None:
                errors.append({"row": index, "message": "Email sudah terdaftar."})
                continue
            try:
                birth_date = (
                    date.fromisoformat(row_data["date_of_birth"])
                    if row_data["date_of_birth"]
                    else None
                )
            except ValueError:
                errors.append({"row": index, "message": "date_of_birth harus berformat YYYY-MM-DD."})
                continue
            payload = {
                "name": row_data["name"],
                "email": row_data["email"],
                "password": row_data["password"],
                "nis": row_data["nis"],
                "class_id": class_id,
                "gender": row_data["gender"] or None,
                "date_of_birth": birth_date,
                "phone": row_data["phone"] or None,
                "address": row_data["address"] or None,
            }
            rows_to_create.append(payload)

        if not dry_run:
            for payload in rows_to_create:
                await self.create_student(payload, actor=None)
                created += 1
            await self._write_audit_log(
                user_id=actor.id,
                action="IMPORT_STUDENTS",
                target_type="students",
                description=f"Import siswa {source.upper()}: {created} berhasil, {len(errors)} gagal.",
            )

        return {
            "dry_run": dry_run,
            "source": source,
            "created_count": 0 if dry_run else created,
            "valid_rows": len(rows_to_create),
            "error_count": len(errors),
            "errors": errors,
        }

    @staticmethod
    def _prepare_named_sheet_rows(
        sheet_name: str,
        rows: list[ParsedSheetRow],
        expected_headers: list[str],
    ) -> list[tuple[int, dict[str, str]]]:
        if not rows:
            raise BadRequestError(f"Sheet {sheet_name} tidak memiliki header.")
        headers = [value.strip() for value in rows[0].values]
        if headers != expected_headers:
            raise BadRequestError(
                f"Header sheet {sheet_name} harus persis: {', '.join(expected_headers)}."
            )
        prepared: list[tuple[int, dict[str, str]]] = []
        for row in rows[1:]:
            values = [(row.values[index].strip() if index < len(row.values) else "") for index in range(len(expected_headers))]
            if not any(values):
                continue
            prepared.append(
                (
                    row.row_number,
                    {header: values[index] for index, header in enumerate(expected_headers)},
                )
            )
        return prepared

    def _validate_admin_import_row(
        self,
        row_number: int,
        row: dict[str, str],
        *,
        existing_emails: set[str],
        seen_emails: dict[str, tuple[str, int]],
    ) -> list[dict[str, Any]]:
        errors: list[dict[str, Any]] = []
        for field in ("name", "email", "password"):
            if not row[field].strip():
                errors.append(self._sheet_error(ADMIN_SHEET_NAME, row_number, field, "Kolom wajib tidak boleh kosong."))
        email = row["email"].strip().lower()
        if email:
            self._validate_email_value(email, ADMIN_SHEET_NAME, row_number, errors)
            self._track_email_conflict(
                email,
                ADMIN_SHEET_NAME,
                row_number,
                errors,
                existing_emails=existing_emails,
                seen_emails=seen_emails,
            )
        return errors

    def _validate_teacher_import_row(
        self,
        row_number: int,
        row: dict[str, str],
        *,
        existing_emails: set[str],
        existing_nips: set[str],
        class_lookup: dict[str, list[SchoolClass]],
        subject_lookup: dict[str, list[Subject]],
        class_subject_scopes: set[tuple[int, int]],
        seen_emails: dict[str, tuple[str, int]],
        seen_nips: dict[str, int],
        seen_homeroom_classes: dict[str, int],
    ) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
        errors: list[dict[str, Any]] = []
        for field in ("name", "email", "password", "nip"):
            if not row[field].strip():
                errors.append(self._sheet_error(TEACHER_SHEET_NAME, row_number, field, "Kolom wajib tidak boleh kosong."))

        email = row["email"].strip().lower()
        if email:
            self._validate_email_value(email, TEACHER_SHEET_NAME, row_number, errors)
            self._track_email_conflict(
                email,
                TEACHER_SHEET_NAME,
                row_number,
                errors,
                existing_emails=existing_emails,
                seen_emails=seen_emails,
            )

        nip = row["nip"].strip()
        if nip:
            if nip in existing_nips:
                errors.append(self._sheet_error(TEACHER_SHEET_NAME, row_number, "nip", "NIP sudah terdaftar."))
            elif nip in seen_nips:
                errors.append(
                    self._sheet_error(
                        TEACHER_SHEET_NAME,
                        row_number,
                        "nip",
                        f"NIP duplikat dengan baris {seen_nips[nip]}.",
                    )
                )
            else:
                seen_nips[nip] = row_number

        homeroom_class = None
        wali_kelas = row["wali_kelas"].strip()
        if wali_kelas:
            homeroom_class = self._resolve_class_name(
                wali_kelas,
                sheet_name=TEACHER_SHEET_NAME,
                row_number=row_number,
                field="wali_kelas",
                errors=errors,
                class_lookup=class_lookup,
            )
            if homeroom_class is not None:
                if wali_kelas in seen_homeroom_classes:
                    errors.append(
                        self._sheet_error(
                            TEACHER_SHEET_NAME,
                            row_number,
                            "wali_kelas",
                            f"Kelas wali duplikat dengan baris {seen_homeroom_classes[wali_kelas]}.",
                        )
                    )
                else:
                    seen_homeroom_classes[wali_kelas] = row_number

        assignments: list[dict[str, Any]] = []
        assignment_scopes: set[tuple[int, int]] = set()
        raw_assignments = row["kelas_mapel_dipegang"].strip()
        if raw_assignments:
            parsed_items = [part.strip() for part in raw_assignments.split(";")]
            if any(not item for item in parsed_items):
                errors.append(
                    self._sheet_error(
                        TEACHER_SHEET_NAME,
                        row_number,
                        "kelas_mapel_dipegang",
                        "Format assignment tidak valid. Gunakan kelas|mapel; kelas|mapel.",
                    )
                )
            for item in [part for part in parsed_items if part]:
                if "|" not in item:
                    errors.append(
                        self._sheet_error(
                            TEACHER_SHEET_NAME,
                            row_number,
                            "kelas_mapel_dipegang",
                            f"Format assignment tidak valid: {item}. Gunakan kelas|mapel.",
                        )
                    )
                    continue
                class_name, subject_name = [part.strip() for part in item.split("|", 1)]
                if not class_name or not subject_name:
                    errors.append(
                        self._sheet_error(
                            TEACHER_SHEET_NAME,
                            row_number,
                            "kelas_mapel_dipegang",
                            f"Format assignment tidak valid: {item}. Gunakan kelas|mapel.",
                        )
                    )
                    continue
                school_class = self._resolve_class_name(
                    class_name,
                    sheet_name=TEACHER_SHEET_NAME,
                    row_number=row_number,
                    field="kelas_mapel_dipegang",
                    errors=errors,
                    class_lookup=class_lookup,
                    item=item,
                )
                subject = self._resolve_subject_name(
                    subject_name,
                    sheet_name=TEACHER_SHEET_NAME,
                    row_number=row_number,
                    field="kelas_mapel_dipegang",
                    errors=errors,
                    subject_lookup=subject_lookup,
                    item=item,
                )
                if school_class is None or subject is None:
                    continue
                scope = (school_class.id, subject.id)
                if scope in assignment_scopes:
                    errors.append(
                        self._sheet_error(
                            TEACHER_SHEET_NAME,
                            row_number,
                            "kelas_mapel_dipegang",
                            f"Assignment duplikat dalam baris yang sama: {item}.",
                        )
                    )
                    continue
                if scope not in class_subject_scopes:
                    errors.append(
                        self._sheet_error(
                            TEACHER_SHEET_NAME,
                            row_number,
                            "kelas_mapel_dipegang",
                            f"Mapel {subject.name} tidak tersedia untuk kelas {school_class.name}.",
                        )
                    )
                    continue
                assignment_scopes.add(scope)
                assignments.append(
                    {
                        "class_id": school_class.id,
                        "subject_id": subject.id,
                        "academic_year_id": school_class.academic_year_id,
                        "raw": item,
                    }
                )

        if errors:
            return errors, None
        return (
            errors,
            {
                "name": row["name"].strip(),
                "email": email,
                "password": row["password"],
                "nip": nip,
                "wali_kelas_id": homeroom_class.id if homeroom_class is not None else None,
                "assignments": assignments,
            },
        )

    def _validate_student_import_row(
        self,
        row_number: int,
        row: dict[str, str],
        *,
        existing_emails: set[str],
        existing_nis: set[str],
        class_lookup: dict[str, list[SchoolClass]],
        seen_emails: dict[str, tuple[str, int]],
        seen_nis: dict[str, int],
    ) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
        errors: list[dict[str, Any]] = []
        for field in ("name", "email", "password", "nis", "class"):
            if not row[field].strip():
                errors.append(self._sheet_error(STUDENT_SHEET_NAME, row_number, field, "Kolom wajib tidak boleh kosong."))

        email = row["email"].strip().lower()
        if email:
            self._validate_email_value(email, STUDENT_SHEET_NAME, row_number, errors)
            self._track_email_conflict(
                email,
                STUDENT_SHEET_NAME,
                row_number,
                errors,
                existing_emails=existing_emails,
                seen_emails=seen_emails,
            )

        nis = row["nis"].strip()
        if nis:
            if nis in existing_nis:
                errors.append(self._sheet_error(STUDENT_SHEET_NAME, row_number, "nis", "NIS sudah terdaftar."))
            elif nis in seen_nis:
                errors.append(
                    self._sheet_error(
                        STUDENT_SHEET_NAME,
                        row_number,
                        "nis",
                        f"NIS duplikat dengan baris {seen_nis[nis]}.",
                    )
                )
            else:
                seen_nis[nis] = row_number

        school_class = None
        class_name = row["class"].strip()
        if class_name:
            school_class = self._resolve_class_name(
                class_name,
                sheet_name=STUDENT_SHEET_NAME,
                row_number=row_number,
                field="class",
                errors=errors,
                class_lookup=class_lookup,
            )

        if errors:
            return errors, None
        return (
            errors,
            {
                "name": row["name"].strip(),
                "email": email,
                "password": row["password"],
                "nis": nis,
                "class_id": school_class.id,
            },
        )

    @staticmethod
    def _sheet_error(sheet_name: str, row_number: int, field: str, message: str) -> dict[str, Any]:
        return {"sheet": sheet_name, "row": row_number, "field": field, "message": message}

    @staticmethod
    def _validate_email_value(
        email: str,
        sheet_name: str,
        row_number: int,
        errors: list[dict[str, Any]],
    ) -> None:
        try:
            email_adapter.validate_python(email)
        except Exception:
            errors.append(MvpService._sheet_error(sheet_name, row_number, "email", "Format email tidak valid."))

    @staticmethod
    def _track_email_conflict(
        email: str,
        sheet_name: str,
        row_number: int,
        errors: list[dict[str, Any]],
        *,
        existing_emails: set[str],
        seen_emails: dict[str, tuple[str, int]],
    ) -> None:
        if email in existing_emails:
            errors.append(MvpService._sheet_error(sheet_name, row_number, "email", "Email sudah terdaftar."))
            return
        if email in seen_emails:
            previous_sheet, previous_row = seen_emails[email]
            errors.append(
                MvpService._sheet_error(
                    sheet_name,
                    row_number,
                    "email",
                    f"Email duplikat dengan sheet {previous_sheet} baris {previous_row}.",
                )
            )
            return
        seen_emails[email] = (sheet_name, row_number)

    @staticmethod
    def _resolve_class_name(
        class_name: str,
        *,
        sheet_name: str,
        row_number: int,
        field: str,
        errors: list[dict[str, Any]],
        class_lookup: dict[str, list[SchoolClass]],
        item: str | None = None,
    ) -> SchoolClass | None:
        matches = class_lookup.get(class_name, [])
        if not matches:
            message = f"Kelas tidak ditemukan: {class_name}."
            if item:
                message = f"Kelas untuk assignment tidak ditemukan: {item}."
            errors.append(MvpService._sheet_error(sheet_name, row_number, field, message))
            return None
        if len(matches) > 1:
            message = f"Nama kelas ambigu: {class_name}."
            if item:
                message = f"Nama kelas ambigu pada assignment: {item}."
            errors.append(MvpService._sheet_error(sheet_name, row_number, field, message))
            return None
        return matches[0]

    @staticmethod
    def _resolve_subject_name(
        subject_name: str,
        *,
        sheet_name: str,
        row_number: int,
        field: str,
        errors: list[dict[str, Any]],
        subject_lookup: dict[str, list[Subject]],
        item: str | None = None,
    ) -> Subject | None:
        matches = subject_lookup.get(subject_name, [])
        if not matches:
            message = f"Mapel tidak ditemukan: {subject_name}."
            if item:
                message = f"Mapel untuk assignment tidak ditemukan: {item}."
            errors.append(MvpService._sheet_error(sheet_name, row_number, field, message))
            return None
        if len(matches) > 1:
            message = f"Nama mapel ambigu: {subject_name}."
            if item:
                message = f"Nama mapel ambigu pada assignment: {item}."
            errors.append(MvpService._sheet_error(sheet_name, row_number, field, message))
            return None
        return matches[0]

    async def _create_school_user_import_rows(
        self,
        *,
        admin_payloads: list[dict[str, Any]],
        teacher_payloads: list[dict[str, Any]],
        student_payloads: list[dict[str, Any]],
    ) -> int:
        created_count = 0
        try:
            for payload in admin_payloads:
                self.session.add(
                    User(
                        name=payload["name"],
                        email=payload["email"],
                        password_hash=hash_password(payload["password"]),
                        role=UserRole.ADMIN,
                    )
                )
                created_count += 1

            for payload in teacher_payloads:
                user = User(
                    name=payload["name"],
                    email=payload["email"],
                    password_hash=hash_password(payload["password"]),
                    role=UserRole.TEACHER,
                )
                teacher = Teacher(
                    user=user,
                    nip=payload["nip"],
                )
                self.session.add(teacher)
                await self.session.flush()
                if payload["wali_kelas_id"] is not None:
                    school_class = await self.session.get(SchoolClass, payload["wali_kelas_id"])
                    if school_class is None or school_class.deleted_at is not None:
                        raise NotFoundError("Kelas wali tidak ditemukan saat proses import.")
                    school_class.homeroom_teacher_id = teacher.id
                for assignment in payload["assignments"]:
                    self.session.add(
                        TeachingAssignment(
                            teacher_id=teacher.id,
                            class_id=assignment["class_id"],
                            subject_id=assignment["subject_id"],
                            academic_year_id=assignment["academic_year_id"],
                        )
                    )
                created_count += 1

            for payload in student_payloads:
                user = User(
                    name=payload["name"],
                    email=payload["email"],
                    password_hash=hash_password(payload["password"]),
                    role=UserRole.STUDENT,
                )
                self.session.add(
                    Student(
                        user=user,
                        nis=payload["nis"],
                        class_id=payload["class_id"],
                    )
                )
                created_count += 1

            await self.session.commit()
        except Exception:
            await self.session.rollback()
            raise
        return created_count

    async def _build_class_lookup(self) -> dict[str, list[SchoolClass]]:
        classes = (
            await self.session.scalars(
                select(SchoolClass).where(SchoolClass.deleted_at.is_(None))
            )
        ).all()
        lookup: dict[str, list[SchoolClass]] = {}
        for school_class in classes:
            lookup.setdefault(school_class.name, []).append(school_class)
        return lookup

    async def _build_subject_lookup(self) -> dict[str, list[Subject]]:
        subjects = (
            await self.session.scalars(
                select(Subject).where(Subject.deleted_at.is_(None))
            )
        ).all()
        lookup: dict[str, list[Subject]] = {}
        for subject in subjects:
            lookup.setdefault(subject.name, []).append(subject)
        return lookup

    async def _build_class_subject_scope_set(self) -> set[tuple[int, int]]:
        rows = (
            await self.session.scalars(
                select(ClassSubject).where(ClassSubject.deleted_at.is_(None))
            )
        ).all()
        return {(row.class_id, row.subject_id) for row in rows}

    async def list_admin_subjects(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        sort_by: str | None = None,
        sort_direction: str = "asc",
    ) -> dict[str, Any]:
        assigned_class_count = func.count(ClassSubject.id).label("assigned_class_count")
        stmt = (
            select(Subject, assigned_class_count)
            .outerjoin(
                ClassSubject,
                and_(
                    ClassSubject.subject_id == Subject.id,
                    ClassSubject.deleted_at.is_(None),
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
        subject = await self._require_subject(subject_id)
        assigned_rows = (
            await self.session.execute(
                select(SchoolClass.id, SchoolClass.name)
                .join(ClassSubject, ClassSubject.class_id == SchoolClass.id)
                .where(
                    ClassSubject.subject_id == subject_id,
                    ClassSubject.deleted_at.is_(None),
                    SchoolClass.deleted_at.is_(None),
                )
                .order_by(asc(SchoolClass.name))
            )
        ).all()
        return {
            **self._serialize_subject_row(subject, assigned_class_count=len(assigned_rows)),
            "assigned_class_ids": [row.id for row in assigned_rows],
            "assigned_classes": [{"id": row.id, "name": row.name} for row in assigned_rows],
        }

    async def create_subject(
        self,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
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
        subject = await self._require_subject(subject_id)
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

    async def activate_academic_year(
        self,
        year_id: int,
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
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

    async def list_student_subjects(self, current_user: CurrentUser) -> list[dict[str, Any]]:
        student = await self._student_for_user(current_user.id)
        rows = (
            await self.session.scalars(
                select(Subject)
                .join(ClassSubject, ClassSubject.subject_id == Subject.id)
                .where(ClassSubject.class_id == student.class_id)
                .order_by(asc(Subject.name))
            )
        ).all()
        return [row_to_dict(row) for row in rows]

    async def create_class_subject(
        self,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        await self._require_class(values["class_id"])
        await self._require_subject(values["subject_id"])
        existing = await self.session.scalar(
            select(ClassSubject).where(
                ClassSubject.class_id == values["class_id"],
                ClassSubject.subject_id == values["subject_id"],
            )
        )
        if existing is None:
            data = await self.create_row(ClassSubject, values)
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
        await self._require_subject(subject_id)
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
        active_rows = {row.class_id: row for row in assignment_rows if row.deleted_at is None}
        archived_rows = {row.class_id: row for row in assignment_rows if row.deleted_at is not None}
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
                self.session.add(ClassSubject(class_id=class_id, subject_id=subject_id))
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

    async def create_teaching_assignment(
        self,
        values: dict[str, Any],
        actor: CurrentUser | None = None,
    ) -> dict[str, Any]:
        await self._validate_teaching_assignment_scope(
            values["teacher_id"],
            values["class_id"],
            values["subject_id"],
            values.get("academic_year_id"),
        )
        data = await self.create_row(TeachingAssignment, values)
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
        assignment = await self.session.get(TeachingAssignment, assignment_id)
        if assignment is None:
            raise NotFoundError("Assignment tidak ditemukan.")
        next_values = {
            "teacher_id": values.get("teacher_id") or assignment.teacher_id,
            "class_id": values.get("class_id") or assignment.class_id,
            "subject_id": values.get("subject_id") or assignment.subject_id,
            "academic_year_id": values.get("academic_year_id") or assignment.academic_year_id,
        }
        await self._validate_teaching_assignment_scope(
            next_values["teacher_id"],
            next_values["class_id"],
            next_values["subject_id"],
            next_values["academic_year_id"],
            assignment_id=assignment_id,
        )
        data = await self.update_row(TeachingAssignment, assignment_id, values)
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
        data = await self.delete_row(TeachingAssignment, assignment_id)
        await self._write_audit_log(
            user_id=actor.id if actor else None,
            action="DELETE_TEACHING_ASSIGNMENT",
            target_type="teaching_assignments",
            target_id=assignment_id,
        )
        return data

    async def list_teacher_modules(
        self,
        current_user: CurrentUser,
        *,
        page: int = 1,
        page_size: int = 20,
        class_id: int | None = None,
        subject_id: int | None = None,
        status: ModuleStatus | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        teacher = await self._teacher_for_user(current_user.id)
        return await self._list_modules(
            teacher_id=teacher.id,
            page=page,
            page_size=page_size,
            class_id=class_id,
            subject_id=subject_id,
            status=status,
            start_date=start_date,
            end_date=end_date,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def list_admin_modules(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        class_id: int | None = None,
        subject_id: int | None = None,
        status: ModuleStatus | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        return await self._list_modules(
            page=page,
            page_size=page_size,
            class_id=class_id,
            subject_id=subject_id,
            status=status,
            start_date=start_date,
            end_date=end_date,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def create_module_for_teacher(
        self,
        current_user: CurrentUser,
        values: dict[str, Any],
        *,
        filename: str,
        content: bytes,
        content_type: str,
    ) -> dict[str, Any]:
        teacher = await self._teacher_for_user(current_user.id)
        await self._validate_teaching_assignment_scope(teacher.id, values["class_id"], values["subject_id"])
        stored_file = await self.storage.save_module(filename, content, content_type)
        try:
            module = LearningModule(
                teacher_id=teacher.id,
                class_id=values["class_id"],
                subject_id=values["subject_id"],
                title=values["title"],
                description=values.get("description"),
                file_path=stored_file.file_path,
                original_filename=stored_file.original_filename,
                stored_filename=stored_file.stored_filename,
                file_size=stored_file.file_size,
                mime_type=stored_file.mime_type,
                status=ModuleStatus.PUBLISHED,
                processing_status=ModuleProcessingStatus.PENDING.value,
                processing_error=None,
                processed_at=None,
                chunk_count=0,
                rejection_reason=None,
            )
            self.session.add(module)
            await self._commit()
            await self.session.refresh(module)
        except Exception:
            await self.session.rollback()
            await self.storage.delete_module(stored_file.file_path)
            raise
        data = self._serialize_module(module)
        await self._write_audit_log(
            user_id=current_user.id,
            action="UPLOAD_MODULE",
            target_type="modules",
            target_id=module.id,
            description=f"Upload modul {module.title}; processing dijalankan di background.",
        )
        return data

    @staticmethod
    async def process_module_background(module_id: int, force_reindex: bool = False) -> None:
        factory = get_session_factory()
        async with factory() as session:
            service = MvpService(session)
            try:
                await service.process_module(module_id, force_reindex=force_reindex)
            except Exception as exc:
                logger.exception(
                    "Background processing modul gagal: module_id=%s force_reindex=%s error=%s",
                    module_id,
                    force_reindex,
                    exc.__class__.__name__,
                )
                await session.rollback()

    async def get_teacher_module(self, current_user: CurrentUser, module_id: int) -> dict[str, Any]:
        module = await self._get_owned_module(current_user, module_id)
        return self._serialize_module(module)

    async def get_admin_module(self, module_id: int) -> dict[str, Any]:
        module = await self._require_module(module_id)
        return self._serialize_module(module)

    async def update_teacher_module(
        self,
        current_user: CurrentUser,
        module_id: int,
        values: dict[str, Any],
        *,
        filename: str | None = None,
        content: bytes | None = None,
        content_type: str | None = None,
    ) -> dict[str, Any]:
        module = await self._get_owned_module(current_user, module_id)
        old_file_path = module.file_path
        for field in ("title", "description"):
            if values.get(field) is not None:
                setattr(module, field, values[field])
        if values.get("status") is not None:
            module.status = values["status"]

        new_file = None
        if filename is not None and content is not None and content_type is not None:
            new_file = await self.storage.save_module(filename, content, content_type)
            module.file_path = new_file.file_path
            module.original_filename = new_file.original_filename
            module.stored_filename = new_file.stored_filename
            module.file_size = new_file.file_size
            module.mime_type = new_file.mime_type
            module.processing_status = ModuleProcessingStatus.PENDING.value
            module.processing_error = None
            module.processed_at = None
            module.chunk_count = 0
        try:
            await self._commit()
            await self.session.refresh(module)
        except Exception:
            await self.session.rollback()
            if new_file is not None:
                await self.storage.delete_module(new_file.file_path)
            raise
        if new_file is not None and old_file_path != new_file.file_path:
            await self.storage.delete_module(old_file_path)
        data = self._serialize_module(module)
        await self._write_audit_log(
            user_id=current_user.id,
            action="UPDATE_MODULE",
            target_type="modules",
            target_id=module_id,
        )
        return data

    async def delete_teacher_module(self, current_user: CurrentUser, module_id: int) -> dict[str, Any]:
        module = await self._get_owned_module(current_user, module_id)
        file_path = module.file_path
        await self.session.execute(
            delete(ModuleChunk)
            .where(ModuleChunk.module_id == module_id)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(LearningModule)
            .where(LearningModule.id == module_id)
            .execution_options(synchronize_session=False)
        )
        await self._commit()
        if file_path:
            await self.storage.delete_module(file_path)
        await self._write_audit_log(
            user_id=current_user.id,
            action="DELETE_MODULE",
            target_type="modules",
            target_id=module_id,
        )
        return {"deleted": True, "id": module_id}

    async def archive_module(self, module_id: int, actor: CurrentUser) -> dict[str, Any]:
        module = await self._require_module(module_id)
        module.status = ModuleStatus.ARCHIVED
        await self._commit()
        await self.session.refresh(module)
        await self._write_audit_log(
            user_id=actor.id,
            action="ARCHIVE_MODULE",
            target_type="modules",
            target_id=module_id,
        )
        return self._serialize_module(module)

    async def process_module(self, module_id: int, force_reindex: bool = False) -> dict[str, Any]:
        module = await self._require_module(module_id)
        if not force_reindex and await self.session.scalar(
            select(ModuleChunk.id).where(ModuleChunk.module_id == module.id)
        ):
            raise ConflictError("Modul sudah pernah diproses. Gunakan force_reindex.")
        await self._update_module_processing_state(
            module.id,
            status=ModuleProcessingStatus.PROCESSING,
            processing_error=None,
            processed_at=None,
            chunk_count=0 if force_reindex else module.chunk_count,
        )
        try:
            created = await self._process_module_entity(module, force_reindex=force_reindex)
            await self._update_module_processing_state(
                module.id,
                status=ModuleProcessingStatus.PROCESSED,
                processing_error=None,
                processed_at=datetime.now(UTC),
                chunk_count=len(created),
            )
            return {"processed_chunks": len(created), "module_id": module_id}
        except Exception as exc:
            await self.session.rollback()
            await self._update_module_processing_state(
                module.id,
                status=ModuleProcessingStatus.FAILED,
                processing_error=self._processing_error_message(exc),
                processed_at=None,
            )
            raise

    async def list_module_chunks(self, module_id: int) -> list[dict[str, Any]]:
        rows = (
            await self.session.scalars(
                select(ModuleChunk).where(ModuleChunk.module_id == module_id).order_by(asc(ModuleChunk.page_number))
            )
        ).all()
        return [row_to_dict(row) for row in rows]

    async def create_chat_session(
        self,
        current_user: CurrentUser,
        values: dict[str, Any],
    ) -> dict[str, Any]:
        student = await self._student_for_user(current_user.id)
        await self._ensure_subject_available(student.class_id, values["subject_id"])
        active_year = await self.session.scalar(select(AcademicYear).where(AcademicYear.is_active.is_(True)))
        if active_year is None:
            raise ConflictError("Tahun ajaran aktif belum tersedia.")
        chat_session = ChatSession(
            student_id=student.id,
            class_id=student.class_id,
            subject_id=values["subject_id"],
            academic_year_id=active_year.id,
            title=values.get("title") or "Sesi Chat Baru",
        )
        self.session.add(chat_session)
        await self._commit()
        await self.session.refresh(chat_session)
        await self._write_audit_log(
            user_id=current_user.id,
            action="CREATE_CHAT_SESSION",
            target_type="chat_sessions",
            target_id=chat_session.id,
        )
        return row_to_dict(chat_session)

    async def list_my_chat_sessions(self, current_user: CurrentUser) -> list[dict[str, Any]]:
        student = await self._student_for_user(current_user.id)
        rows = (
            await self.session.scalars(
                select(ChatSession)
                .where(ChatSession.student_id == student.id)
                .order_by(desc(ChatSession.updated_at))
            )
        ).all()
        return [row_to_dict(row) for row in rows]

    async def get_chat_session(self, current_user: CurrentUser, session_id: int) -> dict[str, Any]:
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
        session_id: int,
        message: str,
        *,
        request_path: str = "/api/student/chat-sessions/{id}/messages",
    ) -> dict[str, Any]:
        normalized_message = message.strip()
        if not normalized_message:
            raise BadRequestError("Pesan wajib diisi.")
        student = await self._student_for_user(current_user.id)
        chat_session = await self.session.get(ChatSession, session_id)
        if chat_session is None or chat_session.student_id != student.id:
            raise NotFoundError("Sesi chat tidak ditemukan.")

        if normalized_message:
            moderation = self._moderate_question(normalized_message)
        else:
            moderation = None
        if moderation is not None:
            await self._log_moderation_violation(
                current_user=current_user,
                question=normalized_message,
                violation_type=moderation["type"],
                reason=moderation["reason"],
                path=request_path,
            )
            raise ForbiddenError(moderation["reason"])

        await self._consume_chat_limit(student.id)
        contexts = await self._retrieve_context(
            chat_session.class_id,
            chat_session.subject_id,
            normalized_message,
        )
        
        answer = None
        answer_tokens = 0
        
        if contexts:
            answer, answer_tokens = await self._generate_ai_answer(
                normalized_message or "Tolong bantu jelaskan isi file PDF ini.",
                contexts,
            )
        else:
            answer = "Materi belum tersedia atau belum ditemukan dalam modul pembelajaran yang relevan."
            answer_tokens = 0

        user_message = ChatMessage(
            chat_session_id=session_id,
            sender_type=MessageSenderType.STUDENT,
            message=normalized_message,
            token_used=None,
        )
        ai_message = ChatMessage(
            chat_session_id=session_id,
            sender_type=MessageSenderType.AI,
            message=answer,
            token_used=answer_tokens,  # ✅ NOW TRACKED
        )
        self.session.add_all([user_message, ai_message])
        await self._commit()
        await self._write_audit_log(
            user_id=current_user.id,
            action="SEND_CHAT_MESSAGE",
            target_type="chat_sessions",
            target_id=session_id,
        )
        return {
            "question": row_to_dict(user_message),
            "answer": row_to_dict(ai_message),
            "context_count": len(contexts),
        }

    async def get_my_chat_limit(self, current_user: CurrentUser) -> dict[str, Any]:
        student = await self._student_for_user(current_user.id)
        limit = await self._get_or_create_limit(student.id, date.today())
        return row_to_dict(limit) | {"remaining": max(limit.limit_count - limit.used_count, 0)}

    async def list_chat_limits(self, *, page: int = 1, page_size: int = 20) -> dict[str, Any]:
        stmt = select(ChatLimit).options(selectinload(ChatLimit.student)).order_by(desc(ChatLimit.date))
        total = await self.session.scalar(select(func.count()).select_from(ChatLimit)) or 0
        rows = (await self.session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()
        return {
            "items": [row_to_dict(row) | {"remaining": max(row.limit_count - row.used_count, 0)} for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def list_admin_chat_history(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        student_id: int | None = None,
        class_id: int | None = None,
        subject_id: int | None = None,
        teacher_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        search: str | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        filters = self._build_chat_history_filters(
            student_id=student_id,
            class_id=class_id,
            subject_id=subject_id,
            start_date=start_date,
            end_date=end_date,
        )
        stmt = select(ChatSession).options(
            selectinload(ChatSession.messages),
            selectinload(ChatSession.subject),
            selectinload(ChatSession.school_class),
            selectinload(ChatSession.student).selectinload(Student.user),
        )
        if filters:
            stmt = stmt.where(*filters)
        if teacher_id is not None:
            teacher_scope = await self._teacher_scope_conditions(teacher_id)
            if not teacher_scope:
                return {"items": [], "total": 0, "page": page, "page_size": page_size}
            stmt = stmt.where(or_(*teacher_scope))
        stmt = self._apply_chat_search(stmt, search)
        return await self._paginate_chat_sessions(
            stmt,
            page=page,
            page_size=page_size,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def list_teacher_chat_history(
        self,
        current_user: CurrentUser,
        *,
        page: int = 1,
        page_size: int = 20,
        class_id: int | None = None,
        subject_id: int | None = None,
        student_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        search: str | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        teacher = await self._teacher_for_user(current_user.id)
        scope = await self._teacher_scope_conditions(teacher.id)
        if not scope:
            return {"items": [], "total": 0, "page": page, "page_size": page_size}
        filters = [or_(*scope), *self._build_chat_history_filters(
            student_id=student_id,
            class_id=class_id,
            subject_id=subject_id,
            start_date=start_date,
            end_date=end_date,
        )]
        stmt = select(ChatSession).options(
            selectinload(ChatSession.messages),
            selectinload(ChatSession.subject),
            selectinload(ChatSession.school_class),
            selectinload(ChatSession.student).selectinload(Student.user),
        ).where(*filters)
        stmt = self._apply_chat_search(stmt, search)
        return await self._paginate_chat_sessions(
            stmt,
            page=page,
            page_size=page_size,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def list_student_chat_history(
        self,
        current_user: CurrentUser,
        *,
        page: int = 1,
        page_size: int = 20,
        subject_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        search: str | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        student = await self._student_for_user(current_user.id)
        filters = [ChatSession.student_id == student.id, *self._build_chat_history_filters(
            subject_id=subject_id,
            start_date=start_date,
            end_date=end_date,
        )]
        stmt = select(ChatSession).options(
            selectinload(ChatSession.messages),
            selectinload(ChatSession.subject),
            selectinload(ChatSession.school_class),
            selectinload(ChatSession.student).selectinload(Student.user),
        ).where(*filters)
        stmt = self._apply_chat_search(stmt, search)
        return await self._paginate_chat_sessions(
            stmt,
            page=page,
            page_size=page_size,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def preview_migration(
        self,
        from_class_id: int,
        to_class_id: int,
        mode: MigrationMode,
        student_ids: list[int],
    ) -> list[dict[str, Any]]:
        if from_class_id == to_class_id:
            raise BadRequestError("Kelas asal dan tujuan tidak boleh sama.")
        await self._require_class(from_class_id)
        await self._require_class(to_class_id)
        stmt = select(Student).where(Student.class_id == from_class_id).options(selectinload(Student.user))
        if mode == MigrationMode.SELECTED:
            if not student_ids:
                raise BadRequestError("student_ids wajib diisi untuk mode selected.")
            stmt = stmt.where(Student.id.in_(student_ids))
        elif mode == MigrationMode.EXCLUDE and student_ids:
            stmt = stmt.where(Student.id.not_in(student_ids))
        rows = (await self.session.scalars(stmt)).all()
        return [self._serialize_student(row) for row in rows]

    async def confirm_migration(
        self,
        current_user: CurrentUser,
        values: dict[str, Any],
    ) -> dict[str, Any]:
        students = await self.preview_migration(
            values["from_class_id"],
            values["to_class_id"],
            values["mode"],
            values.get("student_ids", []),
        )
        migrated_count = 0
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
            migrated_count += 1
        await self._commit()
        await self._write_audit_log(
            user_id=current_user.id,
            action="CLASS_MIGRATION",
            target_type="class_migrations",
            description=f"Migrasi {migrated_count} siswa",
        )
        return {"migrated_count": migrated_count}

    async def list_class_migrations(self, *, page: int = 1, page_size: int = 20) -> dict[str, Any]:
        stmt = select(ClassMigration).order_by(desc(ClassMigration.created_at))
        total = await self.session.scalar(select(func.count()).select_from(ClassMigration)) or 0
        rows = (await self.session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()
        return {"items": [row_to_dict(row) for row in rows], "total": total, "page": page, "page_size": page_size}

    async def create_chat_history_export(
        self,
        current_user: CurrentUser,
        filters: dict[str, Any],
    ) -> dict[str, Any]:
        scoped_data = await self._history_for_export(current_user, filters)
        export_dir = Path("exports")
        export_dir.mkdir(parents=True, exist_ok=True)
        file_path = export_dir / f"chat-history-{datetime.now(UTC).strftime('%Y%m%d%H%M%S')}.pdf"
        self._write_pdf(file_path, scoped_data["items"])
        log = ExportLog(
            user_id=current_user.id,
            export_type=ExportType.CHAT_HISTORY_PDF,
            filter_payload=filters,
            file_url=str(file_path),
        )
        self.session.add(log)
        await self._commit()
        await self._write_audit_log(
            user_id=current_user.id,
            action="EXPORT_CHAT_HISTORY",
            target_type="export_logs",
            target_id=log.id,
        )
        return row_to_dict(log) | {"exported_count": len(scoped_data["items"])}

    async def dashboard_summary(self, current_user: CurrentUser) -> dict[str, Any]:
        if current_user.role == UserRole.ADMIN:
            return await self._admin_dashboard()
        if current_user.role == UserRole.TEACHER:
            return await self._teacher_dashboard(current_user)
        return await self._student_dashboard(current_user)

    async def list_audit_logs(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        user_id: int | None = None,
        role: UserRole | None = None,
        action: str | None = None,
        target_type: str | None = None,
        target_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        stmt = select(AuditLog).join(User, AuditLog.user_id == User.id, isouter=True).order_by(desc(AuditLog.created_at))
        count_stmt = select(func.count()).select_from(AuditLog).join(User, AuditLog.user_id == User.id, isouter=True)
        filters = []
        if user_id is not None:
            filters.append(AuditLog.user_id == user_id)
        if role is not None:
            filters.append(User.role == role)
        if action:
            filters.append(AuditLog.action.ilike(f"%{action}%"))
        if target_type:
            filters.append(AuditLog.target_type == target_type)
        if target_id is not None:
            filters.append(AuditLog.target_id == target_id)
        if start_date is not None:
            filters.append(AuditLog.created_at >= start_date)
        if end_date is not None:
            filters.append(AuditLog.created_at < datetime.combine(end_date, datetime.max.time(), tzinfo=UTC))
        if filters:
            stmt = stmt.where(*filters)
            count_stmt = count_stmt.where(*filters)
        stmt = self._apply_sorting(stmt, AuditLog, sort_by, sort_direction)
        total = await self.session.scalar(count_stmt) or 0
        rows = (await self.session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()
        return {"items": [row_to_dict(row) for row in rows], "total": total, "page": page, "page_size": page_size}

    async def check_moderation(self, question: str, current_user: CurrentUser | None = None) -> dict[str, Any]:
        result = self._moderate_question(question)
        if result is None:
            return {"allowed": True, "reason": None}
        if current_user is not None:
            await self._log_moderation_violation(
                current_user=current_user,
                question=question,
                violation_type=result["type"],
                reason=result["reason"],
                path="/api/moderation/check",
            )
        return {"allowed": False, "reason": result["reason"], "violation_type": result["type"]}

    async def list_moderation_violations(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
    ) -> dict[str, Any]:
        stmt = select(ModerationViolation).order_by(desc(ModerationViolation.created_at))
        total = await self.session.scalar(select(func.count()).select_from(ModerationViolation)) or 0
        rows = (await self.session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()
        return {"items": [row_to_dict(row) for row in rows], "total": total, "page": page, "page_size": page_size}

    async def authorize_module_download(self, current_user: CurrentUser, module_id: int) -> dict[str, str]:
        module = await self._require_module(module_id)
        if current_user.role == UserRole.ADMIN:
            return {"file_path": module.file_path, "mime_type": module.mime_type}
        if current_user.role == UserRole.TEACHER:
            teacher = await self._teacher_for_user(current_user.id)
            if module.teacher_id != teacher.id:
                raise ForbiddenError("Guru hanya dapat mengunduh modul miliknya sendiri.")
            return {"file_path": module.file_path, "mime_type": module.mime_type}
        raise ForbiddenError("Siswa tidak memiliki akses unduh modul.")

    async def _student_for_user(self, user_id: int) -> Student:
        student = await self.session.scalar(
            select(Student)
            .join(User, Student.user_id == User.id)
            .where(Student.user_id == user_id, Student.deleted_at.is_(None), User.is_active.is_(True))
        )
        if student is None:
            raise ForbiddenError("User bukan siswa aktif.")
        return student

    async def _teacher_for_user(self, user_id: int) -> Teacher:
        teacher = await self.session.scalar(
            select(Teacher)
            .join(User, Teacher.user_id == User.id)
            .where(Teacher.user_id == user_id, Teacher.deleted_at.is_(None), User.is_active.is_(True))
        )
        if teacher is None:
            raise ForbiddenError("User bukan guru aktif.")
        return teacher

    async def _require_class(self, class_id: int) -> SchoolClass:
        school_class = await self.session.get(SchoolClass, class_id)
        if school_class is None or school_class.deleted_at is not None:
            raise NotFoundError("Kelas tidak ditemukan.")
        return school_class

    async def _require_subject(self, subject_id: int) -> Subject:
        subject = await self.session.get(Subject, subject_id)
        if subject is None or subject.deleted_at is not None:
            raise NotFoundError("Mata pelajaran tidak ditemukan.")
        return subject

    def _normalize_subject_values(self, values: dict[str, Any], *, partial: bool = False) -> dict[str, Any]:
        normalized: dict[str, Any] = {}
        if not partial or "name" in values:
            name = str(values.get("name") or "").strip()
            if not name:
                raise BadRequestError("Nama mata pelajaran wajib diisi.")
            normalized["name"] = name
        if "code" in values or not partial:
            raw_code = values.get("code")
            code = str(raw_code).strip().upper() if raw_code is not None and str(raw_code).strip() else None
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
        if name is not None:
            filters = [Subject.name == name, Subject.deleted_at.is_(None)]
            if exclude_subject_id is not None:
                filters.append(Subject.id != exclude_subject_id)
            existing_name = await self.session.scalar(select(Subject.id).where(*filters))
            if existing_name is not None:
                raise ConflictError("Nama mata pelajaran sudah digunakan.")
        if code is not None:
            filters = [
                Subject.code == code,
                Subject.deleted_at.is_(None),
            ]
            if exclude_subject_id is not None:
                filters.append(Subject.id != exclude_subject_id)
            existing_code = await self.session.scalar(select(Subject.id).where(*filters))
            if existing_code is not None:
                raise ConflictError("Kode mata pelajaran sudah digunakan.")

    async def _require_module(self, module_id: int) -> LearningModule:
        module = await self.session.get(LearningModule, module_id)
        if module is None or module.deleted_at is not None:
            raise NotFoundError("Modul tidak ditemukan.")
        return module

    async def _get_owned_module(self, current_user: CurrentUser, module_id: int) -> LearningModule:
        teacher = await self._teacher_for_user(current_user.id)
        module = await self._require_module(module_id)
        if module.teacher_id != teacher.id:
            raise ForbiddenError("Guru hanya dapat mengakses modul miliknya sendiri.")
        return module

    async def _ensure_subject_available(self, class_id: int, subject_id: int) -> None:
        exists = await self.session.scalar(
            select(ClassSubject.id).where(
                ClassSubject.class_id == class_id,
                ClassSubject.subject_id == subject_id,
                ClassSubject.deleted_at.is_(None),
            )
        )
        if exists is None:
            raise ForbiddenError("Mata pelajaran tidak tersedia untuk kelas siswa.")

    async def _validate_teaching_assignment_scope(
        self,
        teacher_id: int,
        class_id: int,
        subject_id: int,
        academic_year_id: int | None = None,
        assignment_id: int | None = None,
    ) -> None:
        await self._ensure_subject_available(class_id, subject_id)
        teacher = await self.session.scalar(
            select(Teacher)
            .join(User, Teacher.user_id == User.id)
            .where(Teacher.id == teacher_id, Teacher.deleted_at.is_(None), User.is_active.is_(True))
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
                raise ConflictError("Assignment guru sudah ada untuk kelas, mapel, dan tahun ajaran ini.")

    async def _get_or_create_limit(self, student_id: int, limit_date: date) -> ChatLimit:
        limit = await self.session.scalar(
            select(ChatLimit).where(ChatLimit.student_id == student_id, ChatLimit.date == limit_date)
        )
        if limit is None:
            limit = ChatLimit(
                student_id=student_id,
                date=limit_date,
                limit_count=self.settings.default_daily_chat_limit,
                used_count=0,
            )
            self.session.add(limit)
            await self._commit()
            await self.session.refresh(limit)
        return limit

    async def _consume_chat_limit(self, student_id: int) -> None:
        limit = await self._get_or_create_limit(student_id, date.today())
        if limit.used_count >= limit.limit_count:
            raise RateLimitError("Limit chat harian sudah habis.")
        limit.used_count += 1

    async def _retrieve_context(self, class_id: int, subject_id: int, query: str) -> list[str]:
        query_embedding: list[float] | None = None
        try:
            query_embedding = await GeminiEmbeddingClient().embed_text(query)
        except Exception as exc:
            logger.warning(
                "Embedding query gagal, fallback ke keyword search: %s: %s",
                exc.__class__.__name__, str(exc)[:200],
            )
            query_embedding = None
        filters = [
            LearningModule.class_id == class_id,
            LearningModule.subject_id == subject_id,
            LearningModule.status == ModuleStatus.PUBLISHED,
            LearningModule.processing_status == ModuleProcessingStatus.PROCESSED.value,
            LearningModule.deleted_at.is_(None),
        ]
        stmt = select(ModuleChunk).join(LearningModule, LearningModule.id == ModuleChunk.module_id)
        if query_embedding:
            rows = (
                await self.session.scalars(
                    stmt.where(*filters, ModuleChunk.embedding_vector.is_not(None))
                    .order_by(ModuleChunk.embedding_vector.cosine_distance(query_embedding))
                    .limit(5)
                )
            ).all()
            if rows:
                return [row.content for row in rows]
            logger.info("Vector search returned 0 results, falling back to keyword search.")

        terms = [term for term in query.lower().split() if len(term) > 3][:5]
        if terms:
            stmt = stmt.where(or_(*[ModuleChunk.content.ilike(f"%{term}%") for term in terms]))
        rows = (await self.session.scalars(stmt.where(*filters).limit(5))).all()
        return [row.content for row in rows]

    async def _generate_ai_answer(self, question: str, contexts: list[str]) -> tuple[str, int]:
        """
        Generate AI answer and return response with token count.
        
        Returns:
            (response_text, total_tokens_used)
        """
        from app.utils.token_utils import TokenEstimator
        
        try:
            response = await GeminiAIClient().generate_answer_with_usage(question, contexts)
            if response.usage.total_tokens is not None:
                total_tokens = response.usage.total_tokens
            else:
                total_tokens = TokenEstimator.estimate_tokens(question)
                total_tokens += TokenEstimator.estimate_tokens("\n".join(contexts))
                total_tokens += TokenEstimator.estimate_response_tokens(response.text)
            return response.text, total_tokens
            
        except BadRequestError as exc:
            logger.error("AI config error: %s", exc)
            return (
                "Maaf, layanan AI belum dikonfigurasi dengan benar. "
                "Silakan hubungi administrator."
            ), 0
        except UpstreamTimeoutError:
            logger.warning("AI request timeout for question: %.100s", question)
            return (
                "Maaf, layanan AI sedang lambat merespon. "
                "Silakan coba lagi dalam beberapa saat."
            ), 0
        except UpstreamServiceError as exc:
            logger.error("AI service error: %s", exc)
            return (
                "Maaf, layanan AI sedang mengalami gangguan. "
                "Silakan coba lagi nanti."
            ), 0

    def _moderate_question(self, question: str) -> dict[str, str] | None:
        normalized = question.lower()
        blocked = sorted(term for term in self.blocked_terms if term in normalized)
        if blocked:
            return {
                "type": "abusive_language",
                "reason": "Pertanyaan mengandung kata yang tidak pantas.",
            }
        if any(term in normalized for term in self.injection_terms):
            return {
                "type": "prompt_injection",
                "reason": "Pertanyaan terdeteksi mencoba mengubah instruksi sistem.",
            }
        if any(term in normalized for term in {"porn", "seks", "bunuh", "narkoba"}):
            return {
                "type": "unsafe_question",
                "reason": "Pertanyaan tidak sesuai dengan konteks pembelajaran.",
            }
        return None

    async def _log_moderation_violation(
        self,
        *,
        current_user: CurrentUser,
        question: str,
        violation_type: str,
        reason: str,
        path: str,
    ) -> None:
        self.session.add(
            ModerationViolation(
                user_id=current_user.id,
                question=question.strip(),
                violation_type=violation_type,
                reason=reason,
                path=path,
            )
        )
        await self._commit()
        await self._write_audit_log(
            user_id=current_user.id,
            action="MODERATION_BLOCK",
            target_type="moderation_violations",
            description=reason,
        )

    async def _teacher_scope_conditions(self, teacher_id: int) -> list[Any]:
        assignments = (
            await self.session.scalars(
                select(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher_id)
                .where(TeachingAssignment.deleted_at.is_(None))
            )
        ).all()
        homeroom_classes = (
            await self.session.scalars(
                select(SchoolClass).where(SchoolClass.homeroom_teacher_id == teacher_id)
                .where(SchoolClass.deleted_at.is_(None))
            )
        ).all()
        scope: list[Any] = []
        for assignment in assignments:
            scope.append(
                and_(
                    ChatSession.class_id == assignment.class_id,
                    ChatSession.subject_id == assignment.subject_id,
                )
            )
        for school_class in homeroom_classes:
            scope.append(ChatSession.class_id == school_class.id)
        return scope

    def _build_chat_history_filters(
        self,
        *,
        student_id: int | None = None,
        class_id: int | None = None,
        subject_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[Any]:
        filters = []
        if student_id is not None:
            filters.append(ChatSession.student_id == student_id)
        if class_id is not None:
            filters.append(ChatSession.class_id == class_id)
        if subject_id is not None:
            filters.append(ChatSession.subject_id == subject_id)
        if start_date is not None:
            filters.append(ChatSession.created_at >= start_date)
        if end_date is not None:
            filters.append(
                ChatSession.created_at
                < datetime.combine(end_date, datetime.max.time(), tzinfo=UTC)
            )
        return filters

    def _apply_chat_search(self, stmt, search: str | None):
        if not search:
            return stmt
        return stmt.where(
            exists().where(
                ChatMessage.chat_session_id == ChatSession.id,
                ChatMessage.message.ilike(f"%{search}%")
            )
        )

    @staticmethod
    def _parse_csv_rows(csv_bytes: bytes) -> tuple[list[str], list[dict[str, str]]]:
        try:
            text = csv_bytes.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise BadRequestError("File CSV harus berencoding UTF-8.") from exc
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            raise BadRequestError("Header CSV tidak sesuai kontrak import siswa.")
        return list(reader.fieldnames), [{key: value or "" for key, value in row.items()} for row in reader]

    @staticmethod
    def _parse_xlsx_rows(excel_bytes: bytes) -> tuple[list[str], list[dict[str, str]]]:
        try:
            with ZipFile(io.BytesIO(excel_bytes)) as archive:
                shared_strings = MvpService._read_xlsx_shared_strings(archive)
                sheet_path = MvpService._find_first_xlsx_sheet(archive)
                sheet_root = ElementTree.fromstring(archive.read(sheet_path))
        except Exception as exc:
            raise BadRequestError("File Excel tidak valid atau tidak dapat dibaca.") from exc

        namespace = {
            "s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
        }
        rows: list[list[str]] = []
        for row in sheet_root.findall(".//s:sheetData/s:row", namespace):
            values: list[str] = []
            for cell in row.findall("s:c", namespace):
                cell_type = cell.attrib.get("t")
                value_node = cell.find("s:v", namespace)
                inline_node = cell.find("s:is/s:t", namespace)
                value = ""
                if cell_type == "s" and value_node is not None and value_node.text:
                    try:
                        value = shared_strings[int(value_node.text)]
                    except (ValueError, IndexError):
                        value = ""
                elif inline_node is not None and inline_node.text:
                    value = inline_node.text
                elif value_node is not None and value_node.text:
                    value = value_node.text
                values.append(value)
            if values:
                rows.append(values)

        if not rows:
            raise BadRequestError("File import siswa tidak memiliki header.")
        headers = [value.strip() for value in rows[0]]
        data_rows = [
            {
                header: (row[index].strip() if index < len(row) else "")
                for index, header in enumerate(headers)
            }
            for row in rows[1:]
        ]
        return headers, data_rows

    @staticmethod
    def _read_xlsx_shared_strings(archive: ZipFile) -> list[str]:
        path = "xl/sharedStrings.xml"
        if path not in archive.namelist():
            return []
        root = ElementTree.fromstring(archive.read(path))
        namespace = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        return [
            "".join(node.itertext()).strip()
            for node in root.findall(".//s:si", namespace)
        ]

    @staticmethod
    def _find_first_xlsx_sheet(archive: ZipFile) -> str:
        sheet_names = sorted(
            name
            for name in archive.namelist()
            if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", name)
        )
        if not sheet_names:
            raise BadRequestError("Worksheet Excel tidak ditemukan.")
        return sheet_names[0]

    async def _paginate_chat_sessions(
        self,
        stmt,
        *,
        page: int,
        page_size: int,
        sort_by: str | None,
        sort_direction: str,
    ) -> dict[str, Any]:
        count_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
        total = await self.session.scalar(count_stmt) or 0
        stmt = self._apply_sorting(stmt, ChatSession, sort_by, sort_direction)
        rows = (
            await self.session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))
        ).unique().all()
        items = [self._serialize_chat_session(row) for row in rows]
        return {"items": items, "total": total, "page": page, "page_size": page_size}

    async def _history_for_export(
        self,
        current_user: CurrentUser,
        filters: dict[str, Any],
    ) -> dict[str, Any]:
        common = {
            "page": 1,
            "page_size": 200,
            "class_id": self._int_or_none(filters.get("class_id")),
            "subject_id": self._int_or_none(filters.get("subject_id")),
            "student_id": self._int_or_none(filters.get("student_id")),
            "start_date": self._date_or_none(filters.get("start_date")),
            "end_date": self._date_or_none(filters.get("end_date")),
            "search": filters.get("search"),
            "sort_by": filters.get("sort_by"),
            "sort_direction": filters.get("sort_direction", "desc"),
        }
        if current_user.role == UserRole.ADMIN:
            return await self.list_admin_chat_history(
                **common,
                teacher_id=self._int_or_none(filters.get("teacher_id")),
            )
        if current_user.role == UserRole.TEACHER:
            return await self.list_teacher_chat_history(current_user, **common)
        return await self.list_student_chat_history(
            current_user,
            page=1,
            page_size=200,
            subject_id=common["subject_id"],
            start_date=common["start_date"],
            end_date=common["end_date"],
            search=common["search"],
            sort_by=common["sort_by"],
            sort_direction=common["sort_direction"],
        )

    async def _list_modules(
        self,
        *,
        teacher_id: int | None = None,
        page: int = 1,
        page_size: int = 20,
        class_id: int | None = None,
        subject_id: int | None = None,
        status: ModuleStatus | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        stmt = select(LearningModule)
        count_stmt = select(func.count()).select_from(LearningModule)
        filters = []
        if teacher_id is not None:
            filters.append(LearningModule.teacher_id == teacher_id)
        if class_id is not None:
            filters.append(LearningModule.class_id == class_id)
        if subject_id is not None:
            filters.append(LearningModule.subject_id == subject_id)
        if status is not None:
            filters.append(LearningModule.status == status)
        if start_date is not None:
            filters.append(LearningModule.created_at >= start_date)
        if end_date is not None:
            filters.append(
                LearningModule.created_at
                < datetime.combine(end_date, datetime.max.time(), tzinfo=UTC)
            )
        if filters:
            stmt = stmt.where(*filters)
            count_stmt = count_stmt.where(*filters)
        stmt = self._apply_sorting(stmt, LearningModule, sort_by, sort_direction)
        total = await self.session.scalar(count_stmt) or 0
        rows = (await self.session.scalars(stmt.offset((page - 1) * page_size).limit(page_size))).all()
        return {
            "items": [self._serialize_module(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def _admin_dashboard(self) -> dict[str, Any]:
        today = date.today()
        today_start = datetime.combine(today, datetime.min.time(), tzinfo=UTC)
        sessions_today = await self.session.scalar(
            select(func.count()).select_from(ChatSession).where(ChatSession.created_at >= today_start)
        ) or 0
        top_student_row = (
            await self.session.execute(
                select(ChatSession.student_id, func.count(ChatSession.id).label("total"))
                .group_by(ChatSession.student_id)
                .order_by(desc("total"))
                .limit(1)
            )
        ).first()
        popular_subject_row = (
            await self.session.execute(
                select(ChatSession.subject_id, func.count(ChatSession.id).label("total"))
                .group_by(ChatSession.subject_id)
                .order_by(desc("total"))
                .limit(1)
            )
        ).first()
        trend = []
        for offset in range(6, -1, -1):
            day = today - timedelta(days=offset)
            start = datetime.combine(day, datetime.min.time(), tzinfo=UTC)
            end = start + timedelta(days=1)
            total = await self.session.scalar(
                select(func.count()).select_from(ChatSession).where(
                    ChatSession.created_at >= start, ChatSession.created_at < end
                )
            ) or 0
            trend.append({"date": day.isoformat(), "total_sessions": total})
        return {
            "total_students": await self.session.scalar(select(func.count()).select_from(Student)) or 0,
            "total_teachers": await self.session.scalar(select(func.count()).select_from(Teacher)) or 0,
            "total_classes": await self.session.scalar(select(func.count()).select_from(SchoolClass)) or 0,
            "total_subjects": await self.session.scalar(select(func.count()).select_from(Subject)) or 0,
            "total_chats_today": sessions_today,
            "most_active_student_id": getattr(top_student_row, "student_id", None),
            "most_active_student_total": getattr(top_student_row, "total", 0),
            "most_popular_subject_id": getattr(popular_subject_row, "subject_id", None),
            "most_popular_subject_total": getattr(popular_subject_row, "total", 0),
            "chat_trend": trend,
            "generated_at": datetime.now(UTC).isoformat(),
        }

    async def _teacher_dashboard(self, current_user: CurrentUser) -> dict[str, Any]:
        teacher = await self._teacher_for_user(current_user.id)
        scope = await self._teacher_scope_conditions(teacher.id)
        chat_total = 0
        student_total = 0
        if scope:
            chat_total = await self.session.scalar(
                select(func.count()).select_from(ChatSession).where(or_(*scope))
            ) or 0
            class_ids = {
                assignment.class_id
                for assignment in (
                    await self.session.scalars(
                        select(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher.id)
                    )
                ).all()
            } | {
                school_class.id
                for school_class in (
                    await self.session.scalars(
                        select(SchoolClass).where(SchoolClass.homeroom_teacher_id == teacher.id)
                    )
                ).all()
            }
            if class_ids:
                student_total = await self.session.scalar(
                    select(func.count()).select_from(Student).where(Student.class_id.in_(class_ids))
                ) or 0
        return {
            "teacher_id": teacher.id,
            "total_chats": chat_total,
            "total_students_in_scope": student_total,
            "total_assignments": await self.session.scalar(
                select(func.count()).select_from(TeachingAssignment).where(TeachingAssignment.teacher_id == teacher.id)
            ) or 0,
            "total_modules": await self.session.scalar(
                select(func.count()).select_from(LearningModule).where(LearningModule.teacher_id == teacher.id)
            ) or 0,
            "generated_at": datetime.now(UTC).isoformat(),
        }

    async def _student_dashboard(self, current_user: CurrentUser) -> dict[str, Any]:
        student = await self._student_for_user(current_user.id)
        limit = await self._get_or_create_limit(student.id, date.today())
        return {
            "student_id": student.id,
            "total_sessions": await self.session.scalar(
                select(func.count()).select_from(ChatSession).where(ChatSession.student_id == student.id)
            ) or 0,
            "total_messages": await self.session.scalar(
                select(func.count()).select_from(ChatMessage).join(
                    ChatSession, ChatSession.id == ChatMessage.chat_session_id
                ).where(ChatSession.student_id == student.id)
            ) or 0,
            "remaining_limit": max(limit.limit_count - limit.used_count, 0),
            "limit_used": limit.used_count,
            "limit_total": limit.limit_count,
            "generated_at": datetime.now(UTC).isoformat(),
        }

    def _serialize_teacher(self, teacher: Teacher, *, include_detail: bool = False) -> dict[str, Any]:
        data = row_to_dict(teacher)
        if teacher.user is not None:
            data["user"] = row_to_dict(teacher.user)
            data["name"] = teacher.user.name
            data["email"] = teacher.user.email
            data["is_active"] = teacher.user.is_active
        if include_detail:
            data["homeroom_classes"] = [row_to_dict(row) for row in teacher.homeroom_of_classes]
            data["teaching_assignments"] = [
                row_to_dict(row)
                | {
                    "subject": row_to_dict(row.subject) if row.subject else None,
                    "class": row_to_dict(row.school_class) if row.school_class else None,
                }
                for row in teacher.teaching_assignments
            ]
        return data

    def _serialize_student(self, student: Student, *, include_detail: bool = False) -> dict[str, Any]:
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
            data["chat_message_count"] = sum(len(session.messages) for session in student.chat_sessions)
            latest_limit = max(student.chat_limits, key=lambda item: item.date, default=None)
            data["latest_chat_limit"] = row_to_dict(latest_limit) if latest_limit else None
        return data

    def _serialize_subject_row(self, subject: Subject, *, assigned_class_count: int) -> dict[str, Any]:
        data = row_to_dict(subject)
        data["assigned_class_count"] = assigned_class_count
        return data

    def _serialize_module(self, module: LearningModule) -> dict[str, Any]:
        data = row_to_dict(module)
        data["file_url"] = self.storage.build_public_url(module.file_path)
        data["processing_status"] = module.processing_status
        data["processing_error"] = module.processing_error
        data["processed_at"] = module.processed_at.isoformat() if module.processed_at else None
        data["chunk_count"] = module.chunk_count
        return data

    def _serialize_chat_session(self, chat_session: ChatSession) -> dict[str, Any]:
        data = row_to_dict(chat_session)
        messages = sorted(chat_session.messages, key=lambda item: item.created_at)
        
        serialized_messages = []
        for message in messages:
            msg_dict = row_to_dict(message)
            msg_dict["sender"] = "student" if message.sender_type == MessageSenderType.STUDENT else "ai"
            msg_dict["text"] = message.message
            msg_dict["time"] = message.created_at.strftime("%H:%M") if message.created_at else ""
            serialized_messages.append(msg_dict)
            
        data["messages"] = serialized_messages
        data["sentiment"] = "Neutral"
        student_messages = [message for message in messages if message.sender_type == MessageSenderType.STUDENT]
        data["question_count"] = len(student_messages)
        data["last_question"] = student_messages[-1].message if student_messages else None
        
        # Add eager relations if available
        data["subject_name"] = "Mata Pelajaran Asing"
        data["subject_slug"] = ""
        if chat_session.subject:
            data["subject"] = row_to_dict(chat_session.subject)
            data["subject_name"] = chat_session.subject.name
            data["subject_slug"] = (
                chat_session.subject.code.lower()
                if getattr(chat_session.subject, "code", None)
                else chat_session.subject.name.lower()
            )
        
        data["class_name"] = "Kelas Asing"
        if chat_session.school_class:
            data["school_class"] = row_to_dict(chat_session.school_class)
            data["class_name"] = chat_session.school_class.name
            
        data["student_name"] = "Siswa Asing"
        data["student_initials"] = "SA"
        data["student_color"] = "#1a6b45"
        if chat_session.student:
            data["student"] = row_to_dict(chat_session.student)
            if chat_session.student.user:
                data["student_name"] = chat_session.student.user.name
                names = chat_session.student.user.name.split()
                data["student_initials"] = "".join(part[0] for part in names).upper()[:2] if names else "S"
            # Simple persistent color helper based on student ID
            colors = ["#1a6b45", "#5b21b6", "#0f766e", "#92400e", "#1e40af"]
            data["student_color"] = colors[chat_session.student.id % len(colors)]
            
        # Format dates nicely for standard UI presentation
        # e.g., created_at is datetime
        if chat_session.created_at:
            data["date"] = chat_session.created_at.strftime("%d %b, %H:%M")
        else:
            data["date"] = "-"
            
        # Add topic alias for UI compatibility
        data["topic"] = chat_session.title or "Sesi Chat Baru"
            
        return data

    async def _process_module_entity(
        self,
        module: LearningModule,
        *,
        force_reindex: bool = False,
        source_text: str | None = None,
    ) -> list[ModuleChunk]:
        if module.status != ModuleStatus.PUBLISHED:
            raise ConflictError("Hanya modul published yang dapat diproses untuk AI.")
        if force_reindex:
            await self.session.execute(delete(ModuleChunk).where(ModuleChunk.module_id == module.id))
            await self._update_module_processing_state(
                module.id,
                status=ModuleProcessingStatus.PROCESSING,
                processing_error=None,
                processed_at=None,
                chunk_count=0,
            )

        text = source_text if source_text is not None else extract_text_from_path(module.file_path)
        chunks = self._chunk_text(text)
        if not chunks:
            raise BadRequestError("File modul tidak memiliki teks yang dapat diproses.")

        embedding_client = GeminiEmbeddingClient()
        created: list[ModuleChunk] = []
        batch_size = 10
        for page_number, content in enumerate(chunks, start=1):
            chunk = ModuleChunk(module_id=module.id, content=content, page_number=page_number)
            self.session.add(chunk)
            await self.session.flush()
            chunk.embedding_id = await embedding_client.index_chunk(chunk.id, content)
            try:
                embedding = await embedding_client.embed_text(content)
                chunk.embedding_values = embedding
                chunk.embedding_vector = embedding
            except (BadRequestError, UpstreamServiceError, UpstreamTimeoutError):
                chunk.embedding_values = None
                chunk.embedding_vector = None
            created.append(chunk)
            if len(created) % batch_size == 0:
                await self._update_module_processing_state(
                    module.id,
                    status=ModuleProcessingStatus.PROCESSING,
                    processing_error=None,
                    processed_at=None,
                    chunk_count=len(created),
                )
        if created:
            await self._update_module_processing_state(
                module.id,
                status=ModuleProcessingStatus.PROCESSING,
                processing_error=None,
                processed_at=None,
                chunk_count=len(created),
            )
        return created

    @staticmethod
    def _chunk_text(text: str, chunk_size: int = 800, overlap: int = 80) -> list[str]:
        """Sentence-aware chunking with overlap for better retrieval quality."""
        normalized = " ".join(text.split())
        if not normalized:
            return []

        # Split by sentence boundaries
        sentences = re.split(r'(?<=[.!?])\s+|\n\n+', normalized)
        sentences = [s.strip() for s in sentences if s.strip()]

        if not sentences:
            # Fallback: if no sentence boundaries found, use fixed-size chunks
            return [normalized[i:i + chunk_size] for i in range(0, len(normalized), chunk_size)]

        chunks: list[str] = []
        current_chunk: list[str] = []
        current_length = 0

        for sentence in sentences:
            sentence_len = len(sentence)
            if current_length + sentence_len > chunk_size and current_chunk:
                chunk_text = " ".join(current_chunk)
                if len(chunk_text) >= 50:
                    chunks.append(chunk_text)
                # Keep last sentence(s) for overlap
                overlap_sentences: list[str] = []
                overlap_length = 0
                for s in reversed(current_chunk):
                    if overlap_length + len(s) <= overlap:
                        overlap_sentences.insert(0, s)
                        overlap_length += len(s) + 1
                    else:
                        break
                current_chunk = overlap_sentences
                current_length = sum(len(s) for s in current_chunk) + len(current_chunk)
            current_chunk.append(sentence)
            current_length += sentence_len + 1

        if current_chunk:
            chunk_text = " ".join(current_chunk)
            if len(chunk_text) >= 50:
                chunks.append(chunk_text)

        return chunks

    @staticmethod
    def _write_pdf(file_path: Path, rows: Sequence[dict[str, Any]]) -> None:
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
                f"| subject={row.get('subject_id')} | question={row.get('last_question') or '-'}"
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

    async def _update_module_processing_state(
        self,
        module_id: int,
        *,
        status: ModuleProcessingStatus,
        processing_error: str | None,
        processed_at: datetime | None,
        chunk_count: int | None = None,
    ) -> None:
        values: dict[str, Any] = {
            "processing_status": status.value,
            "processing_error": processing_error,
            "processed_at": processed_at,
        }
        if chunk_count is not None:
            values["chunk_count"] = chunk_count
        await self.session.execute(
            update(LearningModule).where(LearningModule.id == module_id).values(**values)
        )
        await self._commit()

    @staticmethod
    def _processing_error_message(exc: Exception) -> str:
        message = str(exc).strip()
        if message:
            return message[:500]
        return "Processing modul gagal."

    async def _write_audit_log(
        self,
        *,
        user_id: int | None,
        action: str,
        target_type: str | None = None,
        target_id: int | None = None,
        description: str | None = None,
    ) -> None:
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
        if sort_by and hasattr(model, sort_by):
            order_func = desc if sort_direction.lower() == "desc" else asc
            return stmt.order_by(order_func(getattr(model, sort_by)))
        if hasattr(model, "created_at"):
            return stmt.order_by(desc(model.created_at))
        return stmt

    @staticmethod
    def _apply_ordering(stmt, sort_map: dict[str, Any], sort_by: str | None, sort_direction: str, fallback_model: type):
        if sort_by and sort_by in sort_map:
            order_func = desc if sort_direction.lower() == "desc" else asc
            return stmt.order_by(order_func(sort_map[sort_by]))
        if hasattr(fallback_model, "created_at"):
            return stmt.order_by(desc(fallback_model.created_at))
        return stmt

    @staticmethod
    def _estimate_token_count(text: str) -> int:
        normalized = text.strip()
        if not normalized:
            return 0
        return max(1, len(normalized.split()) + len(normalized) // 12)

    @staticmethod
    def _cosine_similarity(query_values: list[float], candidate_values: list[float] | None) -> float | None:
        if not candidate_values or len(query_values) != len(candidate_values):
            return None
        query_norm = sum(value * value for value in query_values) ** 0.5
        candidate_norm = sum(value * value for value in candidate_values) ** 0.5
        if query_norm == 0 or candidate_norm == 0:
            return None
        dot_product = sum(left * right for left, right in zip(query_values, candidate_values, strict=False))
        return dot_product / (query_norm * candidate_norm)

    @staticmethod
    def _int_or_none(value: Any) -> int | None:
        if not value:
            return None
        return int(str(value))

    @staticmethod
    def _date_or_none(value: Any) -> date | None:
        if not value:
            return None
        return date.fromisoformat(str(value))
