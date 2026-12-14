"""Keyword search (BM25) and rank fusion. Pure Python, no Streamlit.

Semantic (embedding) search is good at meaning but weak at exact words: names,
codes, rare terms. BM25 is the opposite. Using both and merging the rankings
(reciprocal rank fusion) finds the right chunk far more often than either alone.
"""
import math
import re
from collections import Counter

STOPWORDS = frozenset("""
a an the and or but if of to in on at by for with from as is are was were be been being
it its this that these those there here what which who whom whose when where why how
do does did done can could should would will shall may might must i me my we our you your
he him his she her they them their about into over under than then so such not no nor
only also just very any some all each every more most less few many much other another
same own both either neither tell give show find list please explain describe say says
said get got make made know let one ones thing things anyone someone anything something
document documents doc pdf file files text page pages
fewer greater larger smaller higher lower highest lowest least maximum minimum top bottom
total count number numbers average sum first last again consider duplicate duplicates
single once twice unique distinct both whether
""".split())

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def _stem(token: str) -> str:
    """Tiny suffix stripper so 'classes' matches 'class' and 'attended' matches 'attend'."""
    if len(token) <= 3 or token.isdigit():
        return token
    if token.endswith("ies") and len(token) > 4:
        return token[:-3] + "y"
    if token.endswith("sses"):
        return token[:-2]
    if token.endswith(("ss", "us", "is")):
        return token
    if token.endswith("s"):
        token = token[:-1]
    for suffix in ("ing", "ed"):
        if token.endswith(suffix) and len(token) > len(suffix) + 3:
            return token[: -len(suffix)]
    return token


def tokenize(text: str) -> list[str]:
    return [_stem(t) for t in _TOKEN_RE.findall(text.lower())]


def content_terms(text: str) -> list[str]:
    """Meaningful, de-duplicated terms of a question (stopwords and short words dropped)."""
    raw = [t for t in _TOKEN_RE.findall(text.lower()) if len(t) >= 3 and t not in STOPWORDS]
    return list(dict.fromkeys(_stem(t) for t in raw))


class KeywordIndex:
    """BM25 over the chunks, plus the vocabulary of the whole collection."""

    def __init__(self, chunks: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tfs = [Counter(tokenize(c)) for c in chunks]
        self.lengths = [sum(tf.values()) for tf in self.tfs]
        self.avg_len = (sum(self.lengths) / len(self.lengths)) if self.lengths else 0.0
        self.df = Counter()
        for tf in self.tfs:
            self.df.update(tf.keys())
        self.n = len(chunks)

    @property
    def vocabulary(self):
        return self.df.keys()

    def coverage(self, terms: list[str]) -> float:
        """Share of the terms that appear anywhere in the documents (0..1)."""
        if not terms:
            return 0.0
        return sum(1 for t in terms if t in self.df) / len(terms)

    def search(self, terms: list[str], k: int) -> list[int]:
        """Indices of the best-matching chunks (only chunks with a positive score)."""
        if not terms or not self.n:
            return []
        scores = []
        for i, tf in enumerate(self.tfs):
            score = 0.0
            for t in terms:
                f = tf.get(t)
                if not f:
                    continue
                idf = math.log(1 + (self.n - self.df[t] + 0.5) / (self.df[t] + 0.5))
                norm = f + self.k1 * (1 - self.b + self.b * self.lengths[i] / (self.avg_len or 1))
                score += idf * f * (self.k1 + 1) / norm
            if score > 0:
                scores.append((score, i))
        scores.sort(reverse=True)
        return [i for _, i in scores[:k]]


def reciprocal_rank_fusion(rankings: list[list[int]], k: int = 60) -> list[int]:
    """Merge several ranked lists of chunk indices into one."""
    fused = Counter()
    for ranking in rankings:
        for rank, idx in enumerate(ranking):
            fused[idx] += 1.0 / (k + rank + 1)
    return [idx for idx, _ in fused.most_common()]
