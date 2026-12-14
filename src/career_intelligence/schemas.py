"""Validated data contracts shared by ingestion, analysis and orchestration."""
from typing import Literal
from pydantic import BaseModel, Field, HttpUrl, field_validator


class CandidateEvidence(BaseModel):
    category: Literal["skill", "experience", "education", "project", "achievement", "other"]
    text: str
    source: Literal["resume", "candidate_input", "external"] = "resume"


class CandidateProfile(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    sections: dict[str, str] = Field(default_factory=dict)
    skills: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    evidence: list[CandidateEvidence] = Field(default_factory=list)


class JobRequirement(BaseModel):
    text: str
    category: Literal["skill", "experience", "education", "responsibility", "qualification", "other"]
    priority: Literal["required", "preferred", "unspecified"] = "unspecified"


class JobAnalysis(BaseModel):
    title: str | None = None
    company: str | None = None
    requirements: list[JobRequirement] = Field(default_factory=list)
    technical_skills: list[str] = Field(default_factory=list)
    nontechnical_skills: list[str] = Field(default_factory=list)
    experience_requirements: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    source_url: HttpUrl | None = None

    @field_validator("technical_skills", "nontechnical_skills", "experience_requirements", "responsibilities")
    @classmethod
    def clean_lists(cls, values: list[str]) -> list[str]:
        return list(dict.fromkeys(v.strip() for v in values if v and v.strip()))


class MatchItem(BaseModel):
    requirement: str
    priority: str
    matched: bool
    evidence: list[str] = Field(default_factory=list)


class CompatibilityReport(BaseModel):
    score: float = Field(ge=0, le=100)
    methodology: str
    limitations: list[str]
    matches: list[MatchItem]
    gaps: list[str]
    missing_information: list[str] = Field(default_factory=list)


class TailoringResult(BaseModel):
    markdown: str
    unsupported_claims: list[str] = Field(default_factory=list)
    items_for_confirmation: list[str] = Field(default_factory=list)


class InterviewGuide(BaseModel):
    technical_questions: list[str]
    behavioral_questions: list[str]
    role_specific_questions: list[str]
    answer_frameworks: list[str]
    preparation_topics: list[str]


class ApplicationResult(BaseModel):
    candidate: CandidateProfile
    job: JobAnalysis
    compatibility: CompatibilityReport
    tailored_resume: TailoringResult
    interview_guide: InterviewGuide
