import streamlit as st

st.set_page_config(page_title="Interview Preparation", page_icon="✦", layout="wide")
st.title("Interview Preparation")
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
