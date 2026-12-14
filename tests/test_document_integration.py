from io import BytesIO

import pytest

pytest.importorskip("docx")
pytest.importorskip("pypdf")
from docx import Document
from pypdf import PdfReader, PdfWriter

from career_intelligence.services.resume_parser import extract_text, build_candidate_profile


def make_docx() -> bytes:
    doc = Document()
    doc.add_paragraph("Avery Example")
    doc.add_paragraph("Skills", style="Heading 1")
    doc.add_paragraph("Python, SQL")
    doc.add_paragraph("Experience", style="Heading 1")
    doc.add_paragraph("Backend Engineer, built data services")
    out = BytesIO()
    doc.save(out)
    return out.getvalue()


def make_pdf() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


def test_docx_extraction_and_profile():
    text = extract_text("resume.docx", make_docx())
    profile = build_candidate_profile(text)
    assert "Avery Example" in text
    assert "Python" in profile.skills
    assert "Backend Engineer" in " ".join(profile.experience)


def test_pdf_upload_rejects_unreadable_scanned_like_file():
    import pytest
    from career_intelligence.services.resume_parser import ResumeParseError
    with pytest.raises(ResumeParseError, match="No readable text"):
        extract_text("resume.pdf", make_pdf())
