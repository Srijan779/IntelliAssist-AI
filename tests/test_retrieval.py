from intelliassist.retrieval import KeywordIndex, content_terms, reciprocal_rank_fusion, tokenize


def test_stemming_matches_plural_and_tense():
    assert tokenize("classes class attended attend students") == ["class", "class", "attend", "attend", "student"]


def test_content_terms_drop_stopwords():
    assert content_terms("How many students attended less than 10 classes?") == ["student", "attend", "class"]


def test_bm25_finds_rare_name():
    chunks = ["Aastika Sharma 22IBO001 biotechnology", "Abrar Arshid 23BME003 mechanical", "general rules"]
    index = KeywordIndex(chunks)
    assert index.search(content_terms("what is Abrar's entry number"), 3)[0] == 1


def test_keyword_coverage_flags_off_topic():
    index = KeywordIndex(["students attendance classes held attended percentage course coordinator"])
    assert index.coverage(content_terms("students who attended fewer classes")) == 1.0
    assert index.coverage(content_terms("who won the football world cup")) == 0.0


def test_rrf_merges_rankings():
    assert reciprocal_rank_fusion([[1, 2, 3], [2, 4]])[0] == 2
