"""Guardrails: input validation, relevance gating, rate limiting, error sanitising.

Pure functions (no Streamlit imports) so they are easy to unit test. The rate
limiter takes any mutable mapping, e.g. ``st.session_state``.
"""
import logging
import re

from intelliassist import config

logger = logging.getLogger("intelliassist")

NOT_FOUND_REPLY = (
    "🔎 I couldn't find anything in your documents that relates to that question, "
    "so I won't guess. Try asking about something specific from the documents. "
    "For a general overview, use the **Smart Summarizer** tab."
)
RATE_LIMIT_REPLY = (
    f"⏳ You've reached the limit of {config.MAX_REQUESTS_PER_SESSION} AI requests "
    "for this session. Please refresh the page to start a new session."
)


# ---------- input validation ----------
def validate_files(files) -> list[str]:
    """Return a list of human-readable problems (empty list = OK)."""
    problems = []
    if len(files) > config.MAX_FILES:
        problems.append(f"Too many files ({len(files)}). Maximum is {config.MAX_FILES}.")
    total = 0
    for f in files:
        size = getattr(f, "size", 0) or 0
        total += size
        if size > config.MAX_FILE_MB * 1024 * 1024:
            problems.append(
                f"'{f.name}' is {size / 1024 / 1024:.1f} MB (max {config.MAX_FILE_MB} MB per file)."
            )
    if total > config.MAX_TOTAL_MB * 1024 * 1024:
        problems.append(
            f"Total upload is {total / 1024 / 1024:.1f} MB (max {config.MAX_TOTAL_MB} MB)."
        )
    return problems


def validate_question(question: str) -> str | None:
    """Return an error message, or None if the question is acceptable."""
    if not question or not question.strip():
        return "⚠️ Please enter a question."
    if len(question) > config.MAX_QUESTION_CHARS:
        return (
            f"⚠️ Question is too long ({len(question)} characters). "
            f"Please keep it under {config.MAX_QUESTION_CHARS}."
        )
    return None


# ---------- relevance gating ----------
# Vague "about the document as a whole" questions score poorly against any single
# chunk, so they bypass the distance cutoff (the document itself is the subject).
_OVERVIEW_RE = re.compile(
    r"\b(explain|summari[sz]e|summary|overview|brief|tl;?dr|gist|describe|"
    r"what is (this|it)|what('s| is) (this|the) (document|doc|file|pdf|text)|"
    r"tell me (about|more)|main points?|key points?)\b",
    re.IGNORECASE,
)


def is_overview_question(question: str) -> bool:
    return bool(_OVERVIEW_RE.search(question))


# Questions that need EVERY row/section (counting, totals, listing, comparing),
# which top-k retrieval cannot answer because it only sees a few chunks.
_AGGREGATE_RE = re.compile(
    r"\b(how many|number of \w+s|total|count|sum|average|"
    r"list (all|every|the)|all (the )?\w+|every|each|"
    r"highest|lowest|maximum|minimum|most|least|more than|less than|fewer than|"
    r"greater than|at least|at most|duplicates?|unique|distinct)\b",
    re.IGNORECASE,
)


def is_aggregate_question(question: str) -> bool:
    return bool(_AGGREGATE_RE.search(question))


# ---------- exact-match lookups ----------
# Dense embeddings are weak at exact codes (roll/entry numbers, IDs, invoice numbers),
# so tokens that contain a digit are also searched for literally in the chunks.
_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9/_.\-]*\d[A-Za-z0-9/_.\-]*|\d[A-Za-z0-9/_.\-]*")


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def extract_identifiers(question: str) -> list[str]:
    """Digit-containing tokens (entry numbers, IDs, dates) found in the question."""
    found = []
    for tok in _ID_RE.findall(question):
        norm = _normalize(tok)
        if len(norm) >= 3 and norm not in found:
            found.append(norm)
    return found


def chunks_containing(identifiers: list[str], chunks: list[str], limit: int = 4) -> list[str]:
    """Chunks that literally contain any identifier (ignoring case, spaces, punctuation)."""
    hits = []
    for chunk in chunks:
        norm = _normalize(chunk)
        if any(i in norm for i in identifiers):
            hits.append(chunk)
            if len(hits) >= limit:
                break
    return hits


# ---------- rate limiting ----------
def allow_request(state) -> bool:
    """Count one AI request against the session budget. False if exhausted."""
    used = state.get("llm_requests_used", 0)
    if used >= config.MAX_REQUESTS_PER_SESSION:
        return False
    state["llm_requests_used"] = used + 1
    return True


# ---------- error sanitising ----------
def friendly_error(exc: Exception) -> str:
    """Log the raw error server-side; return a safe message for users."""
    logger.warning("Gemini request failed: %s", exc)
    text = str(exc)
    if "429" in text or "quota" in text.lower():
        return "⚠️ The AI service is rate-limited or out of quota right now. Please try again shortly."
    if "504" in text or "deadline" in text.lower() or "timed out" in text.lower():
        return "⚠️ The AI service took too long to respond. Please try again."
    if "API key" in text or "403" in text or "401" in text:
        return "⚠️ The AI service rejected the API credentials. Check the server configuration."
    return "⚠️ The AI service is temporarily unavailable. Please try again."
