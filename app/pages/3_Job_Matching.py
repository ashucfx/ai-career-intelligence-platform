import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from career_intelligence.services.compatibility import analyze_compatibility
from career_intelligence.ui import apply_theme, brand_sidebar, page_header

st.set_page_config(page_title="Job Matching", page_icon="✦", layout="wide")
apply_theme()
brand_sidebar()
page_header("Evidence match", "Job Compatibility", "See where your resume supports the role requirements and where you may want to add evidence.")
candidate, job = st.session_state.get("candidate"), st.session_state.get("job")
if not candidate or not job:
    st.info("Start an analysis from Home to view explainable compatibility results.")
else:
    report = analyze_compatibility(candidate, job)
    score, method = st.columns([1, 2])
    score.metric("Evidence coverage", f"{report.score:.0f}%")
    score.progress(report.score / 100)
    method.markdown("### Methodology\n" + report.methodology)
    method.warning("Heuristic only. This is not an official ATS score or hiring prediction.")
    matched, gaps = st.columns(2)
    matched.markdown("### Evidence matches")
    gaps.markdown("### Gaps")
    for item in report.matches:
        target = matched if item.matched else gaps
        target.markdown(f"- **{item.requirement}**" + (f"\n  Evidence: {'; '.join(item.evidence)}" if item.evidence else ""))
    for limitation in report.limitations:
        st.caption(limitation)
