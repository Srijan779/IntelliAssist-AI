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
RETRIEVAL_K = 3

# Guardrails
MAX_FILES = 10
MAX_FILE_MB = 25
MAX_TOTAL_MB = 60
MAX_QUESTION_CHARS = 1000
MAX_REQUESTS_PER_SESSION = 50
# FAISS L2 distance cutoff (lower = more similar). Calibrated on all-MiniLM-L6-v2:
# on-topic ~0.6, vague ~1.7, clearly off-topic ~1.8-1.9.
MAX_RELEVANCE_DISTANCE = 1.75

# Prompt input limits (characters)
SUMMARY_CHAR_LIMIT = 9000
SENTIMENT_CHAR_LIMIT = 7000

# LLM
GEMINI_MODELS = [
    "gemini-flash-lite-latest",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
    "gemini-3.1-flash-lite",
]

# Per-model request timeout so one stalled model cannot block the fallback chain
REQUEST_TIMEOUT_SECONDS = 20

# Substrings marking models that cannot return plain text (skipped by the fallback)
NON_TEXT_MODEL_MARKERS = (
    "tts", "image", "audio", "transcribe", "lyria", "omni", "robotics",
    "computer-use", "deep-research", "antigravity", "nano-banana", "embedding",
)
