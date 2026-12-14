"""Streamlit entrypoint: `streamlit run app.py`."""
import streamlit as st

from intelliassist.ui.chat_tab import render_chat_tab
from intelliassist.ui.ingestion import process_documents
from intelliassist.ui.sentiment_tab import render_sentiment_tab
from intelliassist.ui.sidebar import render_sidebar
from intelliassist.ui.state import init_session_state
from intelliassist.ui.styles import setup_page
from intelliassist.ui.summarizer_tab import render_summarizer_tab
from intelliassist.vector_store import warm_up

setup_page()
warm_up()
uploaded_files, process_btn = render_sidebar()
init_session_state()

# Pipeline Processing
if process_btn:
    process_documents(uploaded_files)

# Dashboard Tabs
tab1, tab2, tab3 = st.tabs(["💬 Explainable RAG Chatbot", "📝 Smart Summarizer", "📊 Sentiment & Intent Analysis"])

with tab1:
    render_chat_tab()
with tab2:
    render_summarizer_tab()
with tab3:
    render_sentiment_tab()
