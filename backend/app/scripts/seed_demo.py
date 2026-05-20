from __future__ import annotations

import asyncio
import uuid
from datetime import date
from typing import Any

from sqlalchemy import delete

from app.core.config import get_settings
from app.core.constants import ExportType, MessageSenderType, ModuleStatus, UserRole
from app.core.exceptions import BadRequestError
from app.core.security import hash_password
from app.db.session import _get_session_factory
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
from app.models.students import Student
from app.models.subjects import ClassSubject, Subject
from app.models.teachers import Teacher
from app.models.teaching_assignments import TeachingAssignment
from app.models.users import User

DEMO_CREDENTIALS = {
    "admin": {"email": "admin.demo@learning-arrafi.local", "password": "DemoAdmin123!"},
    "teacher_math": {"email": "fatimah.math@learning-arrafi.local", "password": "DemoTeacher123!"},
    "teacher_science": {"email": "rizal.ipa@learning-arrafi.local", "password": "DemoTeacher123!"},
    "teacher_homeroom": {"email": "sari.bindo@learning-arrafi.local", "password": "DemoTeacher123!"},
    "teacher_inactive": {"email": "budi.inactive@learning-arrafi.local", "password": "DemoTeacher123!"},
    "student_migrated": {"email": "ahmad.siswa@learning-arrafi.local", "password": "DemoStudent123!"},
    "student_7a": {"email": "nabila.siswa@learning-arrafi.local", "password": "DemoStudent123!"},
    "student_7b": {"email": "rafi.siswa@learning-arrafi.local", "password": "DemoStudent123!"},
    "student_8a": {"email": "putri.siswa@learning-arrafi.local", "password": "DemoStudent123!"},
    "student_inactive": {"email": "dika.inactive@learning-arrafi.local", "password": "DemoStudent123!"},
}

SEED_BLUEPRINT: dict[str, list[dict[str, Any]]] = {
    "academic_years": [
        {
            "id": uuid.UUID("10000000-0000-0000-0000-000000000001"),
            "name": "2024/2025",
            "start_date": date(2024, 7, 1),
            "end_date": date(2025, 6, 30),
            "is_active": False,
        },
        {
            "id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
            "name": "2025/2026",
            "start_date": date(2025, 7, 1),
            "end_date": date(2026, 6, 30),
            "is_active": True,
        },
    ],
    "subjects": [
        {
            "id": uuid.UUID("20000000-0000-0000-0000-000000000001"),
            "name": "Matematika",
            "description": "Materi numerasi, aljabar dasar, dan pemecahan masalah.",
        },
        {
            "id": uuid.UUID("20000000-0000-0000-0000-000000000002"),
            "name": "IPA",
            "description": "Materi sains terpadu untuk eksperimen dan konsep dasar ilmiah.",
        },
        {
            "id": uuid.UUID("20000000-0000-0000-0000-000000000003"),
            "name": "Bahasa Indonesia",
            "description": "Materi membaca, menulis, dan analisis teks.",
        },
    ],
    "users": [
        {
            "id": uuid.UUID("30000000-0000-0000-0000-000000000001"),
            "key": "admin",
            "name": "Administrator Demo",
            "email": DEMO_CREDENTIALS["admin"]["email"],
            "password": DEMO_CREDENTIALS["admin"]["password"],
            "role": UserRole.ADMIN,
            "is_active": True,
        },
        {
            "id": uuid.UUID("30000000-0000-0000-0000-000000000002"),
            "key": "teacher_math",
            "name": "Fatimah Zahra",
            "email": DEMO_CREDENTIALS["teacher_math"]["email"],
            "password": DEMO_CREDENTIALS["teacher_math"]["password"],
            "role": UserRole.TEACHER,
            "is_active": True,
        },
        {
            "id": uuid.UUID("30000000-0000-0000-0000-000000000003"),
            "key": "teacher_science",
            "name": "Rizal Pratama",
            "email": DEMO_CREDENTIALS["teacher_science"]["email"],
            "password": DEMO_CREDENTIALS["teacher_science"]["password"],
            "role": UserRole.TEACHER,
            "is_active": True,
        },
        {
            "id": uuid.UUID("30000000-0000-0000-0000-000000000004"),
            "key": "teacher_homeroom",
            "name": "Sari Lestari",
            "email": DEMO_CREDENTIALS["teacher_homeroom"]["email"],
            "password": DEMO_CREDENTIALS["teacher_homeroom"]["password"],
            "role": UserRole.TEACHER,
            "is_active": True,
        },
        {
            "id": uuid.UUID("30000000-0000-0000-0000-000000000005"),
            "key": "teacher_inactive",
            "name": "Budi Santoso",
            "email": DEMO_CREDENTIALS["teacher_inactive"]["email"],
            "password": DEMO_CREDENTIALS["teacher_inactive"]["password"],
            "role": UserRole.TEACHER,
            "is_active": False,
        },
        {
            "id": uuid.UUID("30000000-0000-0000-0000-000000000006"),
            "key": "student_migrated",
            "name": "Ahmad Fadli",
            "email": DEMO_CREDENTIALS["student_migrated"]["email"],
            "password": DEMO_CREDENTIALS["student_migrated"]["password"],
            "role": UserRole.STUDENT,
            "is_active": True,
        },
        {
            "id": uuid.UUID("30000000-0000-0000-0000-000000000007"),
            "key": "student_7a",
            "name": "Nabila Putri",
            "email": DEMO_CREDENTIALS["student_7a"]["email"],
            "password": DEMO_CREDENTIALS["student_7a"]["password"],
            "role": UserRole.STUDENT,
            "is_active": True,
        },
        {
            "id": uuid.UUID("30000000-0000-0000-0000-000000000008"),
            "key": "student_7b",
            "name": "Rafi Hidayat",
            "email": DEMO_CREDENTIALS["student_7b"]["email"],
            "password": DEMO_CREDENTIALS["student_7b"]["password"],
            "role": UserRole.STUDENT,
            "is_active": True,
        },
        {
            "id": uuid.UUID("30000000-0000-0000-0000-000000000009"),
            "key": "student_8a",
            "name": "Putri Maharani",
            "email": DEMO_CREDENTIALS["student_8a"]["email"],
            "password": DEMO_CREDENTIALS["student_8a"]["password"],
            "role": UserRole.STUDENT,
            "is_active": True,
        },
        {
            "id": uuid.UUID("30000000-0000-0000-0000-000000000010"),
            "key": "student_inactive",
            "name": "Dika Ramadhan",
            "email": DEMO_CREDENTIALS["student_inactive"]["email"],
            "password": DEMO_CREDENTIALS["student_inactive"]["password"],
            "role": UserRole.STUDENT,
            "is_active": False,
        },
    ],
    "teachers": [
        {
            "id": uuid.UUID("40000000-0000-0000-0000-000000000001"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000002"),
            "nip": "198807122010011001",
            "phone": "081200000101",
            "address": "Jl. Anggrek No. 10",
        },
        {
            "id": uuid.UUID("40000000-0000-0000-0000-000000000002"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000003"),
            "nip": "198906152011011002",
            "phone": "081200000102",
            "address": "Jl. Melati No. 12",
        },
        {
            "id": uuid.UUID("40000000-0000-0000-0000-000000000003"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000004"),
            "nip": "199001202012011003",
            "phone": "081200000103",
            "address": "Jl. Kenanga No. 7",
        },
        {
            "id": uuid.UUID("40000000-0000-0000-0000-000000000004"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000005"),
            "nip": "198501102009011004",
            "phone": "081200000104",
            "address": "Jl. Flamboyan No. 3",
        },
    ],
    "classes": [
        {
            "id": uuid.UUID("50000000-0000-0000-0000-000000000001"),
            "name": "6A",
            "grade_level": 6,
            "homeroom_teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000004"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000001"),
        },
        {
            "id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "name": "7A",
            "grade_level": 7,
            "homeroom_teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000003"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
        },
        {
            "id": uuid.UUID("50000000-0000-0000-0000-000000000003"),
            "name": "7B",
            "grade_level": 7,
            "homeroom_teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000001"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
        },
        {
            "id": uuid.UUID("50000000-0000-0000-0000-000000000004"),
            "name": "8A",
            "grade_level": 8,
            "homeroom_teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000002"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
        },
    ],
    "class_subjects": [
        {
            "id": uuid.UUID("60000000-0000-0000-0000-000000000001"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000001"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000001"),
        },
        {
            "id": uuid.UUID("60000000-0000-0000-0000-000000000002"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000001"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000003"),
        },
        {
            "id": uuid.UUID("60000000-0000-0000-0000-000000000003"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000001"),
        },
        {
            "id": uuid.UUID("60000000-0000-0000-0000-000000000004"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000002"),
        },
        {
            "id": uuid.UUID("60000000-0000-0000-0000-000000000005"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000003"),
        },
        {
            "id": uuid.UUID("60000000-0000-0000-0000-000000000006"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000003"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000001"),
        },
        {
            "id": uuid.UUID("60000000-0000-0000-0000-000000000007"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000003"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000003"),
        },
        {
            "id": uuid.UUID("60000000-0000-0000-0000-000000000008"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000004"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000002"),
        },
        {
            "id": uuid.UUID("60000000-0000-0000-0000-000000000009"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000004"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000003"),
        },
    ],
    "teaching_assignments": [
        {
            "id": uuid.UUID("70000000-0000-0000-0000-000000000001"),
            "teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000001"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000001"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
        },
        {
            "id": uuid.UUID("70000000-0000-0000-0000-000000000002"),
            "teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000001"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000003"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000001"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
        },
        {
            "id": uuid.UUID("70000000-0000-0000-0000-000000000003"),
            "teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000002"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000002"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
        },
        {
            "id": uuid.UUID("70000000-0000-0000-0000-000000000004"),
            "teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000002"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000004"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000002"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
        },
        {
            "id": uuid.UUID("70000000-0000-0000-0000-000000000005"),
            "teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000003"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000003"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
        },
        {
            "id": uuid.UUID("70000000-0000-0000-0000-000000000006"),
            "teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000003"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000003"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000003"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
        },
        {
            "id": uuid.UUID("70000000-0000-0000-0000-000000000007"),
            "teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000003"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000004"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000003"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
        },
    ],
    "students": [
        {
            "id": uuid.UUID("80000000-0000-0000-0000-000000000001"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000006"),
            "nis": "20250001",
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "gender": "L",
            "date_of_birth": date(2013, 1, 15),
            "phone": "081300000201",
            "address": "Jl. Cendana No. 1",
        },
        {
            "id": uuid.UUID("80000000-0000-0000-0000-000000000002"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000007"),
            "nis": "20250002",
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "gender": "P",
            "date_of_birth": date(2013, 3, 7),
            "phone": "081300000202",
            "address": "Jl. Cendana No. 2",
        },
        {
            "id": uuid.UUID("80000000-0000-0000-0000-000000000003"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000008"),
            "nis": "20250003",
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000003"),
            "gender": "L",
            "date_of_birth": date(2013, 6, 11),
            "phone": "081300000203",
            "address": "Jl. Cendana No. 3",
        },
        {
            "id": uuid.UUID("80000000-0000-0000-0000-000000000004"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000009"),
            "nis": "20250004",
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000004"),
            "gender": "P",
            "date_of_birth": date(2012, 10, 22),
            "phone": "081300000204",
            "address": "Jl. Cendana No. 4",
        },
        {
            "id": uuid.UUID("80000000-0000-0000-0000-000000000005"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000010"),
            "nis": "20250005",
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000003"),
            "gender": "L",
            "date_of_birth": date(2013, 8, 18),
            "phone": "081300000205",
            "address": "Jl. Cendana No. 5",
        },
    ],
    "modules": [
        {
            "id": uuid.UUID("90000000-0000-0000-0000-000000000001"),
            "teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000001"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000001"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "title": "Aljabar Dasar Kelas 7A",
            "description": "Modul pengantar aljabar untuk kelas 7A.",
            "file_url": "uploads/modules/7a-aljabar-dasar.pdf",
            "file_type": "application/pdf",
            "rejection_reason": None,
            "status": ModuleStatus.PUBLISHED,
        },
        {
            "id": uuid.UUID("90000000-0000-0000-0000-000000000002"),
            "teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000002"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000002"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "title": "Eksperimen IPA: Perubahan Wujud",
            "description": "Modul IPA dengan contoh eksperimen sederhana.",
            "file_url": "uploads/modules/7a-ipa-perubahan-wujud.pdf",
            "file_type": "application/pdf",
            "rejection_reason": None,
            "status": ModuleStatus.PUBLISHED,
        },
        {
            "id": uuid.UUID("90000000-0000-0000-0000-000000000003"),
            "teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000003"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000003"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000003"),
            "title": "Teks Deskripsi untuk 7B",
            "description": "Modul Bahasa Indonesia tentang teks deskripsi.",
            "file_url": "uploads/modules/7b-teks-deskripsi.pdf",
            "file_type": "application/pdf",
            "rejection_reason": None,
            "status": ModuleStatus.PUBLISHED,
        },
        {
            "id": uuid.UUID("90000000-0000-0000-0000-000000000004"),
            "teacher_id": uuid.UUID("40000000-0000-0000-0000-000000000003"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000003"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000004"),
            "title": "Latihan Ringkasan 8A",
            "description": "Modul lama yang diarsipkan setelah revisi kurikulum.",
            "file_url": "uploads/modules/8a-ringkasan-arsip.pdf",
            "file_type": "application/pdf",
            "rejection_reason": None,
            "status": ModuleStatus.ARCHIVED,
        },
    ],
    "module_chunks": [
        {
            "id": uuid.UUID("91000000-0000-0000-0000-000000000001"),
            "module_id": uuid.UUID("90000000-0000-0000-0000-000000000001"),
            "content": "Aljabar adalah cabang matematika yang memakai simbol untuk mewakili bilangan.",
            "page_number": 1,
            "embedding_id": "emb-7a-math-1",
            "embedding_values": [0.11, 0.12, 0.13, 0.14],
        },
        {
            "id": uuid.UUID("91000000-0000-0000-0000-000000000002"),
            "module_id": uuid.UUID("90000000-0000-0000-0000-000000000001"),
            "content": "Contoh bentuk aljabar sederhana adalah 2x + 3 dan 5a - 7.",
            "page_number": 2,
            "embedding_id": "emb-7a-math-2",
            "embedding_values": [0.21, 0.22, 0.23, 0.24],
        },
        {
            "id": uuid.UUID("91000000-0000-0000-0000-000000000003"),
            "module_id": uuid.UUID("90000000-0000-0000-0000-000000000002"),
            "content": "Perubahan wujud benda dapat terjadi karena perubahan suhu.",
            "page_number": 1,
            "embedding_id": "emb-7a-ipa-1",
            "embedding_values": [0.31, 0.32, 0.33, 0.34],
        },
        {
            "id": uuid.UUID("91000000-0000-0000-0000-000000000004"),
            "module_id": uuid.UUID("90000000-0000-0000-0000-000000000002"),
            "content": "Mencair, membeku, dan menguap adalah contoh perubahan wujud benda.",
            "page_number": 2,
            "embedding_id": "emb-7a-ipa-2",
            "embedding_values": [0.41, 0.42, 0.43, 0.44],
        },
        {
            "id": uuid.UUID("91000000-0000-0000-0000-000000000005"),
            "module_id": uuid.UUID("90000000-0000-0000-0000-000000000003"),
            "content": "Teks deskripsi menggambarkan objek secara rinci agar pembaca seolah melihat langsung.",
            "page_number": 1,
            "embedding_id": "emb-7b-bindo-1",
            "embedding_values": [0.51, 0.52, 0.53, 0.54],
        },
        {
            "id": uuid.UUID("91000000-0000-0000-0000-000000000006"),
            "module_id": uuid.UUID("90000000-0000-0000-0000-000000000003"),
            "content": "Ciri teks deskripsi mencakup penggunaan kata sifat dan rincian pancaindra.",
            "page_number": 2,
            "embedding_id": "emb-7b-bindo-2",
            "embedding_values": [0.61, 0.62, 0.63, 0.64],
        },
    ],
    "chat_sessions": [
        {
            "id": uuid.UUID("92000000-0000-0000-0000-000000000001"),
            "student_id": uuid.UUID("80000000-0000-0000-0000-000000000001"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000001"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000001"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000001"),
            "title": "Review materi aljabar kelas lama",
        },
        {
            "id": uuid.UUID("92000000-0000-0000-0000-000000000002"),
            "student_id": uuid.UUID("80000000-0000-0000-0000-000000000001"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000003"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
            "title": "Menyusun paragraf deskripsi",
        },
        {
            "id": uuid.UUID("92000000-0000-0000-0000-000000000003"),
            "student_id": uuid.UUID("80000000-0000-0000-0000-000000000003"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000003"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000001"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
            "title": "Soal latihan pecahan",
        },
        {
            "id": uuid.UUID("92000000-0000-0000-0000-000000000004"),
            "student_id": uuid.UUID("80000000-0000-0000-0000-000000000004"),
            "class_id": uuid.UUID("50000000-0000-0000-0000-000000000004"),
            "subject_id": uuid.UUID("20000000-0000-0000-0000-000000000002"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
            "title": "Persiapan eksperimen IPA",
        },
    ],
    "chat_messages": [
        {
            "id": uuid.UUID("93000000-0000-0000-0000-000000000001"),
            "chat_session_id": uuid.UUID("92000000-0000-0000-0000-000000000001"),
            "sender_type": MessageSenderType.STUDENT,
            "message": "Apa itu bentuk aljabar sederhana?",
            "token_used": 28,
        },
        {
            "id": uuid.UUID("93000000-0000-0000-0000-000000000002"),
            "chat_session_id": uuid.UUID("92000000-0000-0000-0000-000000000001"),
            "sender_type": MessageSenderType.AI,
            "message": "Bentuk aljabar sederhana memakai simbol seperti x atau a untuk mewakili bilangan.",
            "token_used": 71,
        },
        {
            "id": uuid.UUID("93000000-0000-0000-0000-000000000003"),
            "chat_session_id": uuid.UUID("92000000-0000-0000-0000-000000000002"),
            "sender_type": MessageSenderType.STUDENT,
            "message": "Bagaimana cara membuat paragraf deskripsi yang baik?",
            "token_used": 24,
        },
        {
            "id": uuid.UUID("93000000-0000-0000-0000-000000000004"),
            "chat_session_id": uuid.UUID("92000000-0000-0000-0000-000000000002"),
            "sender_type": MessageSenderType.AI,
            "message": "Gunakan kata sifat, rincian pancaindra, dan urutan deskripsi yang jelas.",
            "token_used": 66,
        },
        {
            "id": uuid.UUID("93000000-0000-0000-0000-000000000005"),
            "chat_session_id": uuid.UUID("92000000-0000-0000-0000-000000000002"),
            "sender_type": MessageSenderType.STUDENT,
            "message": "Bisa beri contoh kalimat pembuka?",
            "token_used": 18,
        },
        {
            "id": uuid.UUID("93000000-0000-0000-0000-000000000006"),
            "chat_session_id": uuid.UUID("92000000-0000-0000-0000-000000000002"),
            "sender_type": MessageSenderType.AI,
            "message": "Contohnya: Perpustakaan sekolah kami terasa sejuk, rapi, dan penuh buku berwarna-warni.",
            "token_used": 79,
        },
        {
            "id": uuid.UUID("93000000-0000-0000-0000-000000000007"),
            "chat_session_id": uuid.UUID("92000000-0000-0000-0000-000000000003"),
            "sender_type": MessageSenderType.STUDENT,
            "message": "Bagaimana menyelesaikan 3/4 + 1/8?",
            "token_used": 19,
        },
        {
            "id": uuid.UUID("93000000-0000-0000-0000-000000000008"),
            "chat_session_id": uuid.UUID("92000000-0000-0000-0000-000000000003"),
            "sender_type": MessageSenderType.AI,
            "message": "Samakan penyebut menjadi 8, lalu 3/4 menjadi 6/8 sehingga hasilnya 7/8.",
            "token_used": 58,
        },
        {
            "id": uuid.UUID("93000000-0000-0000-0000-000000000009"),
            "chat_session_id": uuid.UUID("92000000-0000-0000-0000-000000000004"),
            "sender_type": MessageSenderType.STUDENT,
            "message": "Apa yang perlu disiapkan sebelum eksperimen perubahan wujud?",
            "token_used": 20,
        },
        {
            "id": uuid.UUID("93000000-0000-0000-0000-000000000010"),
            "chat_session_id": uuid.UUID("92000000-0000-0000-0000-000000000004"),
            "sender_type": MessageSenderType.AI,
            "message": "Siapkan es batu, air hangat, wadah, dan catat perubahan suhu yang terjadi.",
            "token_used": 63,
        },
    ],
    "chat_limits": [
        {
            "id": uuid.UUID("94000000-0000-0000-0000-000000000001"),
            "student_id": uuid.UUID("80000000-0000-0000-0000-000000000001"),
            "date": date(2026, 5, 20),
            "limit_count": 20,
            "used_count": 5,
        },
        {
            "id": uuid.UUID("94000000-0000-0000-0000-000000000002"),
            "student_id": uuid.UUID("80000000-0000-0000-0000-000000000003"),
            "date": date(2026, 5, 20),
            "limit_count": 20,
            "used_count": 20,
        },
    ],
    "class_migrations": [
        {
            "id": uuid.UUID("95000000-0000-0000-0000-000000000001"),
            "student_id": uuid.UUID("80000000-0000-0000-0000-000000000001"),
            "from_class_id": uuid.UUID("50000000-0000-0000-0000-000000000001"),
            "to_class_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "academic_year_id": uuid.UUID("10000000-0000-0000-0000-000000000002"),
            "migrated_by_admin_id": uuid.UUID("30000000-0000-0000-0000-000000000001"),
            "reason": "Kenaikan kelas ke jenjang 7A pada tahun ajaran aktif.",
        },
    ],
    "audit_logs": [
        {
            "id": uuid.UUID("96000000-0000-0000-0000-000000000001"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000001"),
            "action": "user.create",
            "target_type": "users",
            "target_id": uuid.UUID("30000000-0000-0000-0000-000000000002"),
            "description": "Admin membuat akun guru matematika.",
        },
        {
            "id": uuid.UUID("96000000-0000-0000-0000-000000000002"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000001"),
            "action": "class.update",
            "target_type": "classes",
            "target_id": uuid.UUID("50000000-0000-0000-0000-000000000002"),
            "description": "Admin menetapkan wali kelas 7A.",
        },
        {
            "id": uuid.UUID("96000000-0000-0000-0000-000000000003"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000001"),
            "action": "module.archive",
            "target_type": "modules",
            "target_id": uuid.UUID("90000000-0000-0000-0000-000000000004"),
            "description": "Admin mengarsipkan modul ringkasan 8A.",
        },
        {
            "id": uuid.UUID("96000000-0000-0000-0000-000000000004"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000001"),
            "action": "teaching_assignment.delete",
            "target_type": "teaching_assignments",
            "target_id": uuid.UUID("70000000-0000-0000-0000-000000000007"),
            "description": "Contoh log delete assignment untuk kebutuhan audit trail.",
        },
    ],
    "export_logs": [
        {
            "id": uuid.UUID("97000000-0000-0000-0000-000000000001"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000001"),
            "export_type": ExportType.CHAT_HISTORY_PDF,
            "filter_payload": {"role": "admin", "class_id": "50000000-0000-0000-0000-000000000002"},
            "file_url": "exports/admin-chat-history-7a.pdf",
        },
        {
            "id": uuid.UUID("97000000-0000-0000-0000-000000000002"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000006"),
            "export_type": ExportType.CHAT_HISTORY_PDF,
            "filter_payload": {"role": "student", "student_id": "80000000-0000-0000-0000-000000000001"},
            "file_url": "exports/student-ahmad-history.pdf",
        },
    ],
    "moderation_violations": [
        {
            "id": uuid.UUID("98000000-0000-0000-0000-000000000001"),
            "user_id": uuid.UUID("30000000-0000-0000-0000-000000000008"),
            "question": "Berikan jawaban untuk menghina teman di kelas.",
            "violation_type": "harassment",
            "reason": "Permintaan mengandung unsur perundungan.",
            "path": "/api/moderation/check",
        },
    ],
}


def build_seed_blueprint() -> dict[str, list[dict[str, Any]]]:
    return {table_name: [row.copy() for row in rows] for table_name, rows in SEED_BLUEPRINT.items()}


def _ensure_non_production_seed() -> None:
    settings = get_settings()
    if settings.app_env.lower() in {"prod", "production"}:
        raise BadRequestError("Seed demo hard reset ditolak pada environment production.")


async def reset_tables(session) -> None:
    for model in (
        ChatMessage,
        ModuleChunk,
        ModerationViolation,
        AuditLog,
        ExportLog,
        ChatLimit,
        ClassMigration,
        ChatSession,
        LearningModule,
        TeachingAssignment,
        ClassSubject,
        Student,
        SchoolClass,
        Teacher,
        Subject,
        AcademicYear,
        User,
    ):
        await session.execute(delete(model))


async def seed_users_and_profiles(session, blueprint: dict[str, list[dict[str, Any]]]) -> None:
    session.add_all(
        [
            User(
                id=row["id"],
                name=row["name"],
                email=row["email"],
                password_hash=hash_password(row["password"]),
                role=row["role"],
                is_active=row["is_active"],
            )
            for row in blueprint["users"]
        ]
    )
    await session.flush()

    session.add_all([Teacher(**row) for row in blueprint["teachers"]])
    await session.flush()


async def seed_academic_structure(session, blueprint: dict[str, list[dict[str, Any]]]) -> None:
    session.add_all([AcademicYear(**row) for row in blueprint["academic_years"]])
    await session.flush()

    session.add_all([Subject(**row) for row in blueprint["subjects"]])
    await session.flush()

    session.add_all([SchoolClass(**row) for row in blueprint["classes"]])
    await session.flush()

    session.add_all([ClassSubject(**row) for row in blueprint["class_subjects"]])
    await session.flush()

    session.add_all([TeachingAssignment(**row) for row in blueprint["teaching_assignments"]])
    await session.flush()


async def seed_learning_content(session, blueprint: dict[str, list[dict[str, Any]]]) -> None:
    session.add_all([LearningModule(**row) for row in blueprint["modules"]])
    await session.flush()

    session.add_all([ModuleChunk(**row) for row in blueprint["module_chunks"]])
    await session.flush()


async def seed_student_activity(session, blueprint: dict[str, list[dict[str, Any]]]) -> None:
    session.add_all([Student(**row) for row in blueprint["students"]])
    await session.flush()

    session.add_all([ChatSession(**row) for row in blueprint["chat_sessions"]])
    await session.flush()

    session.add_all([ChatMessage(**row) for row in blueprint["chat_messages"]])
    await session.flush()

    session.add_all([ChatLimit(**row) for row in blueprint["chat_limits"]])
    await session.flush()

    session.add_all([ClassMigration(**row) for row in blueprint["class_migrations"]])
    await session.flush()


async def seed_operational_logs(session, blueprint: dict[str, list[dict[str, Any]]]) -> None:
    session.add_all([AuditLog(**row) for row in blueprint["audit_logs"]])
    await session.flush()

    session.add_all([ExportLog(**row) for row in blueprint["export_logs"]])
    await session.flush()

    session.add_all([ModerationViolation(**row) for row in blueprint["moderation_violations"]])
    await session.flush()


async def seed_demo() -> None:
    _ensure_non_production_seed()
    blueprint = build_seed_blueprint()

    async with _get_session_factory()() as session:
        await reset_tables(session)
        await seed_users_and_profiles(session, blueprint)
        await seed_academic_structure(session, blueprint)
        await seed_learning_content(session, blueprint)
        await seed_student_activity(session, blueprint)
        await seed_operational_logs(session, blueprint)
        await session.commit()


def main() -> None:
    asyncio.run(seed_demo())


if __name__ == "__main__":
    main()
