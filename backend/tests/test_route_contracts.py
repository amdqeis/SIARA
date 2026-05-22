from __future__ import annotations

import json
from io import BytesIO
from zipfile import ZipFile

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.routes.deps import get_mvp_service
from app.core.constants import UserRole
from app.core.exceptions import BadRequestError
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
            "file_path": "modules/modul-ipa-demo.pdf",
            "original_filename": "modul-ipa.pdf",
            "stored_filename": "modul-ipa-demo.pdf",
            "file_size": 1024,
            "mime_type": "application/pdf",
            "file_url": "/static/modules/modul-ipa-demo.pdf",
            "status": "published",
        }

    async def get_admin_module(self, module_id):
        self.calls["get_admin_module"] = {"module_id": module_id}
        return {
            "id": module_id,
            "title": "Modul IPA",
            "file_path": "modules/modul-ipa-demo.pdf",
            "original_filename": "modul-ipa.pdf",
            "stored_filename": "modul-ipa-demo.pdf",
            "file_size": 1024,
            "mime_type": "application/pdf",
            "file_url": "/static/modules/modul-ipa-demo.pdf",
            "status": "published",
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

    async def process_module(self, module_id, force_reindex=False):
        self.calls["process_module"] = {"module_id": module_id, "force_reindex": force_reindex}
        return {"processed_chunks": 3, "module_id": str(module_id)}

    async def create_chat_message(self, current_user, session_id, message, *, attachment=None, request_path=None):
        if attachment is not None and not str(attachment["filename"]).lower().endswith(".pdf"):
            raise BadRequestError("Lampiran chat siswa hanya mendukung file PDF.")
        self.calls["create_chat_message"] = {
            "current_user": current_user,
            "session_id": session_id,
            "message": message,
            "attachment": attachment,
            "request_path": request_path,
        }
        return {"session_id": str(session_id), "message": message, "attachment_used": attachment is not None}


def override_user(role: UserRole) -> CurrentUser:
    return CurrentUser(
        id=1,
        name=f"{role.value.title()} User",
        email=f"{role.value}@example.com",
        role=role,
        is_active=True,
    )


@pytest.mark.anyio
async def test_teacher_module_upload_accepts_multipart_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_mvp_service] = lambda: stub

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


@pytest.mark.anyio
async def test_teacher_module_upload_accepts_docx_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.TEACHER)
    app.dependency_overrides[get_mvp_service] = lambda: stub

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
    assert stub.calls["create_module_for_teacher"]["filename"] == "modul.docx"


@pytest.mark.anyio
async def test_admin_module_detail_returns_metadata() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_mvp_service] = lambda: stub
    module_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get(f"/api/admin/modules/{module_id}")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["get_admin_module"]["module_id"] == module_id
    assert response.json()["data"]["file_url"] == "/static/modules/modul-ipa-demo.pdf"


@pytest.mark.anyio
async def test_student_import_accepts_csv_upload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_mvp_service] = lambda: stub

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
    app.dependency_overrides[get_mvp_service] = lambda: stub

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
async def test_module_processing_route_only_needs_force_reindex_body() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.ADMIN)
    app.dependency_overrides[get_mvp_service] = lambda: stub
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


@pytest.mark.anyio
async def test_student_chat_message_accepts_message_only() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.STUDENT)
    app.dependency_overrides[get_mvp_service] = lambda: stub
    session_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            f"/api/student/chat-sessions/{session_id}/messages",
            files={"message": (None, "Jelaskan fotosintesis")},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["create_chat_message"]["message"] == "Jelaskan fotosintesis"
    assert stub.calls["create_chat_message"]["attachment"] is None


@pytest.mark.anyio
async def test_student_chat_message_accepts_pdf_only() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.STUDENT)
    app.dependency_overrides[get_mvp_service] = lambda: stub
    session_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            f"/api/student/chat-sessions/{session_id}/messages",
            files={"file": ("lampiran.pdf", build_pdf_bytes(), "application/pdf")},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert stub.calls["create_chat_message"]["message"] == ""
    assert stub.calls["create_chat_message"]["attachment"]["filename"] == "lampiran.pdf"


@pytest.mark.anyio
async def test_student_chat_message_accepts_message_and_pdf() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.STUDENT)
    app.dependency_overrides[get_mvp_service] = lambda: stub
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

    assert response.status_code == 200
    assert stub.calls["create_chat_message"]["message"] == "Ringkas file ini"
    assert stub.calls["create_chat_message"]["attachment"]["filename"] == "lampiran.pdf"


@pytest.mark.anyio
async def test_student_chat_message_rejects_empty_payload() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.STUDENT)
    app.dependency_overrides[get_mvp_service] = lambda: stub
    session_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(f"/api/student/chat-sessions/{session_id}/messages", files={})

    app.dependency_overrides.clear()

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


@pytest.mark.anyio
async def test_student_chat_message_rejects_non_pdf_attachment() -> None:
    stub = StubService()
    app.dependency_overrides[get_current_user] = lambda: override_user(UserRole.STUDENT)
    app.dependency_overrides[get_mvp_service] = lambda: stub
    session_id = 10

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            f"/api/student/chat-sessions/{session_id}/messages",
            files={"file": ("catatan.txt", b"halo", "text/plain")},
        )

    app.dependency_overrides.clear()

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"
