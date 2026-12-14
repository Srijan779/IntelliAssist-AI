"""Handles the 'Process & Index Documents' action."""
import streamlit as st

from intelliassist.guardrails import logger, validate_files
from intelliassist.vector_store import build_index


def process_documents(uploaded_files):
    if not uploaded_files:
        st.warning("Please upload at least one document before processing.")
        return

    problems = validate_files(uploaded_files)
    if problems:
        for problem in problems:
            st.error(problem)
        return

    with st.spinner("Extracting text, computing embeddings, and building FAISS index..."):
        try:
            combined_text, file_names, chunks, vector_db = build_index(uploaded_files)
        except ValueError as e:
            st.error(str(e))
            return
        except Exception:
            logger.exception("Document processing failed")
            st.error("Couldn't process these files. They may be corrupted or password-protected.")
            return

        st.session_state.all_text = combined_text
        st.session_state.file_names = file_names
        st.session_state.total_chunks = len(chunks)
        st.session_state.vector_db = vector_db

        st.success(f"Indexed {len(uploaded_files)} file(s) into {len(chunks)} searchable chunks!")
