"""Sidebar: ingestion controls, telemetry, reset."""
import streamlit as st


def render_sidebar():
    """Render the sidebar. Returns (uploaded_files, process_btn)."""
    with st.sidebar:
        st.header("📂 Document Ingestion")
        uploaded_files = st.file_uploader(
            "Upload PDF, TXT, or DOCX",
            type=["pdf", "txt", "docx"],
            accept_multiple_files=True
        )
        process_btn = st.button("🚀 Process & Index Documents", type="primary")

        st.divider()

        # Feature: Session statistics & quick reset
        st.subheader("📊 Session Telemetry")
        if "vector_db" in st.session_state and st.session_state.vector_db is not None:
            st.success("Index Status: **Active**")
            st.write(f"📁 Documents: **{len(st.session_state.get('file_names', []))}**")
            st.write(f"🧩 Total Chunks: **{st.session_state.get('total_chunks', 0)}**")
            st.write(f"📝 Total Words: **{len(st.session_state.all_text.split()):,}**")
        else:
            st.info("No active vector index.")

        if st.button("🗑️ Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()

    return uploaded_files, process_btn
