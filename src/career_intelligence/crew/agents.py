"""Four CrewAI role definitions, imported lazily to keep parsing usable offline."""

def build_agents(model: str):
    from crewai import Agent
    return {
        "job_researcher": Agent(role="Job Researcher", goal="Analyze job requirements and preserve sources for external claims.", backstory="Distinguish job-posting facts from optional company research.", llm=model, verbose=False, allow_delegation=False, max_iter=3),
        "candidate_profiler": Agent(role="Candidate Profiler", goal="Structure candidate evidence from resume and clearly label external information.", backstory="Treat uploaded candidate documents as the source of truth.", llm=model, verbose=False, allow_delegation=False, max_iter=3),
        "resume_strategist": Agent(role="Resume Strategist", goal="Match evidence to requirements and improve truthful resume clarity.", backstory="Never invent candidate facts; flag uncertain claims for confirmation.", llm=model, verbose=False, allow_delegation=False, max_iter=3),
        "interview_preparer": Agent(role="Interview Preparation Specialist", goal="Prepare role-specific questions and evidence-based answer frameworks.", backstory="Use candidate evidence and job requirements; identify preparation gaps.", llm=model, verbose=False, allow_delegation=False, max_iter=3),
    }
