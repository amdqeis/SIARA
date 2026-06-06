from __future__ import annotations

import re
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from app.core.exceptions import BadRequestError, NotFoundError
from app.integrations.storage.client import LocalStorageClient


def extract_text_from_path(file_path: str) -> str:
    path = LocalStorageClient.resolve_module_path(file_path)
    if not path.exists() or not path.is_file():
        raise NotFoundError("File tidak ditemukan di storage.")
    return extract_text_from_bytes(path.name, path.read_bytes())


def extract_text_from_bytes(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf_text(content)
    if suffix == ".docx":
        return _extract_docx_text(content)
    if suffix == ".pptx":
        return _extract_pptx_text(content)
    return content.decode("utf-8", errors="ignore")


def trim_context_text(text: str, *, max_chars: int = 6000) -> str:
    normalized = " ".join(text.split())
    return normalized[:max_chars].strip()


def _extract_pdf_text(content: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise BadRequestError("Dependency pypdf belum terinstall.") from exc

    try:
        reader = PdfReader(BytesIO(content))
    except Exception as exc:
        raise BadRequestError("File PDF tidak valid atau tidak dapat dibaca.") from exc

    parts: list[str] = []
    for page in reader.pages:
        try:
            parts.append(page.extract_text() or "")
        except Exception:
            continue
    return "\n".join(parts)


def _extract_docx_text(content: bytes) -> str:
    try:
        with ZipFile(BytesIO(content)) as archive:
            xml_bytes = archive.read("word/document.xml")
    except Exception as exc:
        raise BadRequestError("File DOCX tidak valid atau tidak dapat dibaca.") from exc

    try:
        root = ElementTree.fromstring(xml_bytes)
    except ElementTree.ParseError as exc:
        raise BadRequestError("File DOCX tidak valid atau tidak dapat dibaca.") from exc

    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    parts = [
        node.text.strip()
        for node in root.findall(".//w:t", namespace)
        if node.text and node.text.strip()
    ]
    return "\n".join(parts)


def _extract_pptx_text(content: bytes) -> str:
    try:
        with ZipFile(BytesIO(content)) as archive:
            slide_names = sorted(
                name
                for name in archive.namelist()
                if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)
            )
            slide_xml = [archive.read(name) for name in slide_names]
    except Exception as exc:
        raise BadRequestError("File PPTX tidak valid atau tidak dapat dibaca.") from exc

    namespace = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    slides: list[str] = []
    for xml_bytes in slide_xml:
        try:
            root = ElementTree.fromstring(xml_bytes)
        except ElementTree.ParseError as exc:
            raise BadRequestError("File PPTX tidak valid atau tidak dapat dibaca.") from exc
        texts = [
            node.text.strip()
            for node in root.findall(".//a:t", namespace)
            if node.text and node.text.strip()
        ]
        slides.append("\n".join(texts))
    return "\n\n".join(slides)
