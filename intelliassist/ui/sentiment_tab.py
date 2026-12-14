"""Tab 3: Sentiment & intent analysis."""
import streamlit as st

from intelliassist import config
from intelliassist.guardrails import RATE_LIMIT_REPLY, allow_request
from intelliassist.llm import ask_gemini
from intelliassist.prompts import build_analysis_prompt


def render_sentiment_tab():
    st.subheader("Tone, intent and themes")
    st.caption("Understand how the document sounds, why it was written and what it is about.")
    if not st.session_state.all_text:
        st.info("Upload and process documents to run semantic tone and intent extraction.")
    else:
        if st.button("Analyze Tone, Intent & Key Entities", type="primary"):
            if not allow_request(st.session_state):
                st.warning(RATE_LIMIT_REPLY)
                return
            with st.spinner("Evaluating semantics and communication intent..."):
                sample_text = st.session_state.all_text[:config.SENTIMENT_CHAR_LIMIT]
                st.session_state.analysis_output = ask_gemini(build_analysis_prompt(sample_text))
        if st.session_state.get("analysis_output"):
            st.markdown(st.session_state.analysis_output)
