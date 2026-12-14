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
        st.caption("Files are indexed automatically when you add them; use the button to re-index.")

        st.divider()

        # Feature: Session statistics & quick reset
        st.subheader("📊 Session Telemetry")
        # One fixed container, so the sidebar has the same number of elements on every run
        with st.container():
            if st.session_state.get("vector_db") is not None:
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
