import pytest
from career_intelligence.schemas import CandidateProfile, JobAnalysis, JobRequirement
from career_intelligence.services.compatibility import analyze_compatibility
from career_intelligence.services.job_source import analyze_job, JobSourceError, _validate_public_url


def test_manual_job_analysis_extracts_skills_and_requirements():
    job = analyze_job("Senior Python Engineer\nRequired: Python and SQL\nYou will build APIs\n5 years experience")
    assert "Python" in job.technical_skills
    assert job.requirements


def test_explainable_weighted_match():
    candidate = CandidateProfile(skills=["Python"], experience=["Built Python services"])
    job = JobAnalysis(requirements=[JobRequirement(text="Python required", category="skill", priority="required"),
                                   JobRequirement(text="Kubernetes preferred", category="skill", priority="preferred")])
    report = analyze_compatibility(candidate, job)
    assert report.score == 75
    assert report.matches[0].matched and not report.matches[1].matched
    assert "not an official ats" in " ".join(report.limitations).lower()


def test_job_text_length_validation():
    with pytest.raises(JobSourceError):
        analyze_job("too long", max_chars=2)


def test_private_url_rejected(monkeypatch):
    monkeypatch.setattr("socket.getaddrinfo", lambda *a, **k: [(None, None, None, None, ("127.0.0.1", 0))])
    with pytest.raises(JobSourceError):
        _validate_public_url("https://example.com/job")
