# IntelliAssist AI: Smart Document AI Assistant

IntelliAssist AI is an end-to-end intelligent document assistant built using Python, Streamlit, LangChain, FAISS, and Google Gemini API. It enables users to upload documents (PDF, TXT, DOCX) and perform contextual Question Answering (with source and page citations), automated document summarization, and NLP sentiment/intent analysis.

**Live demo:** https://srijan779-intelliassist-ai-app-ilnbh7.streamlit.app/

## Features
- **Multi-Document Ingestion**: Supports `.pdf`, `.docx`, and `.txt` files.
- **RAG Architecture**: Text chunking with `RecursiveCharacterTextSplitter` and dense semantic vector retrieval.
- **BERT Embeddings**: Uses Hugging Face's `all-MiniLM-L6-v2` transformer model.
- **Contextual Q&A with Citations**: Accurate, grounded answers citing document names and page numbers.
- **Exact answers over tables**: Counts, totals, averages and filtered lists are computed by code from the document's tables (the AI only translates the question into a query), so numbers are exact.
- **Hybrid retrieval**: Semantic search + BM25 keyword search + exact ID matching, merged with reciprocal rank fusion. Small documents are read whole, so nothing is missed.
- **Conversation memory**: Follow-up questions ("which of them...", "count them once") use the recent chat.
- **Guardrails**: Off-topic questions are refused without calling the AI; prompt-injection hardening; upload/question limits; session rate limit; safe error messages.
- **Document Summarization**: Configurable summary lengths (Bullet Points, Short Executive, Detailed).
- **Sentiment & Intent Extraction**: Zero-shot NLP classification of tone, communication intent, and key themes.

## Tech Stack
- **Frontend**: Streamlit
- **Backend / AI**: Python, LangChain, Google Gemini API
- **NLP / Embeddings**: Hugging Face Sentence-Transformers (`all-MiniLM-L6-v2`)
- **Vector Store**: FAISS (Facebook AI Similarity Search)

## Project Structure
```text
intelliassist_ai/
│
├── app.py                      # Thin Streamlit entrypoint (wires the UI together)
├── intelliassist/              # Application package
│   ├── config.py               # Env vars (API key) and constants (chunk size, k, model list, limits)
│   ├── document_loader.py      # Text extraction for PDF / DOCX / TXT
│   ├── vector_store.py         # Chunking, cached embeddings, FAISS index build, retrieval
│   ├── llm.py                  # Gemini client with model fallback and timeout
│   ├── guardrails.py           # Input validation, relevance gate, rate limit, safe errors
│   ├── prompts.py              # RAG, summary and analysis prompt templates
│   ├── qa.py                   # Decides what the model sees: relevance gate, whole-doc vs retrieval, memory
│   ├── retrieval.py            # BM25 keyword index and reciprocal rank fusion (pure Python)
│   ├── tables.py               # Exact counting/totals over extracted tables
│   └── ui/
│       ├── styles.py           # Page config, CSS, title
│       ├── state.py            # Session state initialisation
│       ├── sidebar.py          # Upload, telemetry, clear chat
│       ├── ingestion.py        # "Process & Index Documents" action
│       ├── chat_tab.py         # Tab 1: Explainable RAG chatbot
│       ├── summarizer_tab.py   # Tab 2: Smart summarizer
│       └── sentiment_tab.py    # Tab 3: Sentiment & intent analysis
├── tests/                      # Unit tests (pytest)
├── docs/
│   ├── report/                 # Internship report (PDF)
│   ├── presentation/           # Project presentation (PPTX)
│   └── handbook/               # Full project handbook with source code (PDF)
├── requirements.txt            # Python dependencies
├── .env.example                # Template for environment variables
├── .env                        # Your local secrets (git-ignored)
├── .gitignore                  # Files ignored by Git (.env, venv/)
└── README.md                   # Project documentation
```

### Module responsibilities
- **Domain logic** (`document_loader`, `vector_store`, `llm`, `prompts`) holds the processing pipeline. It has no UI code apart from Streamlit's embedding-model cache in `vector_store`.
- **UI layer** (`intelliassist/ui/`) renders Streamlit components and calls into the domain modules.
- **Configuration** is centralised in `config.py`, so tuning chunk size, retrieval `k`, prompt limits or the Gemini model list is a one-file change.

## Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/<YOUR_USERNAME>/IntelliAssist-AI.git
cd IntelliAssist-AI
```

### 2. Set Up Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure API Key
Copy `.env.example` to `.env` and add your Google Gemini API key:
```text
GEMINI_API_KEY=your_gemini_api_key_here
```

### 5. Run the Application
```bash
streamlit run app.py
```
Open your browser and navigate to http://localhost:8501.

### 6. Run Tests (optional)
```bash
pytest tests
```

## How It Works
1. **Upload**: Files are indexed automatically as soon as they are added (PDF, DOCX, TXT).
2. **Extraction**: PDF tables are read with `pdfplumber`, so every table row becomes one self-describing line (`Column: value | ...`); Word tables are read too. Each chunk keeps a `[Document | Page]` label for citations.
3. **Indexing**: Chunks are embedded with `all-MiniLM-L6-v2` into FAISS and also indexed for BM25 keyword search. Table rows are kept as structured data.
4. **Relevance gate**: A question is answered only if it matches the documents (exact ID, semantic distance, or keyword coverage). Otherwise the app says so without calling the AI.
5. **Context**: Documents up to ~60k characters (200k for counting questions) are sent whole; larger ones use hybrid retrieval.
6. **Counting / totals over tables**: Gemini converts the question into a small JSON query; Python runs it exactly and shows the criteria and matching rows.
7. **Generation**: Gemini answers from the context with recent conversation for follow-ups, and cites the source. "Not found" answers carry no citation.
