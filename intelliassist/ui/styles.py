"""Page setup, theme CSS and the brand header.

Colours are translucent neutrals plus one indigo accent, so the same CSS looks
right in both Streamlit's light and dark themes.
"""
import base64
import io
from functools import lru_cache
from pathlib import Path

import streamlit as st
from PIL import Image

from intelliassist import config

FAVICON_PATH = Path(__file__).resolve().parents[2] / "assets" / "favicon.png"

CSS = """
<style>
:root {
    --accent: #6366f1;
    --accent-2: #8b5cf6;
    --line: rgba(128, 128, 128, 0.22);
    --soft: rgba(128, 128, 128, 0.08);
    --muted: rgba(128, 128, 128, 0.95);
}

/* ---------- page frame ---------- */
footer, [data-testid="stFooter"] { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 960px; padding-top: 2rem; padding-bottom: 5rem; }

/* ---------- brand header ---------- */
.brand { display: flex; align-items: center; gap: 0.9rem; margin: 0 0 1.1rem 0; }
.brand-logo { width: 46px; height: 46px; border-radius: 14px; box-shadow: 0 6px 18px rgba(99, 102, 241, 0.35); }
.brand-name { font-size: 1.65rem; font-weight: 750; line-height: 1.15; letter-spacing: -0.02em; }
.brand-tag { font-size: 0.92rem; color: var(--muted); margin-top: 2px; }

/* ---------- tabs ---------- */
[data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid var(--line); }
button[data-baseweb="tab"] { border-radius: 10px 10px 0 0; padding: 0.55rem 1rem; font-weight: 550; }
button[data-baseweb="tab"][aria-selected="true"] { color: var(--accent); }
[data-baseweb="tab-highlight"] { background-color: var(--accent) !important; height: 3px; border-radius: 3px; }

/* ---------- chat messages ---------- */
[data-testid="stChatMessage"] { background: transparent; padding: 0.35rem 0; gap: 0.75rem; }
[data-testid="stChatMessageAvatarCustom"] {
    width: 36px; height: 36px; border-radius: 50%;
    background: linear-gradient(135deg, var(--accent), var(--accent-2)) !important;
}
[data-testid="stChatMessageAvatarCustom"] * { color: #fff !important; }
/* user messages are recognised by their aria-label (custom avatars hide the user/assistant test ids) */
[data-testid="stChatMessage"]:has([aria-label="Chat message from user"]) [data-testid="stChatMessageAvatarCustom"] { background: #475569 !important; }

/* assistant: soft card on the left */
[data-testid="stChatMessageContent"] {
    background: var(--soft); border: 1px solid var(--line);
    border-radius: 4px 18px 18px 18px; padding: 0.8rem 1.1rem; max-width: 100%;
}
/* user: gradient bubble on the right */
[data-testid="stChatMessage"]:has([aria-label="Chat message from user"]) { flex-direction: row-reverse; }
[data-testid="stChatMessageContent"][aria-label="Chat message from user"] {
    background: linear-gradient(135deg, var(--accent), var(--accent-2)); border: none; color: #fff;
    border-radius: 18px 4px 18px 18px; max-width: 78%; flex: 0 1 auto !important; width: fit-content !important; margin-left: auto;
}
[data-testid="stChatMessageContent"][aria-label="Chat message from user"] p { color: #fff; }

/* tables inside answers */
[data-testid="stChatMessageContent"] table { display: block; overflow-x: auto; border-collapse: collapse; font-size: 0.85rem; }
[data-testid="stChatMessageContent"] th, [data-testid="stChatMessageContent"] td { padding: 0.35rem 0.7rem; border: 1px solid var(--line); }
[data-testid="stChatMessageContent"] th { background: var(--soft); }

/* meta line, source pills */
.meta { font-size: 0.78rem; color: var(--muted); margin: 0.5rem 0 0.2rem 0; }
.src-pill {
    display: inline-block; padding: 0.15rem 0.65rem; margin: 0.35rem 0.4rem 0 0; font-size: 0.78rem;
    border: 1px solid var(--line); border-radius: 999px; background: var(--soft);
}

/* ---------- input ---------- */
[data-testid="stChatInput"] {
    border-radius: 18px; border: 1px solid var(--line); box-shadow: 0 6px 24px rgba(0, 0, 0, 0.08);
}
[data-testid="stChatInput"]:focus-within { border-color: var(--accent); box-shadow: 0 6px 24px rgba(99, 102, 241, 0.25); }

/* ---------- buttons ---------- */
.stButton > button, .stDownloadButton > button { border-radius: 12px; font-weight: 550; transition: all 0.15s ease; }
.stButton > button[kind="secondary"]:hover, .stDownloadButton > button:hover { border-color: var(--accent); color: var(--accent); }
.stButton > button[kind="primary"] {
    border: none; color: #fff; background: linear-gradient(135deg, var(--accent), var(--accent-2));
    box-shadow: 0 4px 14px rgba(99, 102, 241, 0.35);
}
.stButton > button[kind="primary"]:hover { filter: brightness(1.08); transform: translateY(-1px); color: #fff; }

/* ---------- welcome / empty state ---------- */
.hero {
    text-align: center; padding: 2.2rem 1.5rem 1.4rem 1.5rem; margin: 0.4rem 0 0.8rem 0;
    border: 1px dashed var(--line); border-radius: 22px; background: var(--soft);
}
.hero h3 { margin: 0 0 0.35rem 0; font-size: 1.35rem; }
.hero p { margin: 0; color: var(--muted); }
.steps { display: flex; gap: 0.8rem; justify-content: center; flex-wrap: wrap; margin-top: 1.2rem; }
.step { flex: 1 1 180px; max-width: 230px; padding: 0.8rem; border: 1px solid var(--line); border-radius: 14px; font-size: 0.88rem; }
.step b { display: block; font-size: 1.15rem; color: var(--accent); }
.try-label { font-size: 0.8rem; color: var(--muted); margin: 0.2rem 0 0.4rem 0.2rem; }

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] { border-right: 1px solid var(--line); }
.stat-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.5rem; margin: 0.6rem 0; }
.stat { text-align: center; padding: 0.55rem 0.2rem; border: 1px solid var(--line); border-radius: 12px; background: var(--soft); }
.stat b { display: block; font-size: 1.1rem; }
.stat span { font-size: 0.7rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
.status { display: flex; align-items: center; gap: 0.5rem; font-weight: 600; font-size: 0.92rem; }
.dot { width: 9px; height: 9px; border-radius: 50%; background: #22c55e; box-shadow: 0 0 0 4px rgba(34, 197, 94, 0.2); }
.dot.off { background: #94a3b8; box-shadow: 0 0 0 4px rgba(148, 163, 184, 0.2); }
.file-row { font-size: 0.82rem; padding: 0.3rem 0.6rem; margin-top: 0.3rem; border-radius: 8px; background: var(--soft); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.badge-latency { font-size: 0.8rem; color: var(--muted); margin-top: 4px; }

@media (max-width: 640px) {
    .brand-name { font-size: 1.3rem; }
    [data-testid="stChatMessageContent"][aria-label="Chat message from user"] { max-width: 92%; }
}
</style>
"""


@lru_cache(maxsize=1)
def _favicon():
    """(PIL image for the browser tab, base64 PNG for the header logo); emoji fallback if missing."""
    try:
        icon = Image.open(FAVICON_PATH).convert("RGBA")
        small = io.BytesIO()
        icon.resize((96, 96), Image.LANCZOS).save(small, format="PNG")
        return icon, base64.b64encode(small.getvalue()).decode()
    except OSError:
        return config.PAGE_ICON, None


def setup_page():
    icon, logo_b64 = _favicon()
    st.set_page_config(page_title=config.PAGE_TITLE, page_icon=icon, layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    logo = (
        f'<img class="brand-logo" alt="logo" src="data:image/png;base64,{logo_b64}">'
        if logo_b64
        else f'<div class="brand-logo">{config.PAGE_ICON}</div>'
    )
    st.markdown(
        f"""
        <div class="brand">
            {logo}
            <div>
                <div class="brand-name">{config.APP_NAME}</div>
                <div class="brand-tag">{config.APP_TAGLINE}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
