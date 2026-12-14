"""Session state: defaults, reset, and restoring the index after a browser reload."""
import uuid

import streamlit as st

from intelliassist import session_store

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
URL_PARAM = "s"


def init_session_state():
    for key, default in DEFAULTS.items():
        if key not in st.session_state:
            # copy mutable defaults so sessions never share a list
            st.session_state[key] = list(default) if isinstance(default, list) else default
    # A fresh uploader id per session. After a server restart or reload the browser can keep
    # showing a file the new session never received; a new id makes Streamlit show an empty
    # uploader instead, so what you see always matches what the app actually has.
    if "uploader_key" not in st.session_state:
        st.session_state.uploader_key = f"uploader_{uuid.uuid4().hex[:8]}"


def clear_index():
    """Forget the indexed documents (chat history is kept)."""
    for key in INDEX_KEYS:
        default = DEFAULTS[key]
        st.session_state[key] = list(default) if isinstance(default, list) else default
    st.session_state.indexed_signature = None
    session_store.discard(st.query_params.get(URL_PARAM))
    if URL_PARAM in st.query_params:
        del st.query_params[URL_PARAM]


def save_index():
    """Remember the current index under an id kept in the URL, so a reload can restore it."""
    session_id = st.query_params.get(URL_PARAM) or session_store.new_id()
    session_store.save(session_id, {key: st.session_state[key] for key in INDEX_KEYS})
    st.query_params[URL_PARAM] = session_id


def restore_index() -> bool:
    """After a reload: bring back the saved index named in the URL. True if restored."""
    if st.session_state.vector_db is not None:
        return False
    payload = session_store.load(st.query_params.get(URL_PARAM))
    if not payload:
        return False
    for key in INDEX_KEYS:
        st.session_state[key] = payload[key]
    st.session_state.indexed_signature = None  # restored: there are no uploaded files to compare with
    return True
