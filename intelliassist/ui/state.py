"""Session state initialisation."""
import streamlit as st

DEFAULTS = {
    "vector_db": None,
    "keyword_index": None,
    "chunks": [],
    "tables": [],
    "all_text": "",
    "chat_history": [],
    "file_names": [],
    "total_chunks": 0,
    "indexed_signature": None,
}

INDEX_KEYS = ("vector_db", "keyword_index", "chunks", "tables", "all_text", "file_names", "total_chunks")


def init_session_state():
    for key, default in DEFAULTS.items():
        if key not in st.session_state:
            # copy mutable defaults so sessions never share a list
            st.session_state[key] = list(default) if isinstance(default, list) else default


def clear_index():
    """Forget the indexed documents (chat history is kept)."""
    for key in INDEX_KEYS:
        default = DEFAULTS[key]
        st.session_state[key] = list(default) if isinstance(default, list) else default
    st.session_state.indexed_signature = None
