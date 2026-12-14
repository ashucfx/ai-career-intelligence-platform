# AI Career Intelligence Platform

**Turn a resume and a job description into a focused, evidence-led application plan.**

The AI Career Intelligence Platform helps job seekers understand role requirements, connect them to their experience, improve resume relevance without inventing facts, and prepare for interviews.

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![CrewAI](https://img.shields.io/badge/CrewAI-Multi--agent-1B1F23)](https://www.crewai.com/)
[![Pydantic](https://img.shields.io/badge/Pydantic-Validation-E92063?logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)
[![pytest](https://img.shields.io/badge/pytest-tests-0A9EDC?logo=pytest&logoColor=white)](https://pytest.org/)

## ✨ What it does

- 📄 Reads resume text from PDF and DOCX files and identifies common sections.
- 🧭 Accepts a pasted job description or extracts text from a public HTTPS job page.
- 🧩 Organizes role requirements, skills, experience expectations, and responsibilities.
- 📊 Compares job requirements to resume evidence with transparent weighted matching.
- 🤖 Uses four CrewAI agents for job research, candidate profiling, resume strategy, and interview preparation.
- ✅ Validates structured agent results and asks the user to review resume claims before download.
- 📥 Creates Markdown reports for requirements, compatibility, gaps, resume output, and interview preparation.

The compatibility value is a keyword evidence coverage heuristic. It is **not** an official ATS score or a hiring prediction.

## 🧰 Technology stack

| Area | Technologies |
| --- | --- |
| Interface | 🐍 Python · 🎈 Streamlit |
| Agent orchestration | 🤝 CrewAI |
| Data contracts and settings | 🛡️ Pydantic · pydantic-settings |
| Document processing | 📕 pypdf · 📝 python-docx |
| Job page retrieval | 🌐 httpx · 🍲 Beautiful Soup |
| Quality | 🧪 pytest · 🔧 respx |
| Model provider | 🧠 OpenAI-compatible model through CrewAI |

## 🏗️ Architecture

```mermaid
flowchart LR
    Person[Job seeker] --> UI[Streamlit application]
    UI --> Upload[Resume upload]
    UI --> JobInput[Job text or public URL]
    Upload --> Parse[PDF/DOCX parser]
    Parse --> Profile[Candidate profile]
    JobInput --> Analyze[Job requirements analysis]
    Profile --> Score[Weighted evidence matching]
    Analyze --> Score
    Profile --> Crew[CrewAI sequential workflow]
    Analyze --> Crew
    Crew --> Researcher[Job Researcher]
    Crew --> Profiler[Candidate Profiler]
    Researcher --> Strategist[Resume Strategist]
    Profiler --> Strategist
    Researcher --> Interview[Interview Specialist]
    Profiler --> Interview
    Strategist --> Interview
    Crew --> Schema[Pydantic validation]
    Schema --> Output[Reviewable reports]
    Score --> Output
    Output --> UI
    Model[Configured LLM] <--> Crew
```

The application layer handles file and URL intake, parsing, scoring, validation, and report generation. CrewAI coordinates the four specialist agents. The interface invokes model work only after the user selects **Generate with four CrewAI agents**.

## 🔄 Multi-agent workflow

```mermaid
sequenceDiagram
    participant UI as Streamlit
    participant JR as Job Researcher
    participant CP as Candidate Profiler
    participant RS as Resume Strategist
    participant IP as Interview Specialist
    UI->>JR: Job description source text
    UI->>CP: Resume source text
    JR-->>RS: Structured job requirements
    CP-->>RS: Candidate evidence profile
    JR-->>IP: Job analysis context
    CP-->>IP: Candidate evidence context
    RS-->>IP: Resume strategy and draft
    IP-->>UI: Validated interview guide
    RS-->>UI: Validated resume draft and review flags
```

Source documents are treated as untrusted input. Candidate facts should come from the resume; unsupported details should be flagged for confirmation. Outputs that fail schema validation are reported as errors instead of being displayed as a finished resume or guide.

## 🗂️ Project structure

```text
ai-career-intelligence-platform/
├── app/
│   ├── Home.py
│   └── pages/
├── docs/
│   └── architecture.md
├── notebooks/
│   └── original_job_application_booster.ipynb
├── src/
│   ├── agents/                 # Agent factory exports
│   ├── career_intelligence/    # Schemas, services and CrewAI implementation
│   ├── parsers/
│   ├── services/
│   ├── tasks/
│   ├── tools/
│   ├── utils/
│   └── workflows/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── pyproject.toml
```

## 🚀 Run locally

### Requirements

- Python 3.11–3.13
- An OpenAI API key only if you want to run the CrewAI generation workflow

### Install

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `OPENAI_API_KEY` in `.env` for agent generation. Keep `.env` private; it is ignored by Git. The resume parser, job analysis, compatibility view, and Markdown analysis reports can be used without an API key.

### Start the app

```powershell
python -m streamlit run app/Home.py
```

1. Upload a PDF or DOCX resume on Home.
2. Paste a job description, or enter a public HTTPS posting URL.
3. Review resume extraction and job requirements.
4. Inspect evidence matches, gaps, and recommendations.
5. Optionally start CrewAI generation, review its output, and download the reports.

Some job sites block automated retrieval or require JavaScript. If URL extraction fails, paste the job description instead.

## 🧪 Tests

Run tests without invoking a paid model:

```powershell
python -m pytest -q
```

The suite covers resume parsing/profile extraction, manual and mocked URL job intake, URL security policy, mocked CrewAI output validation, report generation, and Streamlit page rendering.

## ☁️ Streamlit Community Cloud

1. Push the repository to GitHub.
2. Create a Community Cloud app with `app/Home.py` as its entrypoint.
3. Use Python 3.11–3.13 and install dependencies from `requirements.txt`.
4. Add model credentials under **App settings → Secrets**:

   ```toml
   OPENAI_API_KEY = "your-provider-key"
   OPENAI_MODEL_NAME = "gpt-4o-mini"
   ```

5. Restart the app and check it using non-sensitive sample files before processing personal resumes.

Never commit credentials. Streamlit Secrets are read through `st.secrets`; local development can use environment variables or `.env`.

## 🔒 Privacy and security

- Uploaded documents and extracted text are kept in Streamlit session memory; there is no account database or persistent profile storage.
- Resume and job text are sent to the configured model provider only when agent generation is explicitly started.
- Credentials are read from environment settings or Streamlit Secrets and are not printed in application logs.
- Job URL fetching accepts public HTTPS URLs, checks redirect destinations, limits redirects and response size, and blocks non-public IP addresses.
- Review generated resume content for accuracy before using it in an application.

## 📌 Limitations

- Scanned/image-only PDFs need OCR, which is not included.
- Parsing and job requirement extraction use heuristics and may miss unusual layouts or phrasing.
- URL extraction does not execute JavaScript and cannot access authenticated pages.
- The compatibility score uses weighted keyword evidence coverage and may miss semantic equivalents.
- Live model output can vary; malformed structured responses fail validation and need a retry.
- GitHub/portfolio candidate research and Serper search are not wired into the current workflow.
- Downloads are Markdown; PDF and DOCX report generation are not included.
- The interface has no authentication, persistent history, or configurable data-retention system.
- Architecture details are in [docs/architecture.md](docs/architecture.md).
