"""Page setup and custom CSS."""
import streamlit as st

from intelliassist import config

CSS = """
<style>
    .metric-box {
        background-color: #1E232F;
        border-radius: 8px;
        padding: 10px 16px;
        margin-bottom: 12px;
        border: 1px solid #30363D;
    }
    .badge-latency {
        font-size: 0.8rem;
        color: #8B949E;
        margin-top: 4px;
    }
</style>
"""


def setup_page():
    st.set_page_config(page_title=config.PAGE_TITLE, page_icon=config.PAGE_ICON, layout="wide")
    # Custom UI styling for professional look
    st.markdown(CSS, unsafe_allow_html=True)
    st.title(config.APP_TITLE)
    st.caption(config.APP_CAPTION)
