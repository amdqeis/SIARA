from __future__ import annotations

from io import BytesIO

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


def test_trim_context_text_normalizes_whitespace_and_limits_length() -> None:
    trimmed = trim_context_text("  halo   dunia  \n\n pembelajaran  ", max_chars=9)

    assert trimmed == "halo duni"
