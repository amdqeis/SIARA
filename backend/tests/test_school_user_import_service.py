from __future__ import annotations

from io import BytesIO
from zipfile import ZipFile

import pytest

from app.common.school_user_import import ADMIN_HEADERS, STUDENT_HEADERS, TEACHER_HEADERS
from app.core.constants import UserRole
from app.core.exceptions import BadRequestError
from app.core.rbac import CurrentUser
from app.core.security import verify_password
from app.models.classes import SchoolClass
from app.models.students import Student
from app.models.subjects import Subject
from app.models.teachers import Teacher
from app.models.users import User
from app.services.import_service import ImportService


class FakeScalarResult:
    def __init__(self, values):
        self._values = values

    def all(self):
        return list(self._values)


class FakeSession:
    def __init__(self) -> None:
        self.added = []
        self.commit_calls = 0
        self.rollback_calls = 0
        self.flush_calls = 0
        self.get_map = {}

    async def scalars(self, stmt):
        key = str(stmt)
        if "users.email" in key:
            return FakeScalarResult([])
        if "teachers.nip" in key:
            return FakeScalarResult([])
        if "students.nis" in key:
            return FakeScalarResult([])
        if "FROM class_subjects" in key:
            return FakeScalarResult([])
        if "FROM classes" in key:
            return FakeScalarResult([])
        if "FROM subjects" in key:
            return FakeScalarResult([])
        raise AssertionError(f"Unexpected scalars query: {key}")

    async def get(self, model, row_id):
        return self.get_map.get((model, row_id))

    async def scalar(self, stmt):
        return None

    def add(self, value):
        self.added.append(value)

    async def flush(self):
        self.flush_calls += 1

    async def commit(self):
        self.commit_calls += 1

    async def rollback(self):
        self.rollback_calls += 1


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
            workbook_sheets.append(f'<sheet name="{sheet_name}" sheetId="{sheet_id}" r:id="{rel_id}"/>')
            archive.writestr(f"xl/{target}", build_sheet_xml(rows, strings, string_index))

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
            cells.append(f'<c r="{column}{row_number}" t="s"><v>{string_index[value]}</v></c>')
        row_xml.append(f'<row r="{row_number}">{"".join(cells)}</row>')
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetData>{"".join(row_xml)}</sheetData>'
        "</worksheet>"
    )


def build_workbook(
    *,
    admin_row: list[str] | None = None,
    guru_headers: list[str] | None = None,
    siswa_headers: list[str] | None = None,
    guru_row: list[str] | None = None,
    siswa_row: list[str] | None = None,
) -> bytes:
    return build_named_xlsx_bytes(
        {
            "Guide": [["TEMPLATE IMPORT USER SEKOLAH"]],
            "Admin": [ADMIN_HEADERS, admin_row or ["Admin 1", "admin1@example.com", "secret123"]],
            "Guru": [
                guru_headers or TEACHER_HEADERS,
                guru_row or ["Guru 1", "guru1@example.com", "secret123", "NIP001", "7A", "7A|Matematika"],
            ],
            "Siswa": [
                siswa_headers or STUDENT_HEADERS,
                siswa_row or ["Siswa 1", "siswa1@example.com", "secret123", "NIS001", "7A"],
            ],
        }
    )


def build_service(monkeypatch: pytest.MonkeyPatch) -> tuple[ImportService, FakeSession]:
    session = FakeSession()
    service = ImportService(session)  # type: ignore[arg-type]
    monkeypatch.setattr(
        service,
        "_build_class_lookup",
        fake_build_class_lookup.__get__(service, ImportService),
    )
    monkeypatch.setattr(
        service,
        "_build_subject_lookup",
        fake_build_subject_lookup.__get__(service, ImportService),
    )
    monkeypatch.setattr(
        service,
        "_build_class_subject_scope_set",
        fake_build_class_subject_scope_set.__get__(service, ImportService),
    )
    return service, session


async def fake_build_class_lookup(self):
    class_7a = SchoolClass(id=1, name="7A", grade_level=7, academic_year_id=1)
    class_8b = SchoolClass(id=2, name="8B", grade_level=8, academic_year_id=1)
    class_9c = SchoolClass(id=3, name="9C", grade_level=9, academic_year_id=1)
    return {"7A": [class_7a], "8B": [class_8b], "9C": [class_9c]}


async def fake_build_subject_lookup(self):
    math = Subject(id=1, name="Matematika")
    ipa = Subject(id=2, name="IPA")
    indo = Subject(id=3, name="Bahasa Indonesia")
    return {"Matematika": [math], "IPA": [ipa], "Bahasa Indonesia": [indo]}


async def fake_build_class_subject_scope_set(self):
    return {(1, 1), (2, 2), (1, 3), (3, 3)}


def actor() -> CurrentUser:
    return CurrentUser(
        id=1,
        name="Admin",
        email="admin@example.com",
        role=UserRole.ADMIN,
        is_active=True,
    )


@pytest.mark.anyio
async def test_import_school_users_accepts_current_template_format(monkeypatch: pytest.MonkeyPatch) -> None:
    service, session = build_service(monkeypatch)
    workbook = build_workbook(
        guru_row=["Guru 1", "guru1@example.com", "secret123", "NIP001", "7A", "7A|Matematika; 8B|IPA"],
        siswa_row=["Siswa 1", "siswa1@example.com", "secret123", "NIS001", "7A"],
    )

    result = await service.import_school_users_from_excel(workbook, actor=actor(), dry_run=True)

    assert result["error_count"] == 0
    assert result["valid_count"] == 3
    assert result["created_count"] == 0
    assert session.commit_calls == 0


@pytest.mark.anyio
async def test_import_school_users_hashes_passwords_with_bcrypt(monkeypatch: pytest.MonkeyPatch) -> None:
    service, session = build_service(monkeypatch)
    workbook = build_workbook(
        guru_row=["Guru 1", "guru1@example.com", "secret123", "NIP001", "", "7A|Matematika"],
        siswa_row=["Siswa 1", "siswa1@example.com", "secret123", "NIS001", "7A"],
    )

    result = await service.import_school_users_from_excel(workbook, actor=actor(), dry_run=False)

    imported_users = [
        row
        for row in session.added
        if isinstance(row, User)
    ]
    imported_users.extend(
        row.user
        for row in session.added
        if isinstance(row, (Teacher, Student))
    )

    assert result["error_count"] == 0
    assert result["created_count"] == 3
    assert len(imported_users) == 3
    assert session.commit_calls == 2
    for user in imported_users:
        assert user.password_hash != "secret123"
        assert user.password_hash.startswith("$2")
        assert verify_password("secret123", user.password_hash) is True


@pytest.mark.anyio
async def test_import_school_users_trims_excel_password_whitespace(monkeypatch: pytest.MonkeyPatch) -> None:
    service, session = build_service(monkeypatch)
    workbook = build_workbook(
        admin_row=["Admin 1", "admin1@example.com", " secret123 "],
        guru_row=["Guru 1", "guru1@example.com", " secret123 ", "NIP001", "", "7A|Matematika"],
        siswa_row=["Siswa 1", "siswa1@example.com", " secret123 ", "NIS001", "7A"],
    )

    result = await service.import_school_users_from_excel(workbook, actor=actor(), dry_run=False)

    imported_users = [
        row
        for row in session.added
        if isinstance(row, User)
    ]
    imported_users.extend(
        row.user
        for row in session.added
        if isinstance(row, (Teacher, Student))
    )

    assert result["error_count"] == 0
    assert len(imported_users) == 3
    for user in imported_users:
        assert verify_password("secret123", user.password_hash) is True
        assert verify_password(" secret123 ", user.password_hash) is False


@pytest.mark.anyio
async def test_import_school_users_rejects_blank_password_after_trim(monkeypatch: pytest.MonkeyPatch) -> None:
    service, session = build_service(monkeypatch)
    workbook = build_workbook(
        admin_row=["Admin 1", "admin1@example.com", "   "],
        guru_row=["Guru 1", "guru1@example.com", "secret123", "NIP001", "", "7A|Matematika"],
        siswa_row=["Siswa 1", "siswa1@example.com", "secret123", "NIS001", "7A"],
    )

    result = await service.import_school_users_from_excel(workbook, actor=actor(), dry_run=False)

    assert result["error_count"] == 1
    assert result["created_count"] == 0
    assert result["errors"][0]["sheet"] == "Admin"
    assert result["errors"][0]["field"] == "password"
    assert session.commit_calls == 0
    assert not session.added


@pytest.mark.anyio
async def test_legacy_student_import_sends_normalized_password_to_student_service(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    service, session = build_service(monkeypatch)
    session.get_map[(SchoolClass, 1)] = SchoolClass(id=1, name="7A", grade_level=7, academic_year_id=1)
    created_payloads = []

    class FakeStudentService:
        def __init__(self, service_session):
            assert service_session is session

        async def create_student(self, payload, actor):
            assert actor is None
            created_payloads.append(payload)

    monkeypatch.setattr("app.services.student_service.StudentService", FakeStudentService)
    csv_bytes = (
        b"name,email,password,nis,class_id,gender,date_of_birth,phone,address\n"
        b" Siswa 1 , siswa1@example.com , secret123 , NIS001 , 1 ,,,,\n"
    )

    result = await service.import_students_from_csv(csv_bytes, actor=actor(), dry_run=False)

    assert result["error_count"] == 0
    assert result["created_count"] == 1
    assert created_payloads[0]["password"] == "secret123"


@pytest.mark.anyio
async def test_import_school_users_rejects_old_teacher_header(monkeypatch: pytest.MonkeyPatch) -> None:
    service, _session = build_service(monkeypatch)
    workbook = build_workbook(
        guru_headers=["name", "email", "password", "nip", "wali_kelas", "mapel_diampu"],
    )

    with pytest.raises(BadRequestError, match="Header sheet Guru harus persis"):
        await service.import_school_users_from_excel(workbook, actor=actor(), dry_run=True)


@pytest.mark.anyio
async def test_import_school_users_rejects_old_student_header(monkeypatch: pytest.MonkeyPatch) -> None:
    service, _session = build_service(monkeypatch)
    workbook = build_workbook(
        siswa_headers=["name", "email", "password", "nis", "kelas"],
    )

    with pytest.raises(BadRequestError, match="Header sheet Siswa harus persis"):
        await service.import_school_users_from_excel(workbook, actor=actor(), dry_run=True)


@pytest.mark.anyio
async def test_import_school_users_rejects_invalid_teacher_assignment_format(monkeypatch: pytest.MonkeyPatch) -> None:
    service, session = build_service(monkeypatch)
    workbook = build_workbook(
        guru_row=["Guru 1", "guru1@example.com", "secret123", "NIP001", "7A", "7A:Matematika"],
    )

    result = await service.import_school_users_from_excel(workbook, actor=actor(), dry_run=False)

    assert result["error_count"] == 1
    assert result["created_count"] == 0
    assert result["errors"][0]["field"] == "kelas_mapel_dipegang"
    assert "7A:Matematika" in result["errors"][0]["message"]
    assert session.commit_calls == 0
    assert not session.added


@pytest.mark.anyio
async def test_import_school_users_reports_duplicate_email_across_sheets(monkeypatch: pytest.MonkeyPatch) -> None:
    service, session = build_service(monkeypatch)
    workbook = build_named_xlsx_bytes(
        {
            "Guide": [["TEMPLATE IMPORT USER SEKOLAH"]],
            "Admin": [ADMIN_HEADERS, ["Admin 1", "dupe@example.com", "secret123"]],
            "Guru": [
                TEACHER_HEADERS,
                ["Guru 1", "dupe@example.com", "secret123", "NIP001", "7A", "7A|Matematika"],
            ],
            "Siswa": [STUDENT_HEADERS, ["Siswa 1", "siswa1@example.com", "secret123", "NIS001", "7A"]],
        }
    )

    result = await service.import_school_users_from_excel(workbook, actor=actor(), dry_run=True)

    assert result["error_count"] == 1
    assert result["errors"][0]["field"] == "email"
    assert "dupe@example.com" in result["errors"][0]["message"]
    assert "sheet Admin baris 2" in result["errors"][0]["message"]
    assert session.commit_calls == 0
    assert not session.added


@pytest.mark.anyio
async def test_import_school_users_reports_duplicate_nip_in_same_sheet(monkeypatch: pytest.MonkeyPatch) -> None:
    service, session = build_service(monkeypatch)
    workbook = build_named_xlsx_bytes(
        {
            "Guide": [["TEMPLATE IMPORT USER SEKOLAH"]],
            "Admin": [ADMIN_HEADERS, ["Admin 1", "admin1@example.com", "secret123"]],
            "Guru": [
                TEACHER_HEADERS,
                ["Guru 1", "guru1@example.com", "secret123", "NIP001", "7A", "7A|Matematika"],
                ["Guru 2", "guru2@example.com", "secret123", "NIP001", "8B", "8B|IPA"],
            ],
            "Siswa": [STUDENT_HEADERS, ["Siswa 1", "siswa1@example.com", "secret123", "NIS001", "7A"]],
        }
    )

    result = await service.import_school_users_from_excel(workbook, actor=actor(), dry_run=True)

    assert result["error_count"] == 1
    assert result["errors"][0]["field"] == "nip"
    assert "NIP001" in result["errors"][0]["message"]
    assert "baris 2" in result["errors"][0]["message"]
    assert session.commit_calls == 0
    assert not session.added


@pytest.mark.anyio
async def test_import_school_users_reports_duplicate_nis_in_same_sheet(monkeypatch: pytest.MonkeyPatch) -> None:
    service, session = build_service(monkeypatch)
    workbook = build_named_xlsx_bytes(
        {
            "Guide": [["TEMPLATE IMPORT USER SEKOLAH"]],
            "Admin": [ADMIN_HEADERS, ["Admin 1", "admin1@example.com", "secret123"]],
            "Guru": [TEACHER_HEADERS, ["Guru 1", "guru1@example.com", "secret123", "NIP001", "7A", "7A|Matematika"]],
            "Siswa": [
                STUDENT_HEADERS,
                ["Siswa 1", "siswa1@example.com", "secret123", "NIS001", "7A"],
                ["Siswa 2", "siswa2@example.com", "secret123", "NIS001", "7A"],
            ],
        }
    )

    result = await service.import_school_users_from_excel(workbook, actor=actor(), dry_run=True)

    assert result["error_count"] == 1
    assert result["errors"][0]["field"] == "nis"
    assert "NIS001" in result["errors"][0]["message"]
    assert "baris 2" in result["errors"][0]["message"]
    assert session.commit_calls == 0
    assert not session.added


@pytest.mark.anyio
async def test_import_students_reports_duplicate_email_and_nis_in_same_file(monkeypatch: pytest.MonkeyPatch) -> None:
    service, session = build_service(monkeypatch)
    session.get_map[(SchoolClass, 1)] = SchoolClass(id=1, name="7A", grade_level=7, academic_year_id=1)
    csv_bytes = (
        b"name,email,password,nis,class_id,gender,date_of_birth,phone,address\n"
        b"Siswa 1,dupe@example.com,secret123,NIS001,1,L,2010-01-01,08123,Jl. A\n"
        b"Siswa 2,dupe@example.com,secret123,NIS002,1,L,2010-01-02,08124,Jl. B\n"
        b"Siswa 3,unique@example.com,secret123,NIS001,1,L,2010-01-03,08125,Jl. C\n"
    )

    result = await service.import_students_from_csv(csv_bytes, actor=actor(), dry_run=True)

    assert result["error_count"] == 2
    messages = [item["message"] for item in result["errors"]]
    assert any("Email 'dupe@example.com' duplikat dengan baris 2." in message for message in messages)
    assert any("NIS 'NIS001' duplikat dengan baris 2." in message for message in messages)
    assert session.commit_calls == 0
    assert not session.added


@pytest.mark.anyio
async def test_import_school_users_does_not_write_when_any_row_invalid(monkeypatch: pytest.MonkeyPatch) -> None:
    service, session = build_service(monkeypatch)
    workbook = build_workbook(
        siswa_row=["Siswa 1", "siswa1@example.com", "secret123", "NIS001", "TidakAda"],
    )

    result = await service.import_school_users_from_excel(workbook, actor=actor(), dry_run=False)

    assert result["error_count"] == 1
    assert result["created_count"] == 0
    assert session.commit_calls == 0
    assert not session.added
