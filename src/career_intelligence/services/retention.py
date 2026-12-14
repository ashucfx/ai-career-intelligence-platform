"""Private per-run temporary workspace for preserving original upload and extracted text separately."""
from pathlib import Path
from tempfile import TemporaryDirectory


def create_run_workspace(uploaded_name: str, original: bytes, extracted_text: str):
    """Return a temporary directory context manager containing original and extracted files."""
    safe_name = Path(uploaded_name).name
    suffix = Path(safe_name).suffix.lower()
    if suffix not in {".pdf", ".docx"}:
        raise ValueError("Unsupported resume type")
    workspace = TemporaryDirectory(prefix="career-run-")
    root = Path(workspace.name)
    (root / f"original{suffix}").write_bytes(original)
    (root / "extracted.txt").write_text(extracted_text, encoding="utf-8")
    return workspace
