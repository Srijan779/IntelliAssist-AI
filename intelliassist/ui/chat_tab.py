"""Tab 1: Explainable RAG chatbot.

Layout is identical on every run (history -> [pending answer] -> input -> export).
A submitted question is stored as pending and the script reruns, so Streamlit
never has to show a stale, faded copy of the previous layout while the LLM works.
"""
import time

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

NO_INDEX_REPLY = (
    "⚠️ No documents are indexed yet. Upload files in the sidebar. "
    "If your files are already listed there, the app was restarted: remove them and add them again."
)


def _render_sources(chunks, whole_document):
    title = "🔍 View sources" + (" (the whole document was read; most relevant passages shown)" if whole_document else "")
    with st.expander(title):
        for idx, chunk in enumerate(chunks, 1):
            st.markdown(f"**Passage {idx}:**")
            st.code(chunk, language="text")


def _render_latency(seconds):
    st.markdown(
        f"<p class='badge-latency'>⚡ Response generated in {seconds}s</p>",
        unsafe_allow_html=True,
    )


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

    with st.chat_message("assistant"):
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
            sources = []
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

    # Save to state; the history loop renders it (answer, latency, sources) on rerun
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": bot_answer,
        "latency": elapsed_time,
        "sources": sources,
        "whole_document": plan.whole_document,
    })


def render_chat_tab():
    st.subheader("Grounded Document Q&A")

    # Render previous conversation (includes the just-submitted question)
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "latency" in msg:
                _render_latency(msg["latency"])
            if msg.get("sources"):
                _render_sources(msg["sources"], msg.get("whole_document", False))

    # Reserve the spot where a pending answer will appear. Every widget below is
    # drawn BEFORE the slow LLM call, so Streamlit has no stale (faded) leftovers
    # from the previous run to show while it waits.
    answer_slot = st.container()

    user_question = st.chat_input("Ask any question regarding your documents...")
    if user_question:
        st.session_state.chat_history.append({"role": "user", "content": user_question})
        st.session_state.pending_question = user_question
        st.rerun()

    # Feature: Export Conversation Button
    if st.session_state.chat_history:
        chat_export_text = ""
        for m in st.session_state.chat_history:
            chat_export_text += f"{m['role'].upper()}:\n{m['content']}\n\n" + ("-" * 40) + "\n\n"
        st.download_button(
            label="📥 Export Chat Transcript",
            data=chat_export_text,
            file_name="intelliassist_chat_transcript.txt",
            mime="text/plain"
        )

    # Answer a question submitted on the previous run, then redraw cleanly
    pending = st.session_state.pop("pending_question", None)
    if pending:
        with answer_slot:
            _answer_pending_question(pending)
        st.rerun()
