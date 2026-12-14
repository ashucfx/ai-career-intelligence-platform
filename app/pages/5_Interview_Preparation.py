import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from career_intelligence.ui import apply_theme, brand_sidebar, page_header

st.set_page_config(page_title="Interview Preparation", page_icon="✦", layout="wide")
apply_theme()
brand_sidebar()
page_header("Practice with purpose", "Interview Preparation", "Prepare concise examples grounded in your experience and the responsibilities of this role.")
result = st.session_state.get("result")
if not result:
    st.info("Run the CrewAI workflow from Resume Optimization to create interview materials. No sample output is shown.")
else:
    guide = result.interview_guide
    for title, values in (("Technical questions", guide.technical_questions), ("Behavioral questions", guide.behavioral_questions),
                          ("Role-specific questions", guide.role_specific_questions), ("Answer frameworks", guide.answer_frameworks),
                          ("Preparation topics", guide.preparation_topics)):
        st.subheader(title)
        if values:
            st.markdown("\n".join(f"- {value}" for value in values))
        else:
            st.caption("No structured items returned for this section.")
