import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from career_intelligence.services.compatibility import analyze_compatibility
from career_intelligence.services.job_source import analyze_job
from career_intelligence.ui import apply_theme, brand_sidebar, page_header

st.set_page_config(page_title="Job Analysis", page_icon="✦", layout="wide")
apply_theme()
brand_sidebar()
page_header("Role brief", "Job Description Analysis", "Turn the job post into a clear list of role requirements, preferred qualifications, and responsibilities.")
job = st.session_state.get("job")
if not job:
    st.info("Start an analysis from Home to view extracted job requirements.")
else:
    st.subheader(job.title or "Role not identified")
    required, preferred = st.columns(2)
    required.markdown("### Required\n" + "\n".join(f"- {r.text}" for r in job.requirements if r.priority == "required") or "No explicit required items detected.")
    preferred.markdown("### Preferred\n" + "\n".join(f"- {r.text}" for r in job.requirements if r.priority == "preferred") or "No explicit preferred items detected.")
    st.markdown("### Technical skills\n" + (", ".join(job.technical_skills) or "None detected"))
    st.markdown("### Responsibilities\n" + ("\n".join(f"- {x}" for x in job.responsibilities) or "None detected"))
    with st.expander("Edit source job description"):
        edited = st.text_area("Job text", st.session_state.get("job_text", ""), height=250)
        if st.button("Save and re-analyze"):
            try:
                parsed = analyze_job(edited)
                st.session_state.job = parsed
                st.session_state.job_text = edited
                if st.session_state.get("candidate"):
                    st.session_state.compatibility = analyze_compatibility(st.session_state.candidate, parsed)
                st.session_state.pop("result", None)
                st.success("Job description updated.")
            except ValueError as exc:
                st.error(str(exc))
