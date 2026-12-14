"""Central configuration: environment variables and tunable constants."""
import os

from dotenv import load_dotenv

# Load environment variables silently
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY", "")

# UI
PAGE_TITLE = "IntelliAssist AI | Smart Document Assistant"
PAGE_ICON = "📑"
APP_TITLE = "📑 IntelliAssist AI: Enterprise Document Intelligence"
APP_CAPTION = (
    "Production-grade RAG pipeline with dense vector search, "
    "explainable source attribution, and NLP insights."
)

# Ingestion / retrieval
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
CANDIDATE_K = 20            # chunks each retriever (semantic + keyword) proposes before fusion
RETRIEVAL_K = 6             # chunks sent to the model when documents are too large to send whole
AGGREGATE_RETRIEVAL_K = 15  # same, for counting / totals / "list all" questions
SOURCES_SHOWN = 3           # passages shown under "View sources"

# Whole-document mode. Retrieval only sees a few chunks, which breaks counting, lists,
# comparisons and lookups that land in the "wrong" chunk. When the documents are small
# enough, the model gets ALL of the text instead (Gemini handles long context easily).
FULL_CONTEXT_CHAR_LIMIT = 60000             # any question
AGGREGATE_FULL_CONTEXT_CHAR_LIMIT = 200000  # counting / totals / list questions

# Conversation memory, so follow-ups like "now count them once each" work
HISTORY_TURNS = 3
HISTORY_CHARS_PER_MESSAGE = 1500

# Guardrails
MAX_FILES = 10
MAX_FILE_MB = 25
MAX_TOTAL_MB = 60
MAX_QUESTION_CHARS = 1000
MAX_REQUESTS_PER_SESSION = 50
# FAISS L2 distance cutoff (lower = more similar). Calibrated on all-MiniLM-L6-v2:
# on-topic ~0.6, vague ~1.7, clearly off-topic ~1.8-1.9.
MAX_RELEVANCE_DISTANCE = 1.75
# A question also counts as on-topic if at least this share of its content words
# occur in the documents (catches names and rare terms that embeddings miss).
MIN_KEYWORD_COVERAGE = 0.5

# Prompt input limits (characters)
SUMMARY_CHAR_LIMIT = 100000
SENTIMENT_CHAR_LIMIT = 30000

# LLM
GEMINI_MODELS = [
    "gemini-flash-lite-latest",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
    "gemini-3.1-flash-lite",
]

# Per-model request timeout so one stalled model cannot block the fallback chain,
# plus an overall budget so a chain of failing models cannot take minutes.
REQUEST_TIMEOUT_SECONDS = 40
TOTAL_LLM_BUDGET_SECONDS = 90
TEMPERATURE = 0.2  # low = factual, repeatable answers

# Substrings marking models that cannot return plain text (skipped by the fallback)
NON_TEXT_MODEL_MARKERS = (
    "tts", "image", "audio", "transcribe", "lyria", "omni", "robotics",
    "computer-use", "deep-research", "antigravity", "nano-banana", "embedding",
)
