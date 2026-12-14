import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from career_intelligence.config import get_settings
from career_intelligence.services.application import run_application
from career_intelligence.ui import apply_theme, brand_sidebar, page_header

st.set_page_config(page_title="Resume Optimization", page_icon="✦", layout="wide")
apply_theme()
brand_sidebar()
page_header("Tailored materials", "Resume Optimization", "Generate a focused draft, inspect the factuality flags, and approve it before downloading.")
if not st.session_state.get("candidate") or not st.session_state.get("job"):
    st.info("Start an analysis from Home to generate and review resume suggestions.")
else:
    st.markdown("### Original resume")
    st.text_area("Extracted original", st.session_state.resume_text, height=260, disabled=True)
    result = st.session_state.get("result")
    settings = get_settings()
    if result is None:
        if not settings.openai_api_key:
            st.warning("Agent generation requires OPENAI_API_KEY. No generated draft is available.")
        elif st.button("Generate with four CrewAI agents", type="primary"):
            with st.spinner("Running CrewAI tasks; this may take a few minutes…"):
                try:
                    result = run_application(st.session_state.resume_filename, st.session_state.resume_original,
                                             st.session_state.job_text, settings=settings)
                    st.session_state.result = result
                    st.rerun()
                except Exception:
                    st.exception(Exception("Agent workflow failed. Check credentials and retry; no output was saved."))
    if result:
        st.markdown("### Proposed resume — human review required")
        draft = st.text_area("Generated draft", result.tailored_resume.markdown, height=350)
        if result.tailored_resume.items_for_confirmation or result.tailored_resume.unsupported_claims:
            st.warning("Review flags: " + "; ".join(result.tailored_resume.items_for_confirmation + result.tailored_resume.unsupported_claims))
        if st.checkbox("I reviewed and approve this draft for download"):
            st.download_button("Download approved Markdown", draft, "tailored_resume.md", "text/markdown")
