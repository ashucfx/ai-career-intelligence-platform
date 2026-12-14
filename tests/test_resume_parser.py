import pytest
from career_intelligence.services.resume_parser import extract_text, build_candidate_profile, ResumeParseError


def test_unsupported_file_rejected():
    with pytest.raises(ResumeParseError):
        extract_text("resume.txt", b"text")


def test_size_and_empty_validation():
    with pytest.raises(ResumeParseError):
        extract_text("resume.pdf", b"x", max_bytes=0)


def test_profile_extracts_sections_and_contact():
    profile = build_candidate_profile("Jane Doe\njane@example.com\nSkills\nPython, SQL\nExperience\nEngineer 2020-2023\nEducation\nBS Computer Science")
    assert profile.name == "Jane Doe"
    assert profile.email == "jane@example.com"
    assert "Python" in profile.skills
    assert profile.experience
