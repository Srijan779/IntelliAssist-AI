"""Chunking, embeddings and FAISS index construction."""
import threading

import streamlit as st

from intelliassist import config
from intelliassist.document_loader import extract_text_from_file
from intelliassist.guardrails import filter_relevant, is_overview_question


@st.cache_resource
def get_embedding_model():
    """Embedding model, cached across reruns."""
    from langchain_community.embeddings import HuggingFaceEmbeddings  # heavy import, kept lazy

    return HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL_NAME)


@st.cache_resource
def warm_up():
    """Load the heavy ML libraries and model in the background so the page opens at once."""
    threading.Thread(target=lambda: (get_embedding_model(), split_text("warm up")), daemon=True).start()
    return True


def split_text(text: str) -> list[str]:
    from langchain_text_splitters import RecursiveCharacterTextSplitter  # heavy import, kept lazy

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE, chunk_overlap=config.CHUNK_OVERLAP
    )
    return splitter.split_text(text)


def build_index(uploaded_files):
    """Extract, chunk and index files.

    Returns (combined_text, file_names, chunks, vector_db).
    """
    combined_text = ""
    file_names = []
    for uploaded_file in uploaded_files:
        combined_text += extract_text_from_file(uploaded_file) + "\n\n"
        file_names.append(uploaded_file.name)

    chunks = split_text(combined_text)
    if not chunks:
        raise ValueError(
            "No readable text found in the uploaded file(s). "
            "Scanned or image-only PDFs aren't supported."
        )
    from langchain_community.vectorstores import FAISS  # heavy import, kept lazy

    vector_db = FAISS.from_texts(chunks, embedding=get_embedding_model())
    return combined_text, file_names, chunks, vector_db


def retrieve_chunks(vector_db, question: str, k: int = config.RETRIEVAL_K) -> list[str]:
    """Top-k chunks that pass the relevance guardrail (may be empty)."""
    scored = vector_db.similarity_search_with_score(question, k=k)
    relevant = filter_relevant(scored)
    if not relevant and is_overview_question(question):
        relevant = [doc.page_content for doc, _ in scored]
    return relevant
