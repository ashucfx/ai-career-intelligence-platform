from types import SimpleNamespace
import json
import pytest

from career_intelligence.config import Settings
from career_intelligence.services import application


def test_run_application_validates_structured_mocked_crew(monkeypatch):
    resume = b"not used because extractor mocked"
    monkeypatch.setattr(application, "extract_text", lambda *a: "Candidate Name\nSkills\nPython\nExperience\nEngineer")
    monkeypatch.setattr(application, "build_candidate_profile", lambda text: __import__("career_intelligence.schemas", fromlist=["CandidateProfile"]).CandidateProfile(skills=["Python"], evidence=[]))
    def fake_crew(candidate_text, job_text, api_key, model):
        assert "Candidate Name" in candidate_text
        assert "Senior Python Engineer" in job_text
        assert api_key == "secret-test"
        return {
            "strategy": SimpleNamespace(raw=json.dumps({"markdown": "# Candidate\nPython Engineer", "unsupported_claims": [], "items_for_confirmation": []})),
            "interview": SimpleNamespace(raw=json.dumps({"technical_questions": ["How do you use Python?"], "behavioral_questions": [], "role_specific_questions": [], "answer_frameworks": ["Situation, task, action, result"], "preparation_topics": []})),
        }
    monkeypatch.setattr("career_intelligence.crew.workflow.run_crew", fake_crew)
    settings = Settings(openai_api_key="secret-test")
    result = application.run_application("resume.pdf", resume, "Senior Python Engineer\nRequired: Python", settings=settings)
    assert "Python Engineer" in result.tailored_resume.markdown
    assert result.interview_guide.technical_questions


def test_invalid_agent_output_fails_closed(monkeypatch):
    monkeypatch.setattr(application, "extract_text", lambda *a: "Candidate Name\nSkills\nPython")
    monkeypatch.setattr(application, "build_candidate_profile", lambda text: __import__("career_intelligence.schemas", fromlist=["CandidateProfile"]).CandidateProfile(skills=["Python"]))
    monkeypatch.setattr("career_intelligence.crew.workflow.run_crew", lambda *a: {"strategy": "bad", "interview": "bad"})
    with pytest.raises(ValueError, match="did not match"):
        application.run_application("resume.pdf", b"x", "Role\nRequired Python", settings=Settings(openai_api_key="secret-test"))


def test_agent_run_requires_key_without_calling_external(monkeypatch):
    monkeypatch.setattr(application, "extract_text", lambda *a: "Candidate Name")
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        application.run_application("resume.pdf", b"x", "Role", settings=Settings())
