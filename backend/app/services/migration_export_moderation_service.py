"""
Migration Service, Export Service, dan Moderation Service
"""
from __future__ import annotations

import logging
from collections.abc import Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.constants import ExportType
from app.core.exceptions import ConflictError
from app.core.rbac import CurrentUser
from app.models.audit_logs import AuditLog
from app.models.class_migrations import ClassMigration
from app.models.exports import ExportLog
from app.models.moderation_violations import ModerationViolation
from app.models.students import Student
from app.services.base_service import BaseService, row_to_dict

logger = logging.getLogger(__name__)


class MigrationService(BaseService):
    """Service untuk student class migration"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def preview_migration(
        self,
        from_class_id: int,
        to_class_id: int,
        mode: str,
        student_ids: list[int],
    ) -> list[dict[str, Any]]:
        """Preview student migration"""
        from app.core.constants import MigrationMode
        from app.services.class_service import ClassService

        class_service = ClassService(self.session)

        if from_class_id == to_class_id:
            raise ConflictError("Kelas asal dan tujuan tidak boleh sama.")

        await class_service._require_class(from_class_id)
        await class_service._require_class(to_class_id)

        stmt = select(Student).where(
            Student.class_id == from_class_id
        ).options(
            selectinload(Student.user),
            selectinload(Student.school_class),
        )

        if mode == MigrationMode.SELECTED:
            if not student_ids:
                raise ConflictError("student_ids wajib diisi untuk mode selected.")
            stmt = stmt.where(Student.id.in_(student_ids))
        elif mode == MigrationMode.EXCLUDE and student_ids:
            stmt = stmt.where(Student.id.not_in(student_ids))

        rows = (await self.session.scalars(stmt)).all()
        from app.services.student_service import StudentService

        student_service = StudentService(self.session)
        return [student_service._serialize_student(row) for row in rows]

    async def confirm_migration(
        self,
        current_user: CurrentUser,
        values: dict[str, Any],
    ) -> dict[str, Any]:
        """Confirm student migration"""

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

    async def list_class_migrations(
        self, *, page: int = 1, page_size: int = 20
    ) -> dict[str, Any]:
        """List class migrations"""
        stmt = (
            select(ClassMigration)
            .options(
                selectinload(ClassMigration.student).selectinload(Student.user),
                selectinload(ClassMigration.from_class),
                selectinload(ClassMigration.to_class),
                selectinload(ClassMigration.academic_year),
                selectinload(ClassMigration.migrated_by_admin),
            )
            .order_by(desc(ClassMigration.created_at))
        )
        total = (
            await self.session.scalar(
                select(func.count()).select_from(ClassMigration)
            )
            or 0
        )
        rows = (
            await self.session.scalars(
                stmt.offset((page - 1) * page_size).limit(page_size)
            )
        ).all()

        return {
            "items": [self._serialize_class_migration(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    @staticmethod
    def _serialize_class_migration(row: ClassMigration) -> dict[str, Any]:
        data = row_to_dict(row)
        data["student_name"] = getattr(getattr(row.student, "user", None), "name", None)
        data["student_nis"] = getattr(row.student, "nis", None)
        data["from_class_name"] = getattr(row.from_class, "name", None)
        data["to_class_name"] = getattr(row.to_class, "name", None)
        data["academic_year_name"] = getattr(row.academic_year, "name", None)
        data["admin_name"] = getattr(row.migrated_by_admin, "name", None)
        return data


class ExportService(BaseService):
    """Service untuk export operations"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def create_chat_history_export(
        self,
        current_user: CurrentUser,
        filters: dict[str, Any],
    ) -> dict[str, Any]:
        """Export chat history to PDF"""
        from app.services.chat_history_service import ChatHistoryService

        chat_history_service = ChatHistoryService(self.session)
        scoped_data = await chat_history_service._history_for_export(
            current_user, filters
        )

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

    async def authorize_export_download(
        self,
        current_user: CurrentUser,
        export_id: int,
    ) -> dict[str, str]:
        """Authorize export download for owner/admin."""
        from app.core.constants import UserRole
        from app.core.exceptions import ForbiddenError, NotFoundError

        export_log = await self.session.get(ExportLog, export_id)
        if export_log is None or not export_log.file_url:
            raise NotFoundError("File export tidak ditemukan.")
        if current_user.role != UserRole.ADMIN and export_log.user_id != current_user.id:
            raise ForbiddenError("Anda tidak memiliki akses ke file export ini.")
        return {
            "file_path": export_log.file_url,
            "mime_type": "application/pdf",
            "filename": Path(export_log.file_url).name,
        }


    @staticmethod
    def _write_pdf(file_path: Path, rows: Sequence[dict[str, Any]]) -> None:
        """Write PDF export"""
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


class ModerationService(BaseService):
    """Service untuk content moderation"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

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

    async def check_moderation(
        self, question: str, current_user: CurrentUser | None = None
    ) -> dict[str, Any]:
        """Check if question violates moderation rules"""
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

        return {
            "allowed": False,
            "reason": result["reason"],
            "violation_type": result["type"],
        }

    async def list_moderation_violations(
        self, *, page: int = 1, page_size: int = 20
    ) -> dict[str, Any]:
        """List moderation violations"""
        stmt = select(ModerationViolation).order_by(
            desc(ModerationViolation.created_at)
        )
        total = (
            await self.session.scalar(
                select(func.count()).select_from(ModerationViolation)
            )
            or 0
        )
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

    async def list_audit_logs(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        user_id: int | None = None,
        role: str | None = None,
        action: str | None = None,
        target_type: str | None = None,
        target_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        """List audit logs"""
        from app.models.users import User

        stmt = (
            select(AuditLog)
            .join(User, AuditLog.user_id == User.id, isouter=True)
            .order_by(desc(AuditLog.created_at))
        )
        count_stmt = (
            select(func.count())
            .select_from(AuditLog)
            .join(User, AuditLog.user_id == User.id, isouter=True)
        )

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
            filters.append(
                AuditLog.created_at
                < datetime.combine(end_date, datetime.max.time(), tzinfo=UTC)
            )

        if filters:
            stmt = stmt.where(*filters)
            count_stmt = count_stmt.where(*filters)

        stmt = self._apply_sorting(stmt, AuditLog, sort_by, sort_direction)
        total = await self.session.scalar(count_stmt) or 0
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

    def _moderate_question(self, question: str) -> dict[str, str] | None:
        """Check if question contains violating content"""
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

        if any(
            term in normalized
            for term in {"porn", "seks", "bunuh", "narkoba"}
        ):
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
        """Log moderation violation"""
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
