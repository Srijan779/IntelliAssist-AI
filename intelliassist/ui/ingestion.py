"""Indexes the uploaded documents (automatically when the upload changes, or on button press)."""
import streamlit as st

from intelliassist.guardrails import logger, validate_files
from intelliassist.ui.state import save_index
from intelliassist.vector_store import build_index, file_signature


def process_documents(uploaded_files):
    if not uploaded_files:
        if st.session_state.vector_db is not None:
            st.info("Your documents are already loaded. Upload files again only if you want to replace them.")
        else:
            st.warning("No file is attached right now. If the app was restarted, please upload your document again.")
        return

    # Remember this upload set even if it fails, so a bad file is not retried on every rerun
    st.session_state.indexed_signature = file_signature(uploaded_files)

    problems = validate_files(uploaded_files)
    if problems:
        for problem in problems:
            st.error(problem)
        return

    with st.spinner("Reading your documents and building the search index..."):
        try:
            combined_text, file_names, chunks, vector_db, keyword_index, tables, warnings = build_index(uploaded_files)
        except ValueError as e:
            st.error(str(e))
            return
        except Exception:
            logger.exception("Document processing failed")
            st.error("Couldn't process these files. They may be corrupted or password-protected.")
            return

    st.session_state.all_text = combined_text
    st.session_state.file_names = file_names
    st.session_state.chunks = chunks
    st.session_state.total_chunks = len(chunks)
    st.session_state.vector_db = vector_db
    st.session_state.keyword_index = keyword_index
    st.session_state.tables = tables
    save_index()  # lets a browser reload restore this index without re-uploading

    message = f"Indexed {len(file_names)} file(s) into {len(chunks)} searchable chunks!"
    if warnings:
        message += "\n\n" + "\n\n".join(f"⚠️ {w}" for w in warnings)
    st.session_state.flash_message = message

    # Rerun so the sidebar telemetry reflects the new index straight away
    st.rerun()
