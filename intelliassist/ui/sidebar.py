"""Sidebar: ingestion controls, library status, reset."""
from html import escape

import streamlit as st


def _library_html():
    """One HTML block for the whole status area (a single element keeps the layout stable)."""
    if st.session_state.get("vector_db") is None:
        return '<div class="status"><span class="dot off"></span>No documents indexed</div>'

    files = st.session_state.get("file_names", [])
    words = len(st.session_state.all_text.split())
    rows = "".join(f'<div class="file-row">📄 {escape(name)}</div>' for name in files)
    return f"""
        <div class="status"><span class="dot"></span>Ready to answer</div>
        <div class="stat-grid">
            <div class="stat"><b>{len(files)}</b><span>Files</span></div>
            <div class="stat"><b>{st.session_state.get('total_chunks', 0)}</b><span>Chunks</span></div>
            <div class="stat"><b>{words:,}</b><span>Words</span></div>
        </div>
        {rows}
    """


def render_sidebar():
    """Render the sidebar. Returns (uploaded_files, process_btn)."""
    with st.sidebar:
        st.markdown("### 📂 Your documents")
        uploaded_files = st.file_uploader(
            "Upload PDF, DOCX or TXT",
            type=["pdf", "txt", "docx"],
            accept_multiple_files=True,
            label_visibility="collapsed",
            key=st.session_state.uploader_key,
        )
        process_btn = st.button("Re-index documents", type="primary", use_container_width=True)
        st.caption("Files are indexed automatically when you add them.")

        st.divider()
        st.markdown("### Library")
        st.markdown(_library_html(), unsafe_allow_html=True)

        st.divider()
        if st.button("🗑️ New chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

    return uploaded_files, process_btn
