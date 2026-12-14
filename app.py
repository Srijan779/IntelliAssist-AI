"""Streamlit entrypoint: `streamlit run app.py`."""
import streamlit as st

from intelliassist.ui.chat_tab import render_chat_tab
from intelliassist.ui.ingestion import process_documents
from intelliassist.ui.sentiment_tab import render_sentiment_tab
from intelliassist.ui.sidebar import render_sidebar
from intelliassist.ui.state import clear_index, init_session_state, restore_index
from intelliassist.ui.styles import setup_page
from intelliassist.ui.summarizer_tab import render_summarizer_tab
from intelliassist.vector_store import file_signature, warm_up

setup_page()
warm_up()
init_session_state()
restored = restore_index()  # reload: bring back the saved index named in the URL
if restored:
    st.session_state.flash_message = "Welcome back! Your documents were restored; no need to upload them again."
uploaded_files, process_btn = render_sidebar()

# Fixed slot for ingestion messages. Keeping the number of top-level elements
# identical on every run stops Streamlit from leaving a faded duplicate of the
# tabs below the new ones.
status_slot = st.container()

# Pipeline Processing: index automatically whenever the set of uploaded files
# changes (also rebuilds the index after an app restart), or on button press.
upload_changed = bool(uploaded_files) and file_signature(uploaded_files) != st.session_state.indexed_signature
if process_btn or upload_changed:
    with status_slot:
        process_documents(uploaded_files)
else:
    if not uploaded_files and st.session_state.indexed_signature is not None:
        # All files were removed: stop answering from documents that are gone
        clear_index()
        st.session_state.flash_message = "Documents removed. Upload new files to continue."
        st.rerun()  # the sidebar was already drawn with the old state; redraw it
    flash = st.session_state.pop("flash_message", None)
    if flash:
        with status_slot:
            st.success(flash)

# Dashboard Tabs
tab1, tab2, tab3 = st.tabs(["💬 Chat", "📝 Summarizer", "📊 Sentiment & Intent"])

with tab1:
    render_chat_tab()
with tab2:
    render_summarizer_tab()
with tab3:
    render_sentiment_tab()
