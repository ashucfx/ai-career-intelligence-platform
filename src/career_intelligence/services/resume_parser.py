"""Resume file validation, text extraction and conservative section parsing."""
import io
import re
from pathlib import Path
from career_intelligence.schemas import CandidateEvidence, CandidateProfile

HEADINGS = {
    "summary": ("summary", "professional summary", "profile", "objective"),
    "skills": ("skills", "technical skills", "core competencies"),
    "experience": ("experience", "work experience", "employment history", "professional experience"),
    "education": ("education", "academic background"),
    "projects": ("projects", "selected projects", "personal projects"),
    "certifications": ("certifications", "licenses"),
}


class ResumeParseError(ValueError):
    pass


def extract_text(filename: str, content: bytes, max_bytes: int = 10_000_000) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in {".pdf", ".docx"}:
        raise ResumeParseError("Upload must be a PDF or DOCX file.")
    if not content or len(content) > max_bytes:
        raise ResumeParseError("File is empty or exceeds the configured size limit.")
    try:
        if suffix == ".pdf":
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(content), strict=True)
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        else:
            from docx import Document
            document = Document(io.BytesIO(content))
            text = "\n".join(p.text for p in document.paragraphs)
            for table in document.tables:
                text += "\n" + "\n".join(" | ".join(cell.text for cell in row.cells) for row in table.rows)
    except ImportError as exc:
        raise ResumeParseError("Install the PDF and DOCX extras to parse this format.") from exc
    except Exception as exc:
        raise ResumeParseError(f"Could not read resume: {exc}") from exc
    if not text.strip():
        raise ResumeParseError("No readable text found. Scanned PDFs require OCR, which is not enabled.")
    return text.strip()


def identify_sections(text: str) -> dict[str, str]:
    lines = text.splitlines()
    recognized = {alias: key for key, aliases in HEADINGS.items() for alias in aliases}
    sections: dict[str, list[str]] = {"other": []}
    current = "other"
    for line in lines:
        normalized = re.sub(r"[^a-z ]", "", line.lower()).strip()
        heading = recognized.get(normalized)
        if heading:
            current = heading
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)
    return {key: "\n".join(rows).strip() for key, rows in sections.items() if "\n".join(rows).strip()}


def build_candidate_profile(text: str) -> CandidateProfile:
    sections = identify_sections(text)
    skills = [x.strip(" •-*\t") for x in re.split(r"[,;|\n]", sections.get("skills", "")) if x.strip(" •-*\t")]
    experience = [x.strip() for x in sections.get("experience", "").splitlines() if x.strip()]
    education = [x.strip() for x in sections.get("education", "").splitlines() if x.strip()]
    projects = [x.strip() for x in sections.get("projects", "").splitlines() if x.strip()]
    email = re.search(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", text)
    phone = re.search(r"(?:\+?\d[\d ().-]{7,}\d)", text)
    first_line = next((line.strip() for line in text.splitlines() if line.strip()), "")
    name = first_line if len(first_line) < 80 and not re.search(r"@|https?://|resume|curriculum", first_line, re.I) else None
    evidence = ([CandidateEvidence(category="skill", text=x) for x in skills]
                + [CandidateEvidence(category="experience", text=x) for x in experience]
                + [CandidateEvidence(category="education", text=x) for x in education]
                + [CandidateEvidence(category="project", text=x) for x in projects])
    return CandidateProfile(name=name, email=email.group(0) if email else None,
                            phone=phone.group(0) if phone else None, sections=sections,
                            skills=skills, experience=experience, education=education,
                            projects=projects, evidence=evidence)
