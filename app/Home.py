"""Streamlit frontend for the AI Career Intelligence Platform."""
from __future__ import annotations

import hashlib
import logging
from datetime import datetime

import streamlit as st

from career_intelligence.config import get_settings
from career_intelligence.schemas import ApplicationResult, ApplicationResult as _ApplicationResult
from career_intelligence.services.application import run_application
from career_intelligence.services.compatibility import analyze_compatibility
from career_intelligence.services.job_source import JobSourceError, analyze_job, fetch_job_text
from career_intelligence.services.outputs import render_reports
from career_intelligence.services.resume_parser import ResumeParseError, build_candidate_profile, extract_text

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(page_title="Career Intelligence", page_icon="✦", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --ink:#17263c; --muted:#66758a; --line:#e6ebf1; --blue:#315efb; --pale:#f5f8fc; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--ink); }
h1,h2,h3 { font-family:'Manrope',sans-serif; letter-spacing:-.025em; }
.hero { padding:1.65rem 1.8rem; border:1px solid var(--line); border-radius:18px; background:linear-gradient(120deg,#f7f9ff,#f3f8fb); margin-bottom:1.2rem; }
.hero p,.subtle { color:var(--muted); }
.eyebrow { color:var(--blue); text-transform:uppercase; letter-spacing:.12em; font-size:.72rem; font-weight:700; }
.panel { border:1px solid var(--line); border-radius:14px; padding:1.1rem 1.2rem; background:white; }
section[data-testid="stSidebar"] { border-right:1px solid var(--line); }
div[data-testid="stMetric"] { background:white; border:1px solid var(--line); padding:14px 16px; border-radius:12px; }
</style>
""", unsafe_allow_html=True)

PAGES = ["Dashboard", "Resume Analysis", "Job Description Analysis", "Job Compatibility", "Resume Optimization", "Interview Preparation", "Generated Reports"]

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"
if "history" not in st.session_state:
    st.session_state.history = []


def current_result() -> ApplicationResult | None:
    return st.session_state.get("result")


def page_header(title: str, subtitle: str) -> None:
    st.markdown(f'<div class="hero"><div class="eyebrow">Career Intelligence Platform</div><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def sidebar() -> None:
    with st.sidebar:
        st.markdown("## ✦ Career Intelligence")
        st.caption("Your evidence-led job search workspace")
        st.divider()
        for page in PAGES:
            if st.button(page, key=f"nav_{page}", use_container_width=True, type="primary" if st.session_state.page == page else "secondary"):
                st.session_state.page = page
                st.rerun()
        st.divider()
        st.caption("Analysis stays in this browser session. Clear the session by refreshing or closing the tab.")


def show_overview() -> None:
    result = current_result()
    if result:
        c1, c2, c3 = st.columns(3)
        c1.metric("Requirements identified", len(result.job.requirements))
        c2.metric("Evidence coverage", f"{result.compatibility.score:.0f}%")
        c3.metric("Candidate skills", len(result.candidate.skills))


def dashboard() -> None:
    page_header("A clearer path to your next role", "Understand the role, connect it to your experience, and prepare with confidence.")
    result = current_result()
    if result:
        show_overview()
        st.subheader("Recent analyses")
        for item in reversed(st.session_state.history[-5:]):
            st.markdown(f"**{item['role']}** · {item['time']} · Evidence coverage {item['score']:.0f}%")
    else:
        st.info("Start by adding your resume and a job description. Your analysis will be available across the pages in this session.")
        st.markdown("### Your workspace")
        cards = [("01", "Resume analysis", "Extract your experience, skills, education and projects."),
                 ("02", "Job requirements", "Paste a description or provide a public job posting URL."),
                 ("03", "Compatibility", "Review evidence matches and gaps with transparent scoring."),
                 ("04", "Preparation", "Generate tailored resume and interview materials with CrewAI.")]
        columns = st.columns(2)
        for i, (num, title, desc) in enumerate(cards):
            with columns[i % 2]:
                st.markdown(f'<div class="panel"><span class="eyebrow">{num}</span><h3>{title}</h3><p class="subtle">{desc}</p></div>', unsafe_allow_html=True)
                st.write("")
    st.divider()
    with st.expander("Create an analysis", expanded=not bool(result)):
        upload = st.file_uploader("Resume (PDF or DOCX)", type=["pdf", "docx"], key="dashboard_upload")
        job_mode = st.radio("Job description source", ["Paste text", "Job URL"], horizontal=True, key="dashboard_job_mode")
        job_text = st.text_area("Job description", height=180, key="dashboard_job_text") if job_mode == "Paste text" else None
        job_url = st.text_input("Public HTTPS job posting URL", key="dashboard_job_url") if job_mode == "Job URL" else None
        if st.button("Analyze resume and role", type="primary", use_container_width=True):
            if not upload:
                st.error("Upload a PDF or DOCX resume to continue.")
            elif not (job_text and job_text.strip()) and not (job_url and job_url.strip()):
                st.error("Paste a job description or provide its URL.")
            else:
                with st.spinner("Extracting resume and analyzing job requirements…"):
                    try:
                        original = upload.getvalue()
                        resume_text = extract_text(upload.name, original, get_settings().max_document_bytes)
                        candidate = build_candidate_profile(resume_text)
                        source_job_text = job_text.strip() if job_text and job_text.strip() else fetch_job_text(job_url or "", get_settings().request_timeout_seconds)
                        job = analyze_job(source_job_text, job_url, get_settings().max_job_text_chars)
                        compatibility = analyze_compatibility(candidate, job)
                        st.session_state.resume_original = original
                        st.session_state.resume_filename = upload.name
                        st.session_state.resume_text = resume_text
                        st.session_state.candidate = candidate
                        st.session_state.job = job
                        st.session_state.compatibility = compatibility
                        st.session_state.job_text = source_job_text
                        st.session_state.analysis_hash = hashlib.sha256(original + (job_text or job_url or "").encode()).hexdigest()
                        st.session_state.result = None
                        st.session_state.history.append({"role": job.title or "Job analysis", "time": datetime.now().strftime("%b %d, %H:%M"), "score": compatibility.score})
                        st.success("Analysis ready. Explore the pages from the sidebar.")
                        st.rerun()
                    except (ValueError, ResumeParseError, JobSourceError) as exc:
                        st.error(str(exc))
                        if job_url and "job" in str(exc).lower():
                            st.caption("If the page blocks access, switch to Paste text and add the job description manually.")
                    except Exception:
                        logger.exception("Input analysis failed")
                        st.error("We could not process this analysis. Check your file and job description, then try again.")


def need_inputs() -> bool:
    if "candidate" not in st.session_state or "job" not in st.session_state:
        st.warning("Add a resume and job description on the Dashboard to unlock this analysis.")
        return False
    return True


def resume_analysis() -> None:
    page_header("Resume analysis", "Review the information extracted from your document before using it in recommendations.")
    if not need_inputs():
        return
    candidate = st.session_state.candidate
    st.subheader("Candidate information")
    c1, c2, c3 = st.columns(3)
    c1.text_input("Name", value=candidate.name or "", key="confirm_name")
    c2.text_input("Email", value=candidate.email or "", key="confirm_email")
    c3.text_input("Phone", value=candidate.phone or "", key="confirm_phone")
    if st.button("Save confirmed details"):
        candidate.name = st.session_state.confirm_name or None
        candidate.email = st.session_state.confirm_email or None
        candidate.phone = st.session_state.confirm_phone or None
        st.session_state.candidate = candidate
        st.success("Candidate details updated for this session.")
    a, b = st.columns([1, 1])
    with a:
        st.markdown("### Skills")
        st.write(", ".join(candidate.skills) if candidate.skills else "No dedicated skills section was detected.")
        st.markdown("### Education")
        st.write("\n\n".join(candidate.education) if candidate.education else "No education section was detected.")
    with b:
        st.markdown("### Experience")
        st.write("\n\n".join(candidate.experience) if candidate.experience else "No experience section was detected.")
        st.markdown("### Projects")
        st.write("\n\n".join(candidate.projects) if candidate.projects else "No projects section was detected.")
    with st.expander("Extracted resume text"):
        st.text_area("Source text", st.session_state.resume_text, height=350, disabled=True, label_visibility="collapsed")
    st.caption(f"Original uploaded file retained separately in session memory: {st.session_state.resume_filename}")


def job_analysis() -> None:
    page_header("Job description analysis", "See the requirements and responsibilities identified from your selected role.")
    if not need_inputs():
        return
    job = st.session_state.job
    st.markdown(f"### {job.title or 'Role not identified'}")
    if job.company:
        st.caption(job.company)
    if job.source_url:
        st.caption(f"Source: {job.source_url}")
    required = [r.text for r in job.requirements if r.priority == "required"]
    preferred = [r.text for r in job.requirements if r.priority == "preferred"]
    left, right = st.columns(2)
    with left:
        st.markdown("#### Required")
        st.markdown("\n".join(f"- {x}" for x in required) or "No explicitly required items detected.")
        st.markdown("#### Technical skills")
        st.write(", ".join(job.technical_skills) or "No known technical terms detected.")
    with right:
        st.markdown("#### Preferred")
        st.markdown("\n".join(f"- {x}" for x in preferred) or "No explicitly preferred items detected.")
        st.markdown("#### Experience")
        st.markdown("\n".join(f"- {x}" for x in job.experience_requirements) or "No experience requirement detected.")
    st.markdown("#### Responsibilities")
    st.markdown("\n".join(f"- {x}" for x in job.responsibilities) or "No responsibility statements detected.")
    with st.expander("Edit job description"):
        edited = st.text_area("Job description text", st.session_state.job_text, height=260)
        if st.button("Re-analyze description"):
            try:
                job = analyze_job(edited)
                st.session_state.job = job
                st.session_state.job_text = edited
                st.session_state.compatibility = analyze_compatibility(st.session_state.candidate, job)
                st.session_state.result = None
                st.success("Job analysis updated.")
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))


def compatibility() -> None:
    page_header("Job compatibility", "An evidence-based comparison to guide your next steps—not a hiring prediction.")
    if not need_inputs():
        return
    report = st.session_state.compatibility
    score_col, detail = st.columns([1, 2])
    with score_col:
        st.metric("Evidence coverage", f"{report.score:.0f}%")
        st.progress(report.score / 100)
        st.caption("Heuristic coverage only. This is not an official ATS score.")
    with detail:
        st.markdown("### Scoring method")
        st.write(report.methodology)
        for item in report.limitations:
            st.caption(f"• {item}")
    match_col, gap_col = st.columns(2)
    with match_col:
        st.markdown("### Supported matches")
        matched = [m for m in report.matches if m.matched]
        for item in matched:
            st.markdown(f"**✓ {item.requirement}**\n\nEvidence: {'; '.join(item.evidence)}")
        if not matched:
            st.info("No requirement matches were identified by the keyword evidence check.")
    with gap_col:
        st.markdown("### Missing required skills and gaps")
        for item in report.matches:
            if not item.matched:
                st.markdown(f"- **{item.priority.title()}:** {item.requirement}")
        if not report.gaps:
            st.success("No gaps detected by this heuristic.")
    st.markdown("### Relevant candidate projects")
    st.write("\n".join(f"- {x}" for x in st.session_state.candidate.projects) or "No project section was detected.")
    st.markdown("### Experience alignment")
    st.write("\n".join(f"- {x}" for x in st.session_state.candidate.experience) or "No experience section was detected.")
    st.markdown("### Improvement recommendations")
    recommendations = [f"Add specific resume evidence for: {gap}" for gap in report.gaps]
    recommendations += ["Confirm that extracted dates, titles and outcomes are accurate.", "Use terminology from the job description only where it truthfully describes your experience."]
    st.markdown("\n".join(f"- {x}" for x in recommendations))


def agent_results() -> ApplicationResult | None:
    if st.session_state.get("result"):
        return st.session_state.result
    settings = get_settings()
    if not settings.openai_api_key:
        st.warning("Agent generation requires OPENAI_API_KEY in the local environment. Intake and compatibility analysis work without it.")
        return None
    st.info("CrewAI will send resume and job text to the configured LLM provider. Start only if you are comfortable sharing these inputs with that provider.")
    if st.button("Generate with four CrewAI agents", type="primary"):
        with st.spinner("CrewAI is preparing tailored materials… This may take a few minutes."):
            try:
                result = run_application(st.session_state.resume_filename, st.session_state.resume_original,
                                         st.session_state.job_text, use_agents=True, settings=settings)
                st.session_state.result = result
                st.success("Agent run completed. Review every factual claim before using the generated materials.")
                st.rerun()
            except Exception as exc:
                logger.exception("Agent run failed")
                st.error("Agent run failed. Check the configured model and credentials, then retry. No generated output was saved.")
    return None


def resume_optimization() -> None:
    page_header("Resume optimization", "Review generated suggestions alongside your original source before approving a final version.")
    if not need_inputs():
        return
    original = st.session_state.resume_text
    result = current_result()
    if result is None:
        st.markdown("### Original resume")
        st.text_area("Original extracted content", original, height=300, disabled=True)
        st.markdown("### Suggested version")
        st.caption("No AI-generated resume is available yet. Run CrewAI to request suggestions; this page will not invent sample output.")
        result = agent_results()
        if not result:
            return
    st.markdown("### Section comparison")
    left, right = st.columns(2)
    with left:
        st.markdown("#### Original")
        st.text_area("Original content", original, height=360, disabled=True, key="opt_original")
    with right:
        st.markdown("#### Agent output — review required")
        draft = st.text_area("Generated content", result.tailored_resume.markdown, height=360, key="optimized_draft")
    if result.tailored_resume.unsupported_claims or result.tailored_resume.items_for_confirmation:
        st.warning("Factuality review required: " + "; ".join(result.tailored_resume.unsupported_claims + result.tailored_resume.items_for_confirmation))
    approved = st.checkbox("I reviewed this draft and approve it for download.", key="resume_approved")
    if approved:
        st.download_button("Download approved resume (Markdown)", draft, file_name="tailored_resume.md", mime="text/markdown")


def interview_preparation() -> None:
    page_header("Interview preparation", "Prepare examples grounded in your experience and the requirements of this role.")
    if not need_inputs():
        return
    result = current_result()
    if result is None:
        st.caption("Interview questions will appear after a CrewAI run. No sample questions are shown as generated content.")
        result = agent_results()
        if not result:
            return
    guide = result.interview_guide
    for title, items in (("Technical questions", guide.technical_questions), ("Behavioral questions", guide.behavioral_questions),
                         ("Role-specific questions", guide.role_specific_questions), ("Suggested answer frameworks", guide.answer_frameworks),
                         ("Areas to prepare", guide.preparation_topics)):
        st.subheader(title)
        if items:
            for i, item in enumerate(items, 1):
                st.markdown(f"**{i}.** {item}")
        else:
            st.caption("This section was not returned in structured form by the current backend workflow.")


def generated_reports() -> None:
    page_header("Generated reports", "Download the analysis and any reviewed materials from this session.")
    if not need_inputs():
        return
    candidate = st.session_state.candidate
    job = st.session_state.job
    compatibility_report = st.session_state.compatibility
    result = current_result()
    if result:
        reports = render_reports(result)
    else:
        # Build deterministic report bundle without implying that agent outputs exist.
        from career_intelligence.schemas import InterviewGuide, TailoringResult
        result = _ApplicationResult(candidate=candidate, job=job, compatibility=compatibility_report,
            tailored_resume=TailoringResult(markdown="Not generated — run the CrewAI workflow from Resume Optimization."),
            interview_guide=InterviewGuide(technical_questions=[], behavioral_questions=[], role_specific_questions=[], answer_frameworks=[], preparation_topics=[]))
        reports = render_reports(result)
    for filename, markdown in reports.items():
        with st.expander(filename.replace(".md", "").replace("_", " ").title()):
            st.markdown(markdown)
            st.download_button(f"Download {filename}", markdown, filename, "text/markdown", key=f"download_{filename}")
    summary = "\n\n---\n\n".join(f"<!-- {name} -->\n{body}" for name, body in reports.items())
    st.download_button("Download all reports", summary, "career_analysis_reports.md", "text/markdown", type="primary")


st.title("AI Career Intelligence")
dashboard()
