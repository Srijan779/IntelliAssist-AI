"""Question answering: decide what the model sees, and tidy what it returns.

No Streamlit imports, so the whole decision logic is unit-testable.

Strategy (in order):
1. Relevance gate: refuse questions that have nothing to do with the documents,
   using three signals (exact ID match, semantic distance, keyword coverage).
2. Small documents (or counting questions on medium ones) are sent WHOLE, so
   counts, lists, comparisons and lookups never miss a row.
3. Large documents use hybrid retrieval: exact-ID hits first, then semantic and
   BM25 keyword rankings merged with reciprocal rank fusion.
4. Recent conversation is included so follow-up questions make sense.
"""
import re
from dataclasses import dataclass, field

from intelliassist import config
from intelliassist.guardrails import (
    chunks_containing,
    extract_identifiers,
    is_aggregate_question,
    is_overview_question,
)
from intelliassist.retrieval import content_terms, reciprocal_rank_fusion

NOT_FOUND_ANSWER = "I could not find this in the documents."
SMALL_TALK_REPLY = (
    "Hi! 👋 Ask me anything about your uploaded documents: facts, names, numbers, "
    "counts, comparisons or a summary."
)
_SMALL_TALK_RE = re.compile(
    r"^\s*(hi+|hello+|hey+|hii+|yo|good (morning|afternoon|evening)|thanks?( you)?|thank u|thx|"
    r"ok(ay)?|cool|great|nice|bye|goodbye|who are you|what can you do)\s*[!.?]*\s*$",
    re.IGNORECASE,
)
_NON_LATIN_RE = re.compile(r"[^\x00-ɏ\s\d\W]")
_GUARD_PREFIXES = ("⚠️", "🔎", "⏳")
_FOLLOW_UP_RE = re.compile(
    r"\b(he|she|him|her|his|hers|they|them|their|it|its|this|that|these|those|"
    r"above|previous|earlier|again|same|also|instead|then|now|why|which one|"
    r"the first|the second|the last|more detail|elaborate)\b",
    re.IGNORECASE,
)


@dataclass
class ContextPlan:
    relevant: bool
    context: str = ""
    sources: list = field(default_factory=list)
    whole_document: bool = False
    exhaustive: bool = False


# ---------- conversation memory ----------
def recent_history(chat_history: list[dict], turns: int = config.HISTORY_TURNS) -> list[dict]:
    """Last few messages before the current question, without guard/error replies."""
    msgs = list(chat_history)
    if msgs and msgs[-1]["role"] == "user":
        msgs = msgs[:-1]  # the question being answered now
    msgs = [m for m in msgs if not (m["role"] == "assistant" and m["content"].startswith(_GUARD_PREFIXES))]
    return msgs[-turns * 2:]


def format_history(history: list[dict]) -> str:
    limit = config.HISTORY_CHARS_PER_MESSAGE
    lines = []
    for m in history:
        content = m["content"]
        if len(content) > limit:
            content = content[:limit] + " ..."
        lines.append(f"{'User' if m['role'] == 'user' else 'Assistant'}: {content}")
    return "\n".join(lines)


def is_follow_up(question: str, history: list[dict]) -> bool:
    if not any(m["role"] == "user" for m in history):
        return False
    return bool(_FOLLOW_UP_RE.search(question)) or len(content_terms(question)) <= 2


# ---------- context planning ----------
def is_small_talk(question: str) -> bool:
    return bool(_SMALL_TALK_RE.match(question))


def plan_context(question, history, all_text, chunks, vector_db, keyword_index) -> ContextPlan:
    aggregate = is_aggregate_question(question)
    follow_up = is_follow_up(question, history)

    # For follow-ups, search with the previous question too ("count them once" -> "students...")
    query = question
    if follow_up:
        previous = next(m["content"] for m in reversed(history) if m["role"] == "user")
        query = f"{previous} {question}"

    text_to_idx = {}
    for i, chunk in enumerate(chunks):
        text_to_idx.setdefault(chunk, i)

    # 1. Exact identifier hits (entry numbers, invoice numbers...)
    ids = extract_identifiers(query)
    exact = [text_to_idx[c] for c in chunks_containing(ids, chunks, limit=10)] if ids else []

    # 2. Semantic ranking
    k = min(config.CANDIDATE_K, len(chunks))
    scored = vector_db.similarity_search_with_score(query, k=k) if k else []
    dense = [text_to_idx[d.page_content] for d, _ in scored if d.page_content in text_to_idx]
    dense_close = any(score <= config.MAX_RELEVANCE_DISTANCE for _, score in scored)

    # 3. Keyword ranking
    keyword = keyword_index.search(content_terms(query), config.CANDIDATE_K)
    coverage = keyword_index.coverage(content_terms(question))

    relevant = bool(
        exact
        or dense_close
        or coverage >= config.MIN_KEYWORD_COVERAGE
        or is_overview_question(question)
        or follow_up
        # Hindi, Urdu, etc.: the English keyword/embedding signals don't apply,
        # so let the model decide (it is told to say "not found" rather than guess)
        or bool(_NON_LATIN_RE.search(question))
    )
    if not relevant:
        return ContextPlan(relevant=False)

    ranked = exact + [i for i in reciprocal_rank_fusion([dense, keyword]) if i not in exact]
    if not ranked:
        ranked = list(range(min(len(chunks), config.RETRIEVAL_K)))
    sources = [chunks[i] for i in ranked[: config.SOURCES_SHOWN]]

    size = len(all_text)
    if size <= config.FULL_CONTEXT_CHAR_LIMIT or (aggregate and size <= config.AGGREGATE_FULL_CONTEXT_CHAR_LIMIT):
        return ContextPlan(True, all_text, sources, whole_document=True, exhaustive=aggregate)

    top_k = config.AGGREGATE_RETRIEVAL_K if aggregate else config.RETRIEVAL_K
    selected = sorted(ranked[:top_k])  # document order keeps tables and lists readable
    context = "\n\n---\n\n".join(chunks[i] for i in selected)
    return ContextPlan(True, context, sources, whole_document=False, exhaustive=aggregate)


# ---------- exact table answers ----------
def answer_from_tables(question: str, history_text: str, tables: list, ask) -> str | None:
    """Counting / totals over tables, computed by code. ``ask`` is the LLM call.

    Returns a formatted answer, or None when the question doesn't fit the tables
    (the caller then falls back to the normal text answer).
    """
    from intelliassist.tables import build_query_prompt, format_result, parse_query, run_query

    if not tables:
        return None
    query = parse_query(ask(build_query_prompt(question, history_text, tables)))
    if query is None:
        return None
    result = run_query(query, tables)
    return format_result(result) if result else None


# ---------- answer clean-up ----------
def is_not_found(answer: str) -> bool:
    return answer.strip().lower().startswith("i could not find")


def clean_answer(answer: str) -> str:
    """A 'not found' answer must not carry a misleading citation line."""
    if is_not_found(answer) and len(answer) < 400:
        kept = [ln for ln in answer.strip().splitlines() if not ln.strip().lower().lstrip("*_ ").startswith("source")]
        return "\n".join(kept).strip() or NOT_FOUND_ANSWER
    return answer
