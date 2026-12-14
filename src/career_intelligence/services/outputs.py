"""Markdown report rendering and file-safe export helpers."""
from career_intelligence.schemas import ApplicationResult


def render_reports(result: ApplicationResult) -> dict[str, str]:
    job = result.job
    comp = result.compatibility
    guide = result.interview_guide
    requirements = "\n".join(f"- **{r.priority.title()} / {r.category}:** {r.text}" for r in job.requirements)
    matches = "\n".join(f"- {'Match' if m.matched else 'Gap'}: {m.requirement}" + (f" — evidence: {'; '.join(m.evidence)}" if m.evidence else "") for m in comp.matches)
    interview = "\n".join(f"## {name}\n" + "\n".join(f"- {x}" for x in values) for name, values in (
        ("Technical questions", guide.technical_questions), ("Behavioral questions", guide.behavioral_questions),
        ("Role-specific questions", guide.role_specific_questions), ("Answer frameworks", guide.answer_frameworks),
        ("Preparation topics", guide.preparation_topics)))
    return {
        "job_requirements.md": f"# Job Requirement Analysis\n\n**Role:** {job.title or 'Not identified'}\n\n{requirements or 'No requirements extracted.'}\n",
        "compatibility.md": f"# Candidate–Job Compatibility\n\n**Heuristic coverage:** {comp.score}/100\n\n{comp.methodology}\n\n{matches}\n\n## Limitations\n" + "\n".join(f"- {x}" for x in comp.limitations) + "\n",
        "missing_skills.md": "# Gaps and Missing Information\n\n" + "\n".join(f"- {x}" for x in comp.gaps + comp.missing_information) + "\n",
        "tailored_resume.md": result.tailored_resume.markdown,
        "interview_guide.md": "# Interview Preparation Guide\n\n" + interview + "\n",
    }
