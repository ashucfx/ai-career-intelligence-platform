from career_intelligence.schemas import ApplicationResult, CandidateProfile, CompatibilityReport, InterviewGuide, JobAnalysis, TailoringResult
from career_intelligence.services.outputs import render_reports


def test_reports_render_downloadable_markdown():
    result = ApplicationResult(candidate=CandidateProfile(), job=JobAnalysis(title="Engineer"),
        compatibility=CompatibilityReport(score=50, methodology="weighted coverage", limitations=["not ATS"], matches=[], gaps=["SQL"]),
        tailored_resume=TailoringResult(markdown="# Resume"),
        interview_guide=InterviewGuide(technical_questions=["SQL?"], behavioral_questions=[], role_specific_questions=[], answer_frameworks=[], preparation_topics=[]))
    reports = render_reports(result)
    assert set(reports) == {"job_requirements.md", "compatibility.md", "missing_skills.md", "tailored_resume.md", "interview_guide.md"}
    assert "SQL" in reports["missing_skills.md"]
    assert "SQL?" in reports["interview_guide.md"]
