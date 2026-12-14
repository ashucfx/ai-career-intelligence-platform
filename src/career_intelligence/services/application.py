"""Application service joining deterministic intake/scoring with CrewAI orchestration."""
import logging
import json
from career_intelligence.config import Settings, get_settings
from career_intelligence.schemas import ApplicationResult, InterviewGuide, TailoringResult
from career_intelligence.services.compatibility import analyze_compatibility
from career_intelligence.services.job_source import analyze_job, fetch_job_text, JobSourceError
from career_intelligence.services.resume_parser import build_candidate_profile, extract_text

logger = logging.getLogger(__name__)


def prepare_inputs(filename: str, content: bytes, job_text: str | None = None, job_url: str | None = None,
                   settings: Settings | None = None):
    settings = settings or get_settings()
    resume_text = extract_text(filename, content, settings.max_document_bytes)
    candidate = build_candidate_profile(resume_text)
    if not job_text and job_url:
        try:
            job_text = fetch_job_text(job_url, settings.request_timeout_seconds)
        except JobSourceError:
            logger.warning("Job URL extraction failed; manual description may be supplied as fallback")
            raise
    if not job_text:
        raise ValueError("Provide a pasted job description or a publicly accessible job URL.")
    job = analyze_job(job_text, job_url, settings.max_job_text_chars)
    compatibility = analyze_compatibility(candidate, job)
    return resume_text, candidate, job, compatibility


def run_application(filename: str, content: bytes, job_text: str | None = None,
                    job_url: str | None = None, use_agents: bool = True,
                    settings: Settings | None = None) -> ApplicationResult:
    """Run full workflow; use_agents=False is rejected rather than returning simulated output."""
    settings = settings or get_settings()
    resume_text, candidate, job, compatibility = prepare_inputs(filename, content, job_text, job_url, settings)
    if not use_agents:
        raise ValueError("Agent execution is disabled. The core workflow requires use_agents=True; use parsing services directly for offline processing.")
    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is required to run the CrewAI workflow.")
    try:
        from career_intelligence.crew.workflow import run_crew
        raw = run_crew(resume_text, job_text or "", settings.openai_api_key.get_secret_value(), settings.openai_model_name)
    except Exception:
        logger.exception("CrewAI workflow failed")
        raise
    try:
        strategy = json.loads(str(getattr(raw["strategy"], "raw", raw["strategy"])))
        interview = json.loads(str(getattr(raw["interview"], "raw", raw["interview"])))
        tailored = TailoringResult.model_validate(strategy)
        interview_guide = InterviewGuide.model_validate(interview)
    except (KeyError, TypeError, json.JSONDecodeError, ValueError) as exc:
        logger.warning("CrewAI returned unstructured output")
        raise ValueError("CrewAI completed but returned output that did not match the required report structure. Please retry.") from exc
    result = ApplicationResult(candidate=candidate, job=job, compatibility=compatibility,
        tailored_resume=tailored, interview_guide=interview_guide)
    return result
