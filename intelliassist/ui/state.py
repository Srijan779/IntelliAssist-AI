"""Session state initialisation."""
import streamlit as st

DEFAULTS = {
    "vector_db": None,
    "all_text": "",
    "chat_history": [],
    "file_names": [],
    "total_chunks": 0,
}


def init_session_state():
    for key, default in DEFAULTS.items():
        if key not in st.session_state:
            # copy mutable defaults so sessions never share a list
            st.session_state[key] = list(default) if isinstance(default, list) else default
