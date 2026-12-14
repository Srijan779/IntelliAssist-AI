"""Tab 2: Smart summarizer."""
import streamlit as st

from intelliassist import config
from intelliassist.guardrails import RATE_LIMIT_REPLY, allow_request
from intelliassist.llm import ask_gemini
from intelliassist.prompts import build_summary_prompt


def render_summarizer_tab():
    st.subheader("Summarize your documents")
    st.caption("Pick a style and get a summary of everything you uploaded.")
    if not st.session_state.all_text:
        st.info("Upload and process documents to enable automated summarization.")
    else:
        summary_style = st.selectbox(
            "Select Summary Format:",
            ["Key Bullet Points", "Executive Overview (Brief)", "In-Depth Analytical Breakdown"]
        )
        if st.button("Generate Summary", type="primary"):
            if not allow_request(st.session_state):
                st.warning(RATE_LIMIT_REPLY)
                return
            with st.spinner("Synthesizing document contents..."):
                text = st.session_state.all_text
                truncated = len(text) > config.SUMMARY_CHAR_LIMIT
                prompt = build_summary_prompt(summary_style, text[:config.SUMMARY_CHAR_LIMIT], truncated)
                # Kept in state so the summary survives other interactions (e.g. chatting)
                st.session_state.summary_output = ask_gemini(prompt)
        if st.session_state.get("summary_output"):
            st.markdown(st.session_state.summary_output)
