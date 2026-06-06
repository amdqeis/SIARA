from __future__ import annotations

import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.routes import modules as modules_route
from app.api.routes.deps import (
    get_chat_history_service,
    get_chat_service,
    get_class_service,
    get_dashboard_service,
    get_export_service,
    get_import_service,
    get_migration_service,
    get_module_service,
    get_student_service,
    get_subject_service,
    get_teacher_service,
    get_teaching_assignment_service,
)
from app.common.school_user_import import (
    ADMIN_HEADERS,
    ADMIN_SHEET_NAME,
    STUDENT_HEADERS,
    STUDENT_SHEET_NAME,
    TEACHER_HEADERS,
    TEACHER_SHEET_NAME,
    TEMPLATE_DIRECTORY,
    TEMPLATE_FILE_PATH,
    read_xlsx_workbook,
)
from app.core.config import get_settings
from app.core.constants import UserRole
from app.core.exceptions import ConflictError
from app.core.rbac import CurrentUser, get_current_user
from app.main import app


class StubService:
    def __init__(self) -> None:
        self.calls: dict[str, object] = {}

    async def create_module_for_teacher(self, current_user, values, **kwargs):
        self.calls["create_module_for_teacher"] = {
            "current_user": current_user,
            "values": values,
            **kwargs,
        }
        return {
            "id": 1,
            **values,
            "file_path": f"modules/{kwargs['filename'].rsplit('.', 1)[-1].lower()}/2026/05/{kwargs['filename']}",
            "original_filename": kwargs["filename"],
            "stored_filename": kwargs["filename"],
            "file_size": 1024,
            "mime_type": kwargs["content_type"],
            "file_url": f"/static/modules/{kwargs['filename'].rsplit('.', 1)[-1].lower()}/2026/05/{kwargs['filename']}",
            "status": "published",
            "processing_status": "pending",
            "processing_error": None,
            "processed_at": None,
            "chunk_count": 0,
        }

    async def update_teacher_module(self, current_user, module_id, values, **kwargs):
        self.calls["update_teacher_module"] = {
            "current_user": current_user,
            "module_id": module_id,
            "values": values,
            **kwargs,
        }
        filename = kwargs.get("filename") or "modul-ipa.pdf"
        content_type = kwargs.get("content_type") or "application/pdf"
        extension = filename.rsplit(".", 1)[-1].lower()
        return {
            "id": module_id,
            **values,
            "file_path": f"modules/{extension}/2026/05/{filename}",
            "original_filename": filename,
            "stored_filename": filename,
            "file_size": 1024,
            "mime_type": content_type,
            "file_url": f"/static/modules/{extension}/2026/05/{filename}",
            "status": "published",
            "processing_status": "pending" if kwargs.get("filename") else "processed",
            "processing_error": None,
            "processed_at": None if kwargs.get("filename") else "2026-05-26T00:00:00+00:00",
            "chunk_count": 0 if kwargs.get("filename") else 3,
        }

    async def delete_teacher_module(self, current_user, module_id):
        self.calls["delete_teacher_module"] = {
            "current_user": current_user,
            "module_id": module_id,
        }
        return {"deleted": True, "id": module_id}

    async def list_teaching_assignments(self):
        self.calls["list_teaching_assignments"] = True
        return [
            {
                "id": 11,
                "teacher_id": 3,
                "class_id": 1,
                "subject_id": 2,
                "academic_year_id": 4,
                "teacher_name": "Bu Guru",
                "teacher_nip": "NIP003",
                "class_name": "7A",
                "subject_name": "Matematika",
                "subject_code": "MTK",
                "academic_year_name": "2025/2026",
                "teacher": {"id": 3, "name": "Bu Guru", "nip": "NIP003", "is_active": True},
                "class": {"id": 1, "name": "7A", "grade_level": 7},
                "subject": {"id": 2, "name": "Matematika", "code": "MTK"},
                "academic_year": {"id": 4, "name": "2025/2026", "is_active": True},
            }
        ]

    async def create_teaching_assignment(self, values, *, actor=None):
        self.calls["create_teaching_assignment"] = {"values": values, "actor": actor}
        return {
            "id": 21,
            **values,
            "teacher_name": "Bu Guru",
            "class_name": "7A",
            "subject_name": "Matematika",
            "academic_year_name": "2025/2026",
        }

    async def update_teaching_assignment(self, assignment_id, values, *, actor=None):
        self.calls["update_teaching_assignment"] = {
            "assignment_id": assignment_id,
            "values": values,
            "actor": actor,
        }
        return {
            "id": assignment_id,
            "teacher_id": values.get("teacher_id") or 3,
            "class_id": values.get("class_id") or 1,
            "subject_id": values.get("subject_id") or 2,
            "academic_year_id": values.get("academic_year_id") or 4,
            "teacher_name": "Bu Guru",
            "class_name": "7A",
            "subject_name": "Matematika",
            "academic_year_name": "2025/2026",
        }

    async def delete_teaching_assignment(self, assignment_id, *, actor=None):
        self.calls["delete_teaching_assignment"] = {"assignment_id": assignment_id, "actor": actor}
        return {"deleted": True, "id": assignment_id}

    async def delete_admin_module(self, module_id, current_user):
        self.calls["delete_admin_module"] = {
            "current_user": current_user,
            "module_id": module_id,
        }
        return {"deleted": True, "id": module_id}

    async def authorize_module_download(self, current_user, module_id):
        self.calls["authorize_module_download"] = {
            "current_user": current_user,
            "module_id": module_id,
        }
        return {
            "file_path": "modules/pdf/2026/05/modul-ipa-demo.pdf",
            "mime_type": "application/pdf",
        }

    async def delete_chat_session(self, current_user, session_id):
        self.calls["delete_chat_session"] = {
            "current_user": current_user,
            "session_id": session_id,
        }
        return {"deleted": True, "id": session_id}

    async def create_chat_history_export(self, current_user, filters):
        self.calls["create_chat_history_export"] = {
            "current_user": current_user,
            "filters": filters,
        }
        return {
            "id": 21,
            "file_url": "exports/chat-history-20260605.pdf",
            "exported_count": 5,
        }

    async def authorize_export_download(self, current_user, export_id):
        self.calls["authorize_export_download"] = {
            "current_user": current_user,
            "export_id": export_id,
        }
        return {
            "file_path": "exports/chat-history-20260605.pdf",
            "mime_type": "application/pdf",
            "filename": "chat-history-20260605.pdf",
        }

    async def list_teacher_chat_history(self, current_user, **kwargs):
        self.calls.setdefault("list_teacher_chat_history_calls", []).append({
            "current_user": current_user,
            **kwargs,
        })
        return {
            "items": [
                {
                    "id": 31,
                    "student_name": "Siswa A",
                    "student_initials": "SA",
                    "student_color": "#1a6b45",
                    "class_name": "7A",
                    "subject_name": "Matematika",
                    "topic": "Pecahan",
                    "date": "05 Jun, 10:30",
                    "question_count": 2,
                    "messages": [],
                }
            ],
            "total": 1,
            "page": kwargs["page"],
            "page_size": kwargs["page_size"],
        }

    async def preview_migration(self, from_class_id, to_class_id, mode, student_ids):
        self.calls["preview_migration"] = {
            "from_class_id": from_class_id,
            "to_class_id": to_class_id,
            "mode": mode,
            "student_ids": student_ids,
        }
        return [{"id": 8, "name": "Siswa A", "nis": "NIS-8", "email": "a@example.com"}]

    async def confirm_migration(self, current_user, values):
        self.calls["confirm_migration"] = {
            "current_user": current_user,
            "values": values,
        }
        return {"migrated_count": 12}

    async def process_module(self, module_id, force_reindex=False):
        self.calls["process_module"] = {"module_id": module_id, "force_reindex": force_reindex}
        return {"processed_chunks": 3, "module_id": str(module_id)}

    async def dashboard_summary(self, current_user):
        self.calls["dashboard_summary"] = {"current_user": current_user}
        return {
            "stats": {
                "total_kelas": 2,
                "total_mapel": 3,
                "total_modul": 4,
                "total_chat_today": 5,
                "total_students_in_scope": 6,
            },
            "classes": [
                {
                    "id": 1,
                    "name": "7A",
                    "subject": "Matematika",
                    "academic_year": "2025/2026",
                    "total_students": 30,
                }
            ],
            "homeroom": {
                "classes": [
                    {
                        "id": 1,
                        "class_name": "7A",
                        "academic_year": "2025/2026",
                        "total_students": 30,
                        "active_today": 4,
                        "most_active": {"name": "Siswa A", "questions": 8},
                    }
                ],
                "total_students": 30,
                "active_today": 4,
            },
            "activities": [
                {
                    "id": 1,
                    "type": "chat",
                    "text": "Siswa A bertanya 2x di Matematika",
                    "student": "Siswa A",
                    "class": "7A",
                    "time": "05 Jun, 10:30",
                    "status": "2 pertanyaan",
                    "status_type": "success",
                }
            ],
            "chart_data": {
                "labels": ["01 Jun", "02 Jun"],
                "values": [1, 2],
            },
            "generated_at": "2026-06-05T00:00:00+00:00",
        }

    async def get_my_profile(self, current_user):
        self.calls["get_my_profile"] = {"current_user": current_user}
        return {
            "id": 3,
            "name": "Bu Guru",
            "email": "guru@example.com",
            "role": "teacher",
            "nip": "NIP003",
            "phone": "08123456789",
            "address": "Jl. Sekolah 1",
            "is_active": True,
            "homeroom_classes": [
                {
                    "id": 1,
                    "name": "7A",
                    "academic_year_name": "2025/2026",
                    "total_students": 30,
                },
                {
                    "id": 2,
                    "name": "8B",
                    "academic_year_name": "2025/2026",
                    "total_students": 28,
                },
            ],
            "teaching_assignments": [
                {
                    "id": 11,
                    "teacher_id": 3,
                    "class_id": 1,
                    "subject_id": 2,
                    "academic_year_id": 4,
                    "name": "7A",
                    "class_name": "7A",
                    "subject_name": "Matematika",
                    "subject_code": "MTK",
                    "academic_year_name": "2025/2026",
                    "total_students": 30,
                    "is_homeroom": True,
                    "class": {"id": 1, "name": "7A"},
                    "subject": {"id": 2, "name": "Matematika", "code": "MTK"},
                    "academic_year": {"id": 4, "name": "2025/2026"},
                },
                {
                    "id": 12,
                    "teacher_id": 3,
                    "class_id": 2,
                    "subject_id": 3,
                    "academic_year_id": 4,
                    "name": "8B",
                    "class_name": "8B",
                    "subject_name": "IPA",
                    "subject_code": "IPA",
                    "academic_year_name": "2025/2026",
                    "total_students": 28,
                    "is_homeroom": False,
                    "class": {"id": 2, "name": "8B"},
                    "subject": {"id": 3, "name": "IPA", "code": "IPA"},
                    "academic_year": {"id": 4, "name": "2025/2026"},
                },
            ],
        }

    async def get_admin_module(self, module_id):
        self.calls["get_admin_module"] = {"module_id": module_id}
        return {
            "id": module_id,
            "title": "Modul IPA",
            "file_path": "modules/pdf/2026/05/modul-ipa-demo.pdf",
            "original_filename": "modul-ipa.pdf",
            "stored_filename": "modul-ipa-demo.pdf",
            "file_size": 1024,
            "mime_type": "application/pdf",
            "file_url": "/static/modules/pdf/2026/05/modul-ipa-demo.pdf",
            "status": "published",
            "processing_status": "processed",
            "processing_error": None,
            "processed_at": "2026-05-26T00:00:00+00:00",
            "chunk_count": 2,
        }

    async def import_students_from_csv(self, csv_bytes, *, actor, dry_run):
        self.calls["import_students_from_csv"] = {
            "csv_bytes": csv_bytes,
            "actor": actor,
            "dry_run": dry_run,
        }
        return {"created_count": 0, "error_count": 0, "dry_run": dry_run}

    async def import_students_from_excel(self, excel_bytes, *, actor, dry_run):
        self.calls["import_students_from_excel"] = {
            "excel_bytes": excel_bytes,
            "actor": actor,
            "dry_run": dry_run,
        }
        return {"created_count": 0, "error_count": 0, "dry_run": dry_run, "source": "xlsx"}

    async def import_school_users_from_excel(self, excel_bytes, *, actor, dry_run):
        self.calls["import_school_users_from_excel"] = {
            "excel_bytes": excel_bytes,
            "actor": actor,
            "dry_run": dry_run,
        }
        return {
            "processed_count": 3,
            "valid_count": 3,
            "created_count": 0 if dry_run else 3,
            "error_count": 0,
            "errors": [],
            "dry_run": dry_run,
        }

    async def create_chat_message(self, current_user, session_id, message, *, request_path=None):
        self.calls["create_chat_message"] = {
            "current_user": current_user,
            "session_id": session_id,
            "message": message,
            "request_path": request_path,
        }
        return {"session_id": str(session_id), "message": message}

    async def bulk_delete_school_users(self, *, role, ids, actor):
        self.calls["bulk_delete_school_users"] = {
            "role": role,
            "ids": ids,
            "actor": actor,
        }
        return {
            "deleted_count": len(ids),
            "skipped_current_user_count": 0,
            "deleted_ids": ids,
        }

    async def list_admin_subjects(self, **kwargs):
        self.calls["list_admin_subjects"] = kwargs
        return {
            "items": [
                {
                    "id": 7,
                    "name": "Matematika",
                    "code": "MTK",
                    "assigned_class_count": 3,
                }
            ],
            "total": 1,
            "page": kwargs["page"],
            "page_size": kwargs["page_size"],
        }

    async def list_admin_classes(self, **kwargs):
        self.calls["list_admin_classes"] = kwargs
        return {
            "items": [
                {
                    "id": 1,
                    "name": "7 Zubair",
                    "grade_level": 7,
                    "homeroom_teacher_id": 3,
                    "homeroom_teacher": {
                        "id": 3,
                        "user_id": 13,
                        "name": "Bu Wali",
                        "nip": "NIP-3",
                    },
                    "homeroom_teacher_name": "Bu Wali",
                    "subject_count": 2,
                    "assigned_subject_ids": [2, 4],
                }
            ],
            "total": 1,
            "page": kwargs["page"],
            "page_size": kwargs["page_size"],
        }

    async def get_admin_subject_detail(self, subject_id):
        self.calls["get_admin_subject_detail"] = {"subject_id": subject_id}
        return {
            "id": subject_id,
            "name": "Matematika",
            "code": "MTK",
            "assigned_class_count": 2,
            "assigned_class_ids": [1, 3],
            "assigned_classes": [{"id": 1, "name": "7A"}, {"id": 3, "name": "8A"}],
        }

    async def create_subject(self, values, *, actor):
        self.calls["create_subject"] = {"values": values, "actor": actor}
        return {"id": 7, "assigned_class_count": 0, **values}

    async def update_subject(self, subject_id, values, *, actor):
        self.calls["update_subject"] = {
            "subject_id": subject_id,
            "values": values,
            "actor": actor,
        }
        return {"id": subject_id, "name": "Matematika", "code": "MTK", **values}

    async def delete_subject(self, subject_id, *, actor):
        self.calls["delete_subject"] = {"subject_id": subject_id, "actor": actor}
        return {"deleted": True, "id": subject_id, "detached_class_count": 2}

    async def assign_subject_classes(self, *, subject_id, class_ids, actor):
        self.calls["assign_subject_classes"] = {
            "subject_id": subject_id,
            "class_ids": class_ids,
            "actor": actor,
        }
        return {
            "subject_id": subject_id,
            "assigned_count": len(class_ids),
            "added_count": 1,
            "removed_count": 0,
            "class_ids": class_ids,
        }


def override_user(role: UserRole) -> CurrentUser:
    return CurrentUser(
        id=1,
        name=f"{role.value.title()} User",
        email=f"{role.value}@example.com",
        role=role,
        is_active=True,
    )


@pytest.mark.anyio
async def test_settings_load_backend_env_from_repo_root(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    get_settings.cache_clear()

    settings = get_settings()
    env_path = Path(__file__).resolve().parents[1] / ".env"
    expected_database_url = next(
        line.split("=", 1)[1].strip()
        for line in env_path.read_text().splitlines()
        if line.startswith("DATABASE_URL=")
    )

    assert settings.database_url == expected_database_url
    assert settings.gemini_api_key is not None


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("payload_value", "expected_fragment"),
    [
        ('{"title":"Modul IPA","description":"Bab 1","class_id":1', "Payload modul tidak valid."),
        (
            json.dumps(
                {
                    "title": "Modul IPA",
                    "description": "Bab 1",
                    "subject_id": 2,
                }
            ),
            "Payload modul tidak valid.",
        ),
    ],
)
async def test_teacher_module_upload_rejects_invalid_payload(
    payload_value: str,
    expected_fragment: str,
) -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_module_service] = lambda: stub

    payload = {
        "payload": (None, payload_value),
        "file": ("modul.pdf", build_pdf_bytes("Isi modul IPA"), "application/pdf"),
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/teacher/modules", files=payload)

    app.dependency_overrides.clear()

    assert response.status_code == 400
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "BAD_REQUEST"
    assert expected_fragment in body["error"]["message"]


@pytest.mark.anyio
async def test_teacher_module_upload_accepts_real_pdf_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_module_service] = lambda: stub

    real_pdf = Path(__file__).parent / "buku siswa ipa semester 2_compressed.pdf"
    payload = {
        "payload": (
            None,
            json.dumps(
                {
                    "title": "Modul IPA",
                    "description": "Bab 1",
                    "class_id": 1,
                    "subject_id": 2,
                }
            ),
        ),
        "file": (real_pdf.name, real_pdf.read_bytes(), "application/pdf"),
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/teacher/modules", files=payload)

    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert stub.calls["create_module_for_teacher"]["filename"] == real_pdf.name
    assert body["data"]["mime_type"] == "application/pdf"
    assert body["data"]["processing_status"] == "pending"


@pytest.mark.anyio
async def test_teacher_module_upload_accepts_multipart_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_module_service] = lambda: stub

    payload = {
        "payload": (
            None,
            json.dumps(
                {
                    "title": "Modul IPA",
                    "description": "Bab 1",
                    "class_id": 1,
                    "subject_id": 2,
                }
            ),
        ),
        "file": ("modul.pdf", build_pdf_bytes("Isi modul IPA"), "application/pdf"),
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/teacher/modules", files=payload)

    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert stub.calls["create_module_for_teacher"]["filename"] == "modul.pdf"
    assert stub.calls["create_module_for_teacher"]["values"]["title"] == "Modul IPA"
    assert body["data"]["mime_type"] == "application/pdf"
    assert body["data"]["status"] == "published"
    assert body["data"]["processing_status"] == "pending"
    assert body["data"]["chunk_count"] == 0


@pytest.mark.anyio
async def test_teacher_module_upload_accepts_docx_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_module_service] = lambda: stub

    payload = {
        "payload": (
            None,
            json.dumps(
                {
                    "title": "Modul Bahasa",
                    "description": "Bab 2",
                    "class_id": 1,
                    "subject_id": 2,
                }
            ),
        ),
        "file": (
            "modul.docx",
            build_docx_bytes("Isi modul DOCX"),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ),
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/teacher/modules", files=payload)

    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["data"]["mime_type"] == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    assert stub.calls["create_module_for_teacher"]["filename"] == "modul.docx"
    assert body["data"]["processing_status"] == "pending"


@pytest.mark.anyio
async def test_teacher_module_upload_accepts_pptx_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_module_service] = lambda: stub

    payload = {
        "payload": (
            None,
            json.dumps(
                {
                    "title": "Modul Presentasi",
                    "description": "Bab 3",
                    "class_id": 1,
                    "subject_id": 2,
                }
            ),
        ),
        "file": (
            "modul.pptx",
            build_pptx_bytes(["Slide 1", "Slide 2"]),
            "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        ),
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/teacher/modules", files=payload)

    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["data"]["mime_type"] == "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    assert stub.calls["create_module_for_teacher"]["filename"] == "modul.pptx"
    assert body["data"]["processing_status"] == "pending"


@pytest.mark.anyio
async def test_teacher_module_update_accepts_docx_and_reprocesses() -> None:
    background_calls: list[tuple[int, bool]] = []

    class FakeMvpService(StubService):
        @staticmethod
        async def process_module_background(module_id: int, force_reindex: bool = False) -> None:
            background_calls.append((module_id, force_reindex))

    stub = FakeMvpService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_module_service] = lambda: stub
    original_mvp_service = modules_route.ModuleService
    modules_route.ModuleService = FakeMvpService

    payload = {
        "payload": (
            None,
            json.dumps(
                {
                    "title": "Modul Bahasa Revisi",
                    "description": "Revisi",
                }
            ),
        ),
        "file": (
            "modul-revisi.docx",
            build_docx_bytes("Isi modul DOCX revisi"),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ),
    }

    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.put("/api/teacher/modules/7", files=payload)
    finally:
        modules_route.ModuleService = original_mvp_service
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["update_teacher_module"]["module_id"] == 7
    assert stub.calls["update_teacher_module"]["filename"] == "modul-revisi.docx"
    assert response.json()["data"]["mime_type"] == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    assert response.json()["data"]["processing_status"] == "pending"
    assert background_calls == [(7, True)]


@pytest.mark.anyio
async def test_teacher_module_delete_returns_standard_success() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_module_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.delete("/api/teacher/modules/7")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["delete_teacher_module"]["module_id"] == 7
    assert stub.calls["delete_teacher_module"]["current_user"].role == UserRole.TEACHER
    assert response.json()["data"] == {"deleted": True, "id": 7}


@pytest.mark.anyio
async def test_teacher_chat_history_route_scopes_data_by_tab() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_chat_history_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        mapel_response = await client.get("/api/teacher/chat-history", params={"scope": "mapel"})
        wali_response = await client.get("/api/teacher/chat-history", params={"scope": "wali"})

    app.dependency_overrides.clear()

    assert mapel_response.status_code == 200
    assert wali_response.status_code == 200
    assert [call["scope"] for call in stub.calls["list_teacher_chat_history_calls"]] == ["mapel", "wali"]
    assert mapel_response.json()["data"]["items"][0]["subject_name"] == "Matematika"


@pytest.mark.anyio
async def test_teacher_dashboard_route_returns_frontend_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_dashboard_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/teacher/dashboard")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["dashboard_summary"]["current_user"].role == UserRole.TEACHER
    body = response.json()["data"]
    assert body["stats"]["total_kelas"] == 2
    assert body["classes"][0]["subject"] == "Matematika"
    assert body["homeroom"]["classes"][0]["class_name"] == "7A"
    assert body["activities"][0]["type"] == "chat"
    assert body["chart_data"]["labels"] == ["01 Jun", "02 Jun"]


@pytest.mark.anyio
async def test_teacher_profile_route_returns_profile_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_teacher_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/teacher/profile")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["get_my_profile"]["current_user"].role == UserRole.TEACHER
    body = response.json()["data"]
    assert body["role"] == "teacher"
    assert body["phone"] == "08123456789"
    assert len(body["homeroom_classes"]) == 2
    assert body["teaching_assignments"][0]["subject_name"] == "Matematika"


@pytest.mark.anyio
async def test_teacher_module_download_route_returns_file_response(tmp_path) -> None:
    stub = StubService()
    storage_root = tmp_path / "storage"
    module_path = storage_root / "modules" / "pdf" / "2026" / "05" / "modul-ipa-demo.pdf"
    module_path.parent.mkdir(parents=True, exist_ok=True)
    module_path.write_bytes(build_pdf_bytes("Unduhan modul guru"))

    async def authorize_module_download(current_user, module_id):
        stub.calls["authorize_module_download"] = {
            "current_user": current_user,
            "module_id": module_id,
        }
        return {
            "file_path": "modules/pdf/2026/05/modul-ipa-demo.pdf",
            "mime_type": "application/pdf",
        }

    stub.authorize_module_download = authorize_module_download
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_module_service] = lambda: stub
    settings = get_settings()
    original_storage_dir = settings.storage_dir
    settings.storage_dir = storage_root

    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/api/files/modules/7/download")
    finally:
        settings.storage_dir = original_storage_dir

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["authorize_module_download"]["module_id"] == 7
    assert response.headers["content-type"].startswith("application/pdf")


@pytest.mark.anyio
async def test_teacher_chat_history_export_and_download_routes_work(tmp_path) -> None:
    stub = StubService()
    export_file = tmp_path / "chat-history-20260605.pdf"
    export_file.write_bytes(build_pdf_bytes("Ekspor histori chat"))

    async def authorize_export_download(current_user, export_id):
        stub.calls["authorize_export_download"] = {
            "current_user": current_user,
            "export_id": export_id,
        }
        return {
            "file_path": str(export_file),
            "mime_type": "application/pdf",
            "filename": export_file.name,
        }

    stub.authorize_export_download = authorize_export_download
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_export_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        export_response = await client.post(
            "/api/exports/chat-history/pdf",
            json={"filters": {"scope": "wali", "class_id": 1, "search": "mat"}},
        )
        download_response = await client.get("/api/files/exports/21/download")

    app.dependency_overrides.clear()

    assert export_response.status_code == 200
    assert stub.calls["create_chat_history_export"]["filters"] == {"scope": "wali", "class_id": 1, "search": "mat"}
    assert export_response.json()["data"]["exported_count"] == 5
    assert download_response.status_code == 200
    assert stub.calls["authorize_export_download"]["export_id"] == 21
    assert download_response.headers["content-type"].startswith("application/pdf")


@pytest.mark.anyio
async def test_admin_module_detail_returns_metadata() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_module_service] = lambda: stub
    module_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get(f"/api/admin/modules/{module_id}")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["get_admin_module"]["module_id"] == module_id
    assert response.json()["data"]["file_url"] == "/static/modules/pdf/2026/05/modul-ipa-demo.pdf"
    assert response.json()["data"]["processing_status"] == "processed"
    assert response.json()["data"]["chunk_count"] == 2


@pytest.mark.anyio
async def test_admin_module_delete_returns_standard_success() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_module_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.delete("/api/admin/modules/7")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["delete_admin_module"]["module_id"] == 7
    assert stub.calls["delete_admin_module"]["current_user"].role == UserRole.ADMIN
    assert response.json()["data"] == {"deleted": True, "id": 7}


@pytest.mark.anyio
async def test_student_import_accepts_csv_upload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_import_service] = lambda: stub

    csv_content = b"name,email,password,nis,class_id,gender,date_of_birth,phone,address\n"
    csv_content += b"Arrafi,student@example.com,secret,123,1,L,2010-01-01,08123,Jl. Test\n"

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/admin/students/import",
            files={"file": ("students.csv", csv_content, "text/csv")},
            data={"dry_run": "true"},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["import_students_from_csv"]["dry_run"] is True
    assert b"student@example.com" in stub.calls["import_students_from_csv"]["csv_bytes"]


@pytest.mark.anyio
async def test_student_import_accepts_xlsx_upload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_import_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/admin/students/import",
            files={
                "file": (
                    "students.xlsx",
                    build_xlsx_bytes(
                        [
                            ["name", "email", "password", "nis", "class_id", "gender", "date_of_birth", "phone", "address"],
                            ["Arrafi", "student@example.com", "secret", "123", "1", "L", "2010-01-01", "08123", "Jl. Test"],
                        ]
                    ),
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
            data={"dry_run": "false"},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["import_students_from_excel"]["dry_run"] is False


@pytest.mark.anyio
async def test_school_user_import_accepts_xlsx_upload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_import_service] = lambda: stub

    workbook_bytes = build_named_xlsx_bytes(
        {
            "Guide": [["Bagian", "Instruksi"], ["Tujuan", "Import massal"]],
            "Admin": [ADMIN_HEADERS, ["Admin Satu", "admin1@example.com", "secret123"]],
            "Guru": [TEACHER_HEADERS, ["Guru Satu", "guru1@example.com", "secret123", "NIP001", "7A", "7A|Matematika"]],
            "Siswa": [STUDENT_HEADERS, ["Siswa Satu", "siswa1@example.com", "secret123", "NIS001", "7A"]],
        }
    )

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/admin/users/import",
            files={
                "file": (
                    "users.xlsx",
                    workbook_bytes,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
            data={"dry_run": "true"},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["import_school_users_from_excel"]["dry_run"] is True
    assert stub.calls["import_school_users_from_excel"]["excel_bytes"] == workbook_bytes


@pytest.mark.anyio
async def test_school_user_import_rejects_non_xlsx_upload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_import_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/admin/users/import",
            files={"file": ("users.csv", b"name,email,password\n", "text/csv")},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"
    assert "import_school_users_from_excel" not in stub.calls


@pytest.mark.anyio
async def test_school_user_template_download_returns_expected_workbook() -> None:
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    assert TEMPLATE_FILE_PATH.exists(), "TemplateImportUser.xlsx harus tersedia di repo untuk test ini."

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/admin/users/import/template")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.headers["content-type"].startswith(
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    assert "attachment; filename=" in response.headers["content-disposition"]

    workbook = read_xlsx_workbook(response.content)
    assert list(workbook)[:4] == ["Guide", ADMIN_SHEET_NAME, TEACHER_SHEET_NAME, STUDENT_SHEET_NAME]
    assert workbook[ADMIN_SHEET_NAME][0].values == ADMIN_HEADERS
    assert workbook[TEACHER_SHEET_NAME][0].values == TEACHER_HEADERS
    assert workbook[STUDENT_SHEET_NAME][0].values == STUDENT_HEADERS


@pytest.mark.anyio
async def test_school_user_template_download_returns_404_when_missing() -> None:
    from app.api.routes import users as users_route

    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    original_path = users_route.TEMPLATE_FILE_PATH
    users_route.TEMPLATE_FILE_PATH = TEMPLATE_DIRECTORY / "missing-template.xlsx"

    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/api/admin/users/import/template")
    finally:
        users_route.TEMPLATE_FILE_PATH = original_path

    app.dependency_overrides.clear()

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


@pytest.mark.anyio
async def test_admin_classes_list_route_returns_enriched_display_fields() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_class_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get(
            "/api/admin/classes",
            params={"page": 2, "page_size": 10},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["list_admin_classes"] == {"page": 2, "page_size": 10}
    item = response.json()["data"]["items"][0]
    assert item["homeroom_teacher_name"] == "Bu Wali"
    assert item["homeroom_teacher"]["nip"] == "NIP-3"
    assert item["subject_count"] == 2
    assert item["assigned_subject_ids"] == [2, 4]


@pytest.mark.anyio
async def test_module_processing_route_only_needs_force_reindex_body() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_module_service] = lambda: stub
    module_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            f"/api/admin/modules/{module_id}/process",
            json={"force_reindex": True},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["process_module"]["module_id"] == module_id
    assert stub.calls["process_module"]["force_reindex"] is True


@pytest.mark.anyio
async def test_bulk_delete_users_route_passes_role_and_ids_to_service() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_student_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/admin/users/bulk-delete",
            json={"role": "teacher", "ids": [2, 3, 5]},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["bulk_delete_school_users"]["role"] == "teacher"
    assert stub.calls["bulk_delete_school_users"]["ids"] == [2, 3, 5]
    assert response.json()["data"]["deleted_count"] == 3


@pytest.mark.anyio
async def test_admin_subjects_list_route_accepts_pagination_and_sort_query() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_subject_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get(
            "/api/admin/subjects",
            params={
                "page": 2,
                "page_size": 15,
                "search": "mat",
                "sort_by": "assigned_class_count",
                "sort_direction": "desc",
            },
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["list_admin_subjects"] == {
        "page": 2,
        "page_size": 15,
        "search": "mat",
        "sort_by": "assigned_class_count",
        "sort_direction": "desc",
    }
    assert response.json()["data"]["items"][0]["code"] == "MTK"


@pytest.mark.anyio
async def test_admin_subject_detail_route_returns_assignment_state() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_subject_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/admin/subjects/7")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["get_admin_subject_detail"]["subject_id"] == 7
    assert response.json()["data"]["assigned_class_ids"] == [1, 3]


@pytest.mark.anyio
async def test_admin_subject_create_route_passes_code_to_service() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_subject_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/admin/subjects",
            json={"name": "Matematika", "code": "mtk"},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["create_subject"]["values"] == {"name": "Matematika", "code": "mtk", "description": None}


@pytest.mark.anyio
async def test_admin_subject_update_route_forwards_partial_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_subject_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.put(
            "/api/admin/subjects/7",
            json={"code": "MTK-2"},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["update_subject"]["subject_id"] == 7
    assert stub.calls["update_subject"]["values"] == {"code": "MTK-2"}


@pytest.mark.anyio
async def test_admin_subject_delete_route_uses_service_delete() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_subject_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.delete("/api/admin/subjects/7")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["delete_subject"]["subject_id"] == 7
    assert response.json()["data"]["detached_class_count"] == 2


@pytest.mark.anyio
async def test_admin_subject_assign_classes_route_forwards_full_class_set() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_class_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/admin/subjects/7/assign-classes",
            json={"class_ids": [1, 3, 5]},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["assign_subject_classes"]["subject_id"] == 7
    assert stub.calls["assign_subject_classes"]["class_ids"] == [1, 3, 5]
    assert response.json()["data"]["assigned_count"] == 3


@pytest.mark.anyio
async def test_admin_subject_delete_route_propagates_conflict_when_subject_is_used() -> None:
    class ConflictStub(StubService):
        async def delete_subject(self, subject_id, *, actor):
            self.calls["delete_subject"] = {"subject_id": subject_id, "actor": actor}
            raise ConflictError("Mata pelajaran masih dipakai pada modul dan tidak bisa dihapus.")

    stub = ConflictStub()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_subject_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.delete("/api/admin/subjects/7")

    app.dependency_overrides.clear()

    assert response.status_code == 409
    assert stub.calls["delete_subject"]["subject_id"] == 7
    assert response.json()["error"]["message"] == "Mata pelajaran masih dipakai pada modul dan tidak bisa dihapus."


@pytest.mark.anyio
async def test_admin_teaching_assignments_list_route_returns_relational_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_teaching_assignment_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/admin/teaching-assignments")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["list_teaching_assignments"] is True
    body = response.json()["data"]
    assert body[0]["teacher_name"] == "Bu Guru"
    assert body[0]["class_name"] == "7A"
    assert body[0]["academic_year_name"] == "2025/2026"


@pytest.mark.anyio
async def test_admin_teaching_assignments_create_route_forwards_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_teaching_assignment_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/admin/teaching-assignments",
            json={
                "teacher_id": 3,
                "class_id": 1,
                "subject_id": 2,
                "academic_year_id": 4,
            },
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["create_teaching_assignment"]["values"] == {
        "teacher_id": 3,
        "class_id": 1,
        "subject_id": 2,
        "academic_year_id": 4,
    }
    assert response.json()["data"]["teacher_name"] == "Bu Guru"


@pytest.mark.anyio
async def test_admin_teaching_assignments_update_route_forwards_partial_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_teaching_assignment_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.put(
            "/api/admin/teaching-assignments/11",
            json={"class_id": 2},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["update_teaching_assignment"]["assignment_id"] == 11
    assert stub.calls["update_teaching_assignment"]["values"] == {
        "teacher_id": None,
        "class_id": 2,
        "subject_id": None,
        "academic_year_id": None,
    }
    assert response.json()["data"]["class_id"] == 2


@pytest.mark.anyio
async def test_admin_teaching_assignments_delete_route_uses_service_delete() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_teaching_assignment_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.delete("/api/admin/teaching-assignments/11")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["delete_teaching_assignment"]["assignment_id"] == 11
    assert response.json()["data"]["deleted"] is True


@pytest.mark.anyio
async def test_admin_class_migration_preview_uses_all_students_mode() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_migration_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/admin/class-migrations/preview",
            json={
                "from_class_id": 1,
                "to_class_id": 2,
                "mode": "all",
            },
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["preview_migration"] == {
        "from_class_id": 1,
        "to_class_id": 2,
        "mode": "all",
        "student_ids": [],
    }
    assert response.json()["data"][0]["name"] == "Siswa A"


@pytest.mark.anyio
async def test_admin_class_migration_confirm_uses_all_students_mode() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_migration_service] = lambda: stub

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/admin/class-migrations",
            json={
                "from_class_id": 1,
                "to_class_id": 2,
                "academic_year_id": 3,
                "mode": "all",
                "reason": "Naik kelas",
            },
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["confirm_migration"]["values"] == {
        "from_class_id": 1,
        "to_class_id": 2,
        "academic_year_id": 3,
        "mode": "all",
        "student_ids": [],
        "reason": "Naik kelas",
    }
    assert response.json()["data"] == {"migrated_count": 12}


def build_pdf_bytes(text: str = "Halo PDF siswa") -> bytes:
    body = f"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 144] /Contents 4 0 R >>
endobj
4 0 obj
<< /Length 44 >>
stream
BT
/F1 12 Tf
72 100 Td
({text}) Tj
ET
endstream
endobj
xref
0 5
0000000000 65535 f 
0000000010 00000 n 
0000000063 00000 n 
0000000122 00000 n 
0000000198 00000 n 
trailer
<< /Root 1 0 R /Size 5 >>
startxref
292
%%EOF
"""
    return body.encode("utf-8")


def build_docx_bytes(text: str) -> bytes:
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        archive.writestr(
            "[Content_Types].xml",
            (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                '<Override PartName="/word/document.xml" '
                'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                "</Types>"
            ),
        )
        archive.writestr(
            "word/document.xml",
            f"""<?xml version="1.0" encoding="UTF-8"?>
            <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
              <w:body><w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:body>
            </w:document>""",
        )
    return buffer.getvalue()


def build_pptx_bytes(slides: list[str]) -> bytes:
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        archive.writestr(
            "[Content_Types].xml",
            (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                '<Override PartName="/ppt/presentation.xml" '
                'ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
                + "".join(
                    f'<Override PartName="/ppt/slides/slide{index}.xml" '
                    'ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
                    for index, _slide in enumerate(slides, start=1)
                )
                + "</Types>"
            ),
        )
        for index, slide in enumerate(slides, start=1):
            archive.writestr(
                f"ppt/slides/slide{index}.xml",
                f"""<?xml version="1.0" encoding="UTF-8"?>
                <p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
                       xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
                  <p:cSld><p:spTree><p:sp><p:txBody><a:p><a:r><a:t>{slide}</a:t></a:r></a:p></p:txBody></p:sp></p:spTree></p:cSld>
                </p:sld>""",
            )
    return buffer.getvalue()


def build_xlsx_bytes(rows: list[list[str]]) -> bytes:
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        archive.writestr(
            "[Content_Types].xml",
            (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                '<Override PartName="/xl/workbook.xml" '
                'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                '<Override PartName="/xl/worksheets/sheet1.xml" '
                'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                '<Override PartName="/xl/sharedStrings.xml" '
                'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
                "</Types>"
            ),
        )
        archive.writestr(
            "xl/workbook.xml",
            """<?xml version="1.0" encoding="UTF-8"?>
            <workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
              <sheets><sheet name="Sheet1" sheetId="1" r:id="rId1" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/></sheets>
            </workbook>""",
        )
        strings = []
        string_index = {}
        for row in rows:
            for value in row:
                if value not in string_index:
                    string_index[value] = len(strings)
                    strings.append(value)
        shared_strings_xml = "".join(f"<si><t>{value}</t></si>" for value in strings)
        archive.writestr(
            "xl/sharedStrings.xml",
            (
                f'<?xml version="1.0" encoding="UTF-8"?>'
                f'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                f'count="{len(strings)}" uniqueCount="{len(strings)}">'
                f"{shared_strings_xml}"
                "</sst>"
            ),
        )
        row_xml = []
        for row_number, row in enumerate(rows, start=1):
            cells = []
            for col_number, value in enumerate(row, start=1):
                column = chr(64 + col_number)
                cells.append(
                    f'<c r="{column}{row_number}" t="s"><v>{string_index[value]}</v></c>'
                )
            row_xml.append(f'<row r="{row_number}">{"".join(cells)}</row>')
        archive.writestr(
            "xl/worksheets/sheet1.xml",
            f"""<?xml version="1.0" encoding="UTF-8"?>
            <worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
              <sheetData>{"".join(row_xml)}</sheetData>
            </worksheet>""",
        )
    return buffer.getvalue()


def build_named_xlsx_bytes(sheets: dict[str, list[list[str]]]) -> bytes:
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        archive.writestr(
            "_rels/.rels",
            (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" '
                'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
                'Target="xl/workbook.xml"/>'
                "</Relationships>"
            ),
        )
        overrides = [
            '<Override PartName="/xl/workbook.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
            '<Override PartName="/xl/sharedStrings.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>',
        ]
        rels = []
        workbook_sheets = []
        strings: list[str] = []
        string_index: dict[str, int] = {}

        for sheet_id, (sheet_name, rows) in enumerate(sheets.items(), start=1):
            target = f"worksheets/sheet{sheet_id}.xml"
            rel_id = f"rId{sheet_id}"
            overrides.append(
                f'<Override PartName="/xl/{target}" '
                'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            )
            rels.append(
                f'<Relationship Id="{rel_id}" '
                'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
                f'Target="{target}"/>'
            )
            workbook_sheets.append(
                f'<sheet name="{sheet_name}" sheetId="{sheet_id}" '
                f'r:id="{rel_id}"/>'
            )
            archive.writestr(
                f"xl/{target}",
                build_sheet_xml(rows, strings, string_index),
            )

        archive.writestr(
            "[Content_Types].xml",
            (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                + "".join(overrides)
                + "</Types>"
            ),
        )
        archive.writestr(
            "xl/workbook.xml",
            (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                f'<sheets>{"".join(workbook_sheets)}</sheets>'
                "</workbook>"
            ),
        )
        archive.writestr(
            "xl/_rels/workbook.xml.rels",
            (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                + "".join(rels)
                + "</Relationships>"
            ),
        )
        archive.writestr(
            "xl/sharedStrings.xml",
            (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                f'count="{len(strings)}" uniqueCount="{len(strings)}">'
                + "".join(f"<si><t>{value}</t></si>" for value in strings)
                + "</sst>"
            ),
        )
    return buffer.getvalue()


def build_sheet_xml(rows: list[list[str]], strings: list[str], string_index: dict[str, int]) -> str:
    row_xml = []
    for row_number, row in enumerate(rows, start=1):
        cells = []
        for col_number, value in enumerate(row, start=1):
            if value not in string_index:
                string_index[value] = len(strings)
                strings.append(value)
            column = chr(64 + col_number)
            cells.append(
                f'<c r="{column}{row_number}" t="s"><v>{string_index[value]}</v></c>'
            )
        row_xml.append(f'<row r="{row_number}">{"".join(cells)}</row>')
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetData>{"".join(row_xml)}</sheetData>'
        "</worksheet>"
    )


@pytest.mark.anyio
async def test_student_chat_message_accepts_message_only() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.STUDENT)
    app.dependency_overrides[get_chat_service] = lambda: stub
    session_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            f"/api/student/chat-sessions/{session_id}/messages",
            json={"message": "Jelaskan fotosintesis"},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["create_chat_message"]["message"] == "Jelaskan fotosintesis"


@pytest.mark.anyio
async def test_student_chat_session_delete_uses_chat_service() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.STUDENT)
    app.dependency_overrides[get_chat_service] = lambda: stub
    session_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.delete(f"/api/student/chat-sessions/{session_id}")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["data"] == {"deleted": True, "id": session_id}
    assert stub.calls["delete_chat_session"]["session_id"] == session_id


@pytest.mark.anyio
async def test_student_chat_message_rejects_pdf_only() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.STUDENT)
    app.dependency_overrides[get_chat_service] = lambda: stub
    session_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            f"/api/student/chat-sessions/{session_id}/messages",
            files={"file": ("lampiran.pdf", build_pdf_bytes(), "application/pdf")},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 422
    assert "create_chat_message" not in stub.calls


@pytest.mark.anyio
async def test_student_chat_message_rejects_message_and_pdf() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.STUDENT)
    app.dependency_overrides[get_chat_service] = lambda: stub
    session_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            f"/api/student/chat-sessions/{session_id}/messages",
            files={
                "message": (None, "Ringkas file ini"),
                "file": ("lampiran.pdf", build_pdf_bytes(), "application/pdf"),
            },
        )

    app.dependency_overrides.clear()

    assert response.status_code == 422
    assert "create_chat_message" not in stub.calls


@pytest.mark.anyio
async def test_student_chat_message_rejects_empty_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.STUDENT)
    app.dependency_overrides[get_chat_service] = lambda: stub
    session_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(f"/api/student/chat-sessions/{session_id}/messages", json={"message": ""})

    app.dependency_overrides.clear()

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


@pytest.mark.anyio
async def test_student_chat_message_rejects_non_pdf_attachment() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.STUDENT)
    app.dependency_overrides[get_chat_service] = lambda: stub
    session_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            f"/api/student/chat-sessions/{session_id}/messages",
            files={"file": ("catatan.txt", b"halo", "text/plain")},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 422
    assert "create_chat_message" not in stub.calls
