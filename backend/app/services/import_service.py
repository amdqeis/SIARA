"""
Import Service - Bulk import operations untuk siswa dan guru
Part 1: Main import methods dan validation
"""
from __future__ import annotations

import csv
import io
import logging
import re
from typing import Any
from xml.etree import ElementTree
from zipfile import ZipFile

from pydantic import EmailStr, TypeAdapter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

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
from app.core.constants import UserRole
from app.core.exceptions import BadRequestError, NotFoundError
from app.core.rbac import CurrentUser
from app.core.security import hash_password
from app.models.classes import SchoolClass
from app.models.students import Student
from app.models.subjects import Subject
from app.models.teachers import Teacher
from app.models.teaching_assignments import TeachingAssignment
from app.models.users import User
from app.services.base_service import BaseService

logger = logging.getLogger(__name__)
email_adapter = TypeAdapter(EmailStr)


class ImportService(BaseService):
    """Service untuk bulk import operations"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    # ==== CSV & Excel Import ====

    async def import_students_from_csv(
        self,
        csv_bytes: bytes,
        *,
        actor: CurrentUser,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Import students dari CSV file"""
        headers, rows = self._parse_csv_rows(csv_bytes)
        return await self._import_students_from_rows(
            headers, rows, actor=actor, dry_run=dry_run, source="csv"
        )

    async def import_students_from_excel(
        self,
        excel_bytes: bytes,
        *,
        actor: CurrentUser,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Import students dari Excel file"""
        headers, rows = self._parse_xlsx_rows(excel_bytes)
        return await self._import_students_from_rows(
            headers, rows, actor=actor, dry_run=dry_run, source="xlsx"
        )

    async def import_school_users_from_excel(
        self,
        excel_bytes: bytes,
        *,
        actor: CurrentUser,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Import admin, teacher, dan student dari Excel workbook"""
        workbook = read_xlsx_workbook(excel_bytes)
        missing_sheets = [
            sheet for sheet in REQUIRED_SHEET_NAMES if sheet not in workbook
        ]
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
        valid_count = (
            len(admin_payloads) + len(teacher_payloads) + len(student_payloads)
        )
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
        """Import students dari rows"""
        from datetime import date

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
        seen_emails: dict[str, int] = {}
        seen_nis: dict[str, int] = {}

        for index, row in enumerate(rows, start=2):
            row_data = {key: (value or "").strip() for key, value in row.items()}
            if (
                not row_data["name"]
                or not row_data["email"]
                or not row_data["password"]
                or not row_data["nis"]
            ):
                missing_fields = [
                    key
                    for key in ("name", "email", "password", "nis")
                    if not row_data[key]
                ]
                errors.append(
                    {
                        "row": index,
                        "message": "Kolom wajib kosong: "
                        + ", ".join(f"'{field}'" for field in missing_fields),
                    }
                )
                continue

            try:
                class_id = int(row_data["class_id"])
            except ValueError:
                errors.append(
                    {
                        "row": index,
                        "message": f"class_id '{row_data['class_id']}' harus integer valid.",
                    }
                )
                continue

            school_class = await self.session.get(SchoolClass, class_id)
            if school_class is None:
                errors.append(
                    {
                        "row": index,
                        "message": f"Kelas dengan ID {class_id} tidak ditemukan.",
                    }
                )
                continue

            exists = await self.session.scalar(
                select(Student.id).where(Student.nis == row_data["nis"])
            )
            if exists is not None:
                errors.append(
                    {
                        "row": index,
                        "message": f"NIS '{row_data['nis']}' sudah terdaftar di database.",
                    }
                )
                continue
            if row_data["nis"] in seen_nis:
                errors.append(
                    {
                        "row": index,
                        "message": f"NIS '{row_data['nis']}' duplikat dengan baris {seen_nis[row_data['nis']]}.",
                    }
                )
                continue
            seen_nis[row_data["nis"]] = index

            email_exists = await self.session.scalar(
                select(User.id).where(User.email == row_data["email"].lower())
            )
            if email_exists is not None:
                errors.append(
                    {
                        "row": index,
                        "message": f"Email '{row_data['email'].lower()}' sudah terdaftar di database.",
                    }
                )
                continue
            email_key = row_data["email"].lower()
            if email_key in seen_emails:
                errors.append(
                    {
                        "row": index,
                        "message": f"Email '{email_key}' duplikat dengan baris {seen_emails[email_key]}.",
                    }
                )
                continue
            seen_emails[email_key] = index

            try:
                birth_date = (
                    date.fromisoformat(row_data["date_of_birth"])
                    if row_data["date_of_birth"]
                    else None
                )
            except ValueError:
                errors.append(
                    {
                        "row": index,
                        "message": f"date_of_birth '{row_data['date_of_birth']}' harus berformat YYYY-MM-DD.",
                    }
                )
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
            from app.services.student_service import StudentService

            student_service = StudentService(self.session)
            for payload in rows_to_create:
                await student_service.create_student(payload, actor=None)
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

    # ==== Validation Methods ====

    def _validate_admin_import_row(
        self,
        row_number: int,
        row: dict[str, str],
        *,
        existing_emails: set[str],
        seen_emails: dict[str, tuple[str, int]],
    ) -> list[dict[str, Any]]:
        """Validate admin import row"""
        errors: list[dict[str, Any]] = []
        for field in ("name", "email", "password"):
            if not row[field].strip():
                errors.append(
                    self._sheet_error(
                        ADMIN_SHEET_NAME,
                        row_number,
                        field,
                        f"Kolom '{field}' wajib diisi.",
                    )
                )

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
        """Validate teacher import row"""
        errors: list[dict[str, Any]] = []
        for field in ("name", "email", "password", "nip"):
            if not row[field].strip():
                errors.append(
                    self._sheet_error(
                        TEACHER_SHEET_NAME,
                        row_number,
                        field,
                        f"Kolom '{field}' wajib diisi.",
                    )
                )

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
                errors.append(
                    self._sheet_error(
                        TEACHER_SHEET_NAME,
                        row_number,
                        "nip",
                        f"NIP '{nip}' sudah terdaftar di database.",
                    )
                )
            elif nip in seen_nips:
                errors.append(
                    self._sheet_error(
                        TEACHER_SHEET_NAME,
                        row_number,
                        "nip",
                        f"NIP '{nip}' duplikat dengan baris {seen_nips[nip]}.",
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
                            f"Kelas wali '{wali_kelas}' duplikat dengan baris {seen_homeroom_classes[wali_kelas]}.",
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

                class_name, subject_name = [
                    part.strip() for part in item.split("|", 1)
                ]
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
                            f"Assignment '{item}' duplikat dalam baris yang sama.",
                        )
                    )
                    continue

                if scope not in class_subject_scopes:
                    errors.append(
                        self._sheet_error(
                            TEACHER_SHEET_NAME,
                            row_number,
                            "kelas_mapel_dipegang",
                            (
                                f"Assignment '{item}' tidak valid: mapel {subject.name} "
                                f"tidak tersedia untuk kelas {school_class.name}."
                            ),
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
                "password": str(row["password"]).strip(),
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
        """Validate student import row"""
        errors: list[dict[str, Any]] = []
        for field in ("name", "email", "password", "nis", "class"):
            if not row[field].strip():
                errors.append(
                    self._sheet_error(
                        STUDENT_SHEET_NAME,
                        row_number,
                        field,
                        f"Kolom '{field}' wajib diisi.",
                    )
                )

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
                errors.append(
                    self._sheet_error(
                        STUDENT_SHEET_NAME,
                        row_number,
                        "nis",
                        f"NIS '{nis}' sudah terdaftar di database.",
                    )
                )
            elif nis in seen_nis:
                errors.append(
                    self._sheet_error(
                        STUDENT_SHEET_NAME,
                        row_number,
                        "nis",
                        f"NIS '{nis}' duplikat dengan baris {seen_nis[nis]}.",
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
                "password": str(row["password"]).strip(),
                "nis": nis,
                "class_id": school_class.id,
            },
        )

    # ==== Helper Methods for Validation ====

    @staticmethod
    def _sheet_error(
        sheet_name: str, row_number: int, field: str, message: str
    ) -> dict[str, Any]:
        """Create sheet error dict"""
        return {
            "sheet": sheet_name,
            "row": row_number,
            "field": field,
            "message": message,
        }

    @staticmethod
    def _validate_email_value(
        email: str,
        sheet_name: str,
        row_number: int,
        errors: list[dict[str, Any]],
    ) -> None:
        """Validate email format"""
        try:
            email_adapter.validate_python(email)
        except Exception:
            errors.append(
                ImportService._sheet_error(
                    sheet_name,
                    row_number,
                    "email",
                    f"Format email '{email}' tidak valid.",
                )
            )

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
        """Track email conflict across sheets"""
        if email in existing_emails:
            errors.append(
                ImportService._sheet_error(
                    sheet_name,
                    row_number,
                    "email",
                    f"Email '{email}' sudah terdaftar di database.",
                )
            )
            return
        if email in seen_emails:
            previous_sheet, previous_row = seen_emails[email]
            errors.append(
                ImportService._sheet_error(
                    sheet_name,
                    row_number,
                    "email",
                    f"Email '{email}' duplikat dengan sheet {previous_sheet} baris {previous_row}.",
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
        """Resolve class name ke object"""
        matches = class_lookup.get(class_name, [])
        if not matches:
            message = f"Kelas tidak ditemukan: {class_name}."
            if item:
                message = f"Assignment '{item}' tidak valid: kelas {class_name} tidak ditemukan."
            errors.append(
                ImportService._sheet_error(sheet_name, row_number, field, message)
            )
            return None
        if len(matches) > 1:
            message = f"Nama kelas ambigu: {class_name}."
            if item:
                message = f"Assignment '{item}' tidak valid: nama kelas {class_name} ambigu."
            errors.append(
                ImportService._sheet_error(sheet_name, row_number, field, message)
            )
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
        """Resolve subject name ke object"""
        matches = subject_lookup.get(subject_name, [])
        if not matches:
            message = f"Mapel tidak ditemukan: {subject_name}."
            if item:
                message = f"Assignment '{item}' tidak valid: mapel {subject_name} tidak ditemukan."
            errors.append(
                ImportService._sheet_error(sheet_name, row_number, field, message)
            )
            return None
        if len(matches) > 1:
            message = f"Nama mapel ambigu: {subject_name}."
            if item:
                message = f"Assignment '{item}' tidak valid: nama mapel {subject_name} ambigu."
            errors.append(
                ImportService._sheet_error(sheet_name, row_number, field, message)
            )
            return None
        return matches[0]

    # ==== Lookup Building ====

    async def _build_class_lookup(self) -> dict[str, list[SchoolClass]]:
        """Build class name lookup"""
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
        """Build subject name lookup"""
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
        """Build valid class-subject scopes"""
        from app.models.subjects import ClassSubject

        rows = (
            await self.session.scalars(
                select(ClassSubject).where(ClassSubject.deleted_at.is_(None))
            )
        ).all()
        return {(row.class_id, row.subject_id) for row in rows}

    async def _create_school_user_import_rows(
        self,
        *,
        admin_payloads: list[dict[str, Any]],
        teacher_payloads: list[dict[str, Any]],
        student_payloads: list[dict[str, Any]],
    ) -> int:
        """Create bulk school users dari payloads"""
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
                    school_class = await self.session.get(
                        SchoolClass, payload["wali_kelas_id"]
                    )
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

    # ==== CSV/XLSX Parsing ====

    @staticmethod
    def _prepare_named_sheet_rows(
        sheet_name: str,
        rows: list[ParsedSheetRow],
        expected_headers: list[str],
    ) -> list[tuple[int, dict[str, str]]]:
        """Prepare rows dari named sheet"""
        if not rows:
            raise BadRequestError(f"Sheet {sheet_name} tidak memiliki header.")

        headers = [value.strip() for value in rows[0].values]
        if headers != expected_headers:
            raise BadRequestError(
                f"Header sheet {sheet_name} harus persis: {', '.join(expected_headers)}."
            )

        prepared: list[tuple[int, dict[str, str]]] = []
        for row in rows[1:]:
            values = [
                (
                    row.values[index].strip()
                    if index < len(row.values)
                    else ""
                )
                for index in range(len(expected_headers))
            ]
            if not any(values):
                continue
            prepared.append(
                (
                    row.row_number,
                    {
                        header: values[index]
                        for index, header in enumerate(expected_headers)
                    },
                )
            )
        return prepared

    @staticmethod
    def _parse_csv_rows(csv_bytes: bytes) -> tuple[list[str], list[dict[str, str]]]:
        """Parse CSV rows"""
        try:
            text = csv_bytes.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise BadRequestError("File CSV harus berencoding UTF-8.") from exc

        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            raise BadRequestError("Header CSV tidak sesuai kontrak import siswa.")

        return list(reader.fieldnames), [
            {key: value or "" for key, value in row.items()} for row in reader
        ]

    @staticmethod
    def _parse_xlsx_rows(
        excel_bytes: bytes,
    ) -> tuple[list[str], list[dict[str, str]]]:
        """Parse XLSX rows"""
        try:
            with ZipFile(io.BytesIO(excel_bytes)) as archive:
                shared_strings = ImportService._read_xlsx_shared_strings(archive)
                sheet_path = ImportService._find_first_xlsx_sheet(archive)
                sheet_root = ElementTree.fromstring(archive.read(sheet_path))
        except Exception as exc:
            raise BadRequestError(
                "File Excel tidak valid atau tidak dapat dibaca."
            ) from exc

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

                if (
                    cell_type == "s"
                    and value_node is not None
                    and value_node.text
                ):
                    try:
                        value = shared_strings[int(value_node.text)]
                    except (ValueError, IndexError):
                        value = ""
                elif inline_node is not None and inline_node.text:
                    value = inline_node.text
                elif value_node is not None and value_node.text:
                    # Numeric cells: normalize "123123.0" → "123123"
                    raw = value_node.text
                    try:
                        f = float(raw)
                        if f.is_integer():
                            raw = str(int(f))
                    except (ValueError, OverflowError):
                        pass
                    value = raw

                values.append(value)
            if values:
                rows.append(values)

        if not rows:
            raise BadRequestError("File import siswa tidak memiliki header.")

        headers = [value.strip() for value in rows[0]]
        data_rows = [
            {
                header: (
                    row[index].strip() if index < len(row) else ""
                )
                for index, header in enumerate(headers)
            }
            for row in rows[1:]
        ]
        return headers, data_rows

    @staticmethod
    def _read_xlsx_shared_strings(archive: ZipFile) -> list[str]:
        """Read shared strings dari Excel"""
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
        """Find first worksheet dalam Excel"""
        sheet_names = sorted(
            name
            for name in archive.namelist()
            if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", name)
        )
        if not sheet_names:
            raise BadRequestError("Worksheet Excel tidak ditemukan.")
        return sheet_names[0]
