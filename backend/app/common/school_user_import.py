from __future__ import annotations

import posixpath
import re
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from app.core.exceptions import BadRequestError

GUIDE_SHEET_NAME = "Guide"
ADMIN_SHEET_NAME = "Admin"
TEACHER_SHEET_NAME = "Guru"
STUDENT_SHEET_NAME = "Siswa"

REQUIRED_SHEET_NAMES = (
    GUIDE_SHEET_NAME,
    ADMIN_SHEET_NAME,
    TEACHER_SHEET_NAME,
    STUDENT_SHEET_NAME,
)

ADMIN_HEADERS = ["name", "email", "password"]
TEACHER_HEADERS = ["name", "email", "password", "nip", "wali_kelas", "kelas_mapel_dipegang"]
STUDENT_HEADERS = ["name", "email", "password", "nis", "class"]

TEMPLATE_FILENAME = "TemplateImportUser.xlsx"
XLSX_MIME_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
TEMPLATE_DIRECTORY = Path(__file__).resolve().parents[2] / "docs" / "templates"
TEMPLATE_FILE_PATH = TEMPLATE_DIRECTORY / TEMPLATE_FILENAME

_WORKBOOK_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PACKAGE_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"


@dataclass(slots=True)
class ParsedSheetRow:
    row_number: int
    values: list[str]


def read_xlsx_workbook(excel_bytes: bytes) -> dict[str, list[ParsedSheetRow]]:
    try:
        archive = ZipFile(BytesIO(excel_bytes))
    except Exception as exc:  # pragma: no cover - zipfile exception type is implementation detail
        raise BadRequestError("File workbook tidak valid.") from exc

    with archive:
        shared_strings = _read_xlsx_shared_strings(archive)
        sheet_map = _read_workbook_sheet_map(archive)
        if not sheet_map:
            raise BadRequestError("Workbook Excel tidak memiliki worksheet.")
        return {
            sheet_name: _read_sheet_rows(archive, sheet_path, shared_strings)
            for sheet_name, sheet_path in sheet_map.items()
        }


def _read_workbook_sheet_map(archive: ZipFile) -> dict[str, str]:
    workbook_path = "xl/workbook.xml"
    rels_path = "xl/_rels/workbook.xml.rels"
    if workbook_path not in archive.namelist() or rels_path not in archive.namelist():
        raise BadRequestError("Workbook Excel tidak memiliki metadata sheet yang lengkap.")

    workbook_root = ElementTree.fromstring(archive.read(workbook_path))
    rels_root = ElementTree.fromstring(archive.read(rels_path))

    rel_targets = {
        rel.attrib["Id"]: posixpath.normpath(posixpath.join("xl", rel.attrib["Target"]))
        for rel in rels_root.findall(f".//{{{_PACKAGE_REL_NS}}}Relationship")
        if rel.attrib.get("Id") and rel.attrib.get("Target")
    }
    sheet_map: dict[str, str] = {}
    for sheet in workbook_root.findall(f".//{{{_WORKBOOK_NS}}}sheet"):
        name = sheet.attrib.get("name")
        rel_id = sheet.attrib.get(f"{{{_REL_NS}}}id")
        if not name or not rel_id or rel_id not in rel_targets:
            continue
        sheet_map[name] = rel_targets[rel_id]
    return sheet_map


def _read_sheet_rows(
    archive: ZipFile,
    sheet_path: str,
    shared_strings: list[str],
) -> list[ParsedSheetRow]:
    if sheet_path not in archive.namelist():
        raise BadRequestError(f"Worksheet Excel tidak ditemukan: {sheet_path}.")
    root = ElementTree.fromstring(archive.read(sheet_path))
    rows: list[ParsedSheetRow] = []
    for row in root.findall(f".//{{{_WORKBOOK_NS}}}sheetData/{{{_WORKBOOK_NS}}}row"):
        row_number = int(row.attrib.get("r", "0") or "0")
        values_by_index: dict[int, str] = {}
        max_index = 0
        for cell in row.findall(f"{{{_WORKBOOK_NS}}}c"):
            ref = cell.attrib.get("r", "")
            column_index = _column_index_from_ref(ref)
            if column_index == 0:
                continue
            values_by_index[column_index] = _read_cell_value(cell, shared_strings)
            max_index = max(max_index, column_index)
        if max_index == 0:
            continue
        values = [values_by_index.get(index, "") for index in range(1, max_index + 1)]
        rows.append(ParsedSheetRow(row_number=row_number, values=values))
    return rows


def _normalize_numeric_cell(raw: str) -> str:
    """Normalize numeric cell values from Excel.

    Excel stores all numbers as floats, so a password like ``123123`` is
    serialised in the XML as ``123123.0``.  This helper strips the spurious
    ``.0`` suffix so that downstream code (hashing, NIS/NIP comparisons, etc.)
    receives the value the user actually typed.
    """
    try:
        f = float(raw)
        if f.is_integer():
            return str(int(f))
    except (ValueError, OverflowError):
        pass
    return raw


def _read_cell_value(cell: ElementTree.Element, shared_strings: list[str]) -> str:
    value_node = cell.find(f"{{{_WORKBOOK_NS}}}v")
    inline_node = cell.find(f"{{{_WORKBOOK_NS}}}is/{{{_WORKBOOK_NS}}}t")
    cell_type = cell.attrib.get("t")
    if cell_type == "s" and value_node is not None and value_node.text:
        try:
            return shared_strings[int(value_node.text)]
        except (ValueError, IndexError):
            return ""
    if inline_node is not None and inline_node.text:
        return inline_node.text
    if value_node is not None and value_node.text:
        # Numeric cells (no "t" attr or t="n") come as raw floats from Excel.
        # Normalize "123123.0" → "123123" so passwords/NIS/NIP are correct.
        return _normalize_numeric_cell(value_node.text)
    return ""


def _read_xlsx_shared_strings(archive: ZipFile) -> list[str]:
    path = "xl/sharedStrings.xml"
    if path not in archive.namelist():
        return []
    root = ElementTree.fromstring(archive.read(path))
    return [
        "".join(node.itertext()).strip()
        for node in root.findall(f".//{{{_WORKBOOK_NS}}}si")
    ]


def _column_index_from_ref(cell_ref: str) -> int:
    match = re.match(r"([A-Z]+)", cell_ref)
    if not match:
        return 0
    letters = match.group(1)
    value = 0
    for letter in letters:
        value = value * 26 + (ord(letter) - 64)
    return value
