"""Tab 1: Explainable RAG chatbot.

Layout is identical on every run: [welcome] -> history -> [pending answer] -> input -> export.
Every slot exists on every run (the welcome slot is an st.empty), and a submitted
question is stored as pending followed by a rerun, so Streamlit never shows a stale,
faded copy of the previous layout while the LLM works.
"""
import re
import time
from html import escape

import streamlit as st

from intelliassist.guardrails import (
    NOT_FOUND_REPLY,
    RATE_LIMIT_REPLY,
    allow_request,
    validate_question,
)
from intelliassist.llm import ask_gemini
from intelliassist.prompts import build_rag_prompt
from intelliassist.qa import (
    SMALL_TALK_REPLY,
    answer_from_tables,
    clean_answer,
    format_history,
    is_not_found,
    is_small_talk,
    plan_context,
    recent_history,
)

USER_AVATAR = ":material/person:"
BOT_AVATAR = ":material/auto_awesome:"
NO_INDEX_REPLY = (
    "⚠️ No documents are indexed yet. Upload files in the sidebar. "
    "If your files are already listed there, the app was restarted: remove them and add them again."
)
_LABEL_RE = re.compile(r"\[Document: (.+?)(?: \| Page (\d+))?\]")


# ---------- rendering helpers ----------
def _source_pills(sources):
    """'📄 file.pdf · p.3' pills for the documents/pages the answer drew on."""
    seen, pills = set(), []
    for passage in sources:
        match = _LABEL_RE.match(passage)
        if not match:
            continue
        doc, page = match.groups()
        label = f"📄 {escape(doc)}" + (f" · p.{page}" if page else "")
        if label not in seen:
            seen.add(label)
            pills.append(f'<span class="src-pill">{label}</span>')
    return "".join(pills)


def _render_sources(sources, whole_document):
    pills = _source_pills(sources)
    if pills:
        st.markdown(pills, unsafe_allow_html=True)
    title = "View supporting passages" + (" (whole document was read)" if whole_document else "")
    with st.expander(title):
        for idx, chunk in enumerate(sources, 1):
            st.markdown(f"**Passage {idx}**")
            st.code(chunk, language="text")


def _render_meta(msg):
    parts = [f"⚡ {msg['latency']}s"]
    if msg.get("mode") == "table":
        parts.append("exact table calculation")
    elif msg.get("whole_document"):
        parts.append("read the whole document")
    st.markdown(f"<div class='meta'>{' · '.join(parts)}</div>", unsafe_allow_html=True)


def _suggestions():
    has_tables = bool(st.session_state.get("tables"))
    return [
        "Summarize this document",
        "What are the key points?",
        "How many records are listed?" if has_tables else "List the main topics",
        "Show me the first 5 rows" if has_tables else "Which names are mentioned?",
    ]


def _ask(question):
    st.session_state.chat_history.append({"role": "user", "content": question})
    st.session_state.pending_question = question
    st.rerun()


def _render_welcome(slot):
    """Empty-state: onboarding when nothing is indexed, suggestion chips when ready."""
    with slot.container():
        if st.session_state.get("vector_db") is None:
            st.markdown(
                """
                <div class="hero">
                    <h3>Chat with your documents</h3>
                    <p>Upload PDF, Word or text files and get answers with sources.</p>
                    <div class="steps">
                        <div class="step"><b>1</b>Upload files in the sidebar</div>
                        <div class="step"><b>2</b>They are indexed automatically</div>
                        <div class="step"><b>3</b>Ask anything and check the sources</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            return
        names = ", ".join(st.session_state.file_names[:3]) + ("…" if len(st.session_state.file_names) > 3 else "")
        st.markdown(
            f"<div class='hero'><h3>Ask about your documents</h3><p>{escape(names)}</p></div>",
            unsafe_allow_html=True,
        )
        st.markdown("<div class='try-label'>Try asking</div>", unsafe_allow_html=True)
        cols = st.columns(2)
        for i, text in enumerate(_suggestions()):
            if cols[i % 2].button(text, key=f"suggest_{i}", use_container_width=True):
                _ask(text)


# ---------- answering ----------
def _answer_pending_question(user_question):
    """Generate the assistant reply for a question already shown in the history."""
    if st.session_state.vector_db is None:
        guard_reply = NO_INDEX_REPLY
    else:
        guard_reply = validate_question(user_question)

    if guard_reply is None and is_small_talk(user_question):
        guard_reply = SMALL_TALK_REPLY

    if guard_reply is not None:
        st.session_state.chat_history.append({"role": "assistant", "content": guard_reply})
        return

    with st.chat_message("assistant", avatar=BOT_AVATAR):
        with st.spinner("Searching your documents and writing an answer..."):
            start_time = time.time()
            history = recent_history(st.session_state.chat_history)
            plan = plan_context(
                user_question,
                history,
                st.session_state.all_text,
                st.session_state.chunks,
                st.session_state.vector_db,
                st.session_state.keyword_index,
            )
            sources, mode = [], "text"
            if not plan.relevant:
                # Nothing in the documents relates to this: don't call the LLM, don't guess
                bot_answer = NOT_FOUND_REPLY
            elif not allow_request(st.session_state):
                bot_answer = RATE_LIMIT_REPLY
            else:
                history_text = format_history(history)
                bot_answer = None
                if plan.exhaustive:
                    # Counting / totals over tables: computed exactly by code
                    bot_answer = answer_from_tables(
                        user_question, history_text, st.session_state.tables, ask_gemini
                    )
                    if bot_answer is not None:
                        mode = "table"
                if bot_answer is None:
                    prompt = build_rag_prompt(
                        plan.context,
                        user_question,
                        history=history_text,
                        whole_document=plan.whole_document,
                        exhaustive=plan.exhaustive,
                    )
                    bot_answer = clean_answer(ask_gemini(prompt))
                    if not is_not_found(bot_answer) and not bot_answer.startswith("⚠️"):
                        sources = plan.sources
            elapsed_time = round(time.time() - start_time, 2)

    # Save to state; the history loop renders it (answer, meta, sources) on rerun
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": bot_answer,
        "latency": elapsed_time,
        "sources": sources,
        "whole_document": plan.whole_document,
        "mode": mode,
    })


def render_chat_tab():
    welcome = st.empty()  # always present, so the layout never changes shape between runs
    if not st.session_state.chat_history and not st.session_state.get("pending_question"):
        _render_welcome(welcome)

    # Render previous conversation (includes the just-submitted question)
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"], avatar=USER_AVATAR if msg["role"] == "user" else BOT_AVATAR):
            st.markdown(msg["content"])
            if "latency" in msg:
                _render_meta(msg)
            if msg.get("sources"):
                _render_sources(msg["sources"], msg.get("whole_document", False))

    # Reserve the spot where a pending answer will appear. Every widget below is
    # drawn BEFORE the slow LLM call, so Streamlit has no stale (faded) leftovers
    # from the previous run to show while it waits.
    answer_slot = st.container()

    user_question = st.chat_input("Ask anything about your documents...")
    if user_question:
        _ask(user_question)

    # Export conversation
    if st.session_state.chat_history:
        chat_export_text = ""
        for m in st.session_state.chat_history:
            chat_export_text += f"{m['role'].upper()}:\n{m['content']}\n\n" + ("-" * 40) + "\n\n"
        st.download_button(
            label="📥 Export chat transcript",
            data=chat_export_text,
            file_name="intelliassist_chat_transcript.txt",
            mime="text/plain",
        )

    # Answer a question submitted on the previous run, then redraw cleanly
    pending = st.session_state.pop("pending_question", None)
    if pending:
        with answer_slot:
            _answer_pending_question(pending)
        st.rerun()
