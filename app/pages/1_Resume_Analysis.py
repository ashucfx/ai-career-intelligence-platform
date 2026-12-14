import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from career_intelligence.ui import apply_theme, brand_sidebar, page_header

st.set_page_config(page_title="Resume Analysis", page_icon="✦", layout="wide")
apply_theme()
brand_sidebar()
page_header("Your profile", "Resume Analysis", "Review the experience and skills extracted from your resume before using them in recommendations.")
profile = st.session_state.get("candidate")
if not profile:
    st.info("Start an analysis from Home to view extracted resume information.")
else:
    st.subheader("Candidate information")
    st.write({"Name": profile.name, "Email": profile.email, "Phone": profile.phone})
    left, right = st.columns(2)
    left.markdown("### Skills\n" + (", ".join(profile.skills) or "No skills section detected."))
    left.markdown("### Education\n" + ("\n".join(profile.education) or "No education section detected."))
    right.markdown("### Experience\n" + ("\n".join(profile.experience) or "No experience section detected."))
    right.markdown("### Projects\n" + ("\n".join(profile.projects) or "No projects section detected."))
    with st.expander("Extracted source text"):
        st.text(st.session_state.get("resume_text", ""))
