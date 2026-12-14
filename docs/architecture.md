# Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Home and pages]
    UI --> Intake[Resume and job intake]
    Intake --> PDF[PDF/DOCX parser]
    Intake --> JD[Manual text or guarded HTTPS fetch]
    PDF --> Profile[Candidate profile schema]
    JD --> Analysis[Structured job analysis]
    Profile --> Match[Deterministic weighted evidence coverage]
    Analysis --> Match
    Profile --> Crew[CrewAI sequential crew]
    Analysis --> Crew
    Crew --> JR[Job Researcher]
    Crew --> CP[Candidate Profiler]
    JR --> RS[Resume Strategist]
    CP --> RS
    JR --> IP[Interview Preparer]
    CP --> IP
    RS --> IP
    Crew --> Validate[Pydantic output validation]
    Validate --> Reports[Markdown reports and downloads]
    Match --> Reports
    Reports --> UI
    LLM[Configured LLM provider] <--> Crew
```

The UI is a presentation layer. Parsing, URL policy, schemas, scoring and CrewAI orchestration stay in `src/career_intelligence`. Analysis state is session-only. External LLM execution is explicit and requires a configured key.

## Trust boundaries

- Uploaded files and fetched job page text are untrusted data.
- The app processes documents in memory; the optional temp workspace helper is not used by the UI.
- URL retrieval accepts public HTTPS hosts only, validates redirect destinations, limits redirects and response size, and pins a resolved public IP for each fetch.
- Candidate content is sent to the LLM only after the user explicitly starts generation.
- Agent outputs are parsed and validated before report rendering; malformed output results in an error.
