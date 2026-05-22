from __future__ import annotations

from io import BytesIO
from zipfile import ZipFile

from app.common.text_extraction import extract_text_from_bytes, trim_context_text


def build_pdf_bytes(text: str = "Halo PDF siswa") -> bytes:
    from reportlab.pdfgen import canvas

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer)
    pdf.drawString(72, 720, text)
    pdf.save()
    return buffer.getvalue()


def test_extract_text_from_pdf_bytes_reads_text() -> None:
    extracted = extract_text_from_bytes("lampiran.pdf", build_pdf_bytes("Ringkas fotosintesis"))

    assert "Ringkas fotosintesis" in extracted


def test_extract_text_from_docx_bytes_reads_text() -> None:
    extracted = extract_text_from_bytes("materi.docx", build_docx_bytes("Isi materi docx"))

    assert "Isi materi docx" in extracted


def test_extract_text_from_pptx_bytes_reads_text() -> None:
    extracted = extract_text_from_bytes("materi.pptx", build_pptx_bytes(["Slide 1", "Slide 2"]))

    assert "Slide 1" in extracted
    assert "Slide 2" in extracted


def test_trim_context_text_normalizes_whitespace_and_limits_length() -> None:
    trimmed = trim_context_text("  halo   dunia  \n\n pembelajaran  ", max_chars=9)

    assert trimmed == "halo duni"


def build_docx_bytes(text: str) -> bytes:
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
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
        for index, text in enumerate(slides, start=1):
            archive.writestr(
                f"ppt/slides/slide{index}.xml",
                f"""<?xml version="1.0" encoding="UTF-8"?>
                <p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
                       xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
                  <p:cSld><p:spTree><p:sp><p:txBody><a:p><a:r><a:t>{text}</a:t></a:r></a:p></p:txBody></p:sp></p:spTree></p:cSld>
                </p:sld>""",
            )
    return buffer.getvalue()
