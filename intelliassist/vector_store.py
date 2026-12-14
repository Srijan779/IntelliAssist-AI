"""Chunking, embeddings, FAISS and keyword index construction."""
import threading

import streamlit as st

from intelliassist import config
from intelliassist.document_loader import DocumentError, extract_document
from intelliassist.guardrails import logger
from intelliassist.retrieval import KeywordIndex


@st.cache_resource(show_spinner=False)
def get_embedding_model():
    """Embedding model, cached across reruns."""
    from langchain_community.embeddings import HuggingFaceEmbeddings  # heavy import, kept lazy

    return HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL_NAME)


@st.cache_resource(show_spinner=False)
def warm_up():
    """Load the heavy ML libraries and model in the background so the page opens at once."""
    threading.Thread(target=lambda: (get_embedding_model(), split_text("warm up")), daemon=True).start()
    return True


def _splitter():
    from langchain_text_splitters import RecursiveCharacterTextSplitter  # heavy import, kept lazy

    return RecursiveCharacterTextSplitter(chunk_size=config.CHUNK_SIZE, chunk_overlap=config.CHUNK_OVERLAP)


def split_text(text: str) -> list[str]:
    return _splitter().split_text(text)


def file_signature(uploaded_files) -> tuple:
    """Identifies the current set of uploads (used to auto-index when it changes)."""
    return tuple(sorted({(f.name, getattr(f, "size", 0)) for f in uploaded_files or []}))


def build_index(uploaded_files):
    """Extract, chunk and index files.

    Every chunk starts with its section label ([Document: x | Page n]) so the
    source is never lost. Unreadable files are skipped with a warning.

    Returns (combined_text, file_names, chunks, vector_db, keyword_index, tables, warnings).
    """
    splitter = _splitter()
    combined_parts, file_names, chunks, tables, warnings = [], [], [], [], []
    seen = set()

    for f in uploaded_files:
        key = (f.name, getattr(f, "size", 0))
        if key in seen:
            warnings.append(f"'{f.name}' was uploaded twice; using it once.")
            continue
        seen.add(key)
        try:
            sections, file_tables = extract_document(f)
        except DocumentError as exc:
            warnings.append(f"{exc} It was skipped.")
            continue
        except Exception:
            logger.exception("Could not read %s", f.name)
            warnings.append(f"Couldn't read '{f.name}' (it may be corrupted). It was skipped.")
            continue
        if not sections:
            warnings.append(
                f"No text found in '{f.name}'. Scanned or image-only files can't be read yet. It was skipped."
            )
            continue

        file_names.append(f.name)
        tables.extend(file_tables)
        for label, text in sections:
            combined_parts.append(f"{label}\n{text}")
            for piece in splitter.split_text(text):
                chunks.append(f"{label}\n{piece}")

    if not chunks:
        raise ValueError(" ".join(warnings) or "No readable text found in the uploaded file(s).")

    from langchain_community.vectorstores import FAISS  # heavy import, kept lazy

    vector_db = FAISS.from_texts(chunks, embedding=get_embedding_model())
    keyword_index = KeywordIndex(chunks)
    return "\n\n".join(combined_parts), file_names, chunks, vector_db, keyword_index, tables, warnings
