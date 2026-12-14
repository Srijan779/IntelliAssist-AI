from types import SimpleNamespace

from intelliassist import config
from intelliassist.qa import clean_answer, plan_context, recent_history
from intelliassist.retrieval import KeywordIndex


class FakeVectorDB:
    """Stands in for FAISS: returns every chunk with a fixed distance."""

    def __init__(self, chunks, distance):
        self.chunks, self.distance = chunks, distance

    def similarity_search_with_score(self, query, k):
        return [(SimpleNamespace(page_content=c), self.distance) for c in self.chunks[:k]]


CHUNKS = [
    "[Document: list.pdf | Page 1]\n1 Aastika Sharma 22IBO001 classes held 24 attended 12",
    "[Document: list.pdf | Page 2]\n8 Abrar Arshid 23BME003 classes held 41 attended 11",
]
TEXT = "\n\n".join(CHUNKS)


def _plan(question, history=(), distance=1.9, text=TEXT):
    return plan_context(question, list(history), text, CHUNKS, FakeVectorDB(CHUNKS, distance), KeywordIndex(CHUNKS))


def test_off_topic_question_is_refused():
    assert not _plan("who won the football world cup").relevant


def test_name_lookup_passes_gate_even_if_embeddings_are_far():
    plan = _plan("what is the entry number of Abrar Arshid")
    assert plan.relevant and "Abrar" in plan.sources[0]


def test_small_document_is_sent_whole_for_counting():
    plan = _plan("how many students attended less than 20 classes")
    assert plan.relevant and plan.whole_document and plan.exhaustive and plan.context == TEXT


def test_large_document_uses_retrieval_with_exact_id_first(monkeypatch):
    monkeypatch.setattr(config, "FULL_CONTEXT_CHAR_LIMIT", 10)
    monkeypatch.setattr(config, "AGGREGATE_FULL_CONTEXT_CHAR_LIMIT", 10)
    plan = _plan("who has entry number 23BME003")
    assert plan.relevant and not plan.whole_document
    assert "23BME003" in plan.sources[0]


def test_follow_up_uses_conversation():
    history = [
        {"role": "user", "content": "list students who attended less than 20 classes"},
        {"role": "assistant", "content": "Aastika Sharma, Abrar Arshid"},
    ]
    assert _plan("count them once each", history).relevant


def test_recent_history_skips_current_question_and_guard_replies():
    chat = [
        {"role": "user", "content": "q1"},
        {"role": "assistant", "content": "⚠️ No documents are indexed yet."},
        {"role": "user", "content": "q2"},
        {"role": "assistant", "content": "a2"},
        {"role": "user", "content": "current"},
    ]
    assert [m["content"] for m in recent_history(chat)] == ["q1", "q2", "a2"]


def test_not_found_answer_loses_misleading_citation():
    raw = "I could not find this in the documents.\n\nSource: list.pdf, page 4"
    assert clean_answer(raw) == "I could not find this in the documents."
    assert clean_answer("Abrar Arshid.\nSource: list.pdf, page 2").endswith("page 2")


def test_small_talk_and_non_latin_questions():
    from intelliassist.qa import is_small_talk

    assert is_small_talk("hi") and is_small_talk("Thank you!")
    assert not is_small_talk("hi, who has entry number 23BME003?")
    assert _plan("इस सूची में कितने छात्र हैं?").relevant
