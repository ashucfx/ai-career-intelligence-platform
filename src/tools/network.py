"""Safe public job URL retrieval."""
from career_intelligence.services.job_source import JobSourceError, fetch_job_text

__all__ = ["JobSourceError", "fetch_job_text"]
