"""Builds docs/handbook/IntelliAssist_Project_Handbook.pdf, including the full source code (Appendix A)
read from the repository, so the handbook can never drift from the code.

Run from the project root:  venv/Scripts/python.exe docs/build/build_handbook.py
"""
import re
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import CondPageBreak, PageBreak, SimpleDocTemplate, Spacer

from common import (BODY_L, H1, H2, H3, NAVY, P, bullets, code_block, footer_factory, table)

OUT = "docs/handbook/IntelliAssist_Project_Handbook.pdf"
GH = "https://github.com/Srijan779/IntelliAssist-AI"
LIVE = "https://srijan779-intelliassist-ai-app-ilnbh7.streamlit.app/"
ROOT = Path(".")

# ---- facts read from the repository, so numbers in the text are always current ----
n_tests = sum(len(re.findall(r"^def test_", p.read_text(encoding="utf-8"), re.M)) for p in (ROOT / "tests").glob("test_*.py"))
core = sorted(p.name for p in (ROOT / "intelliassist").glob("*.py") if p.name != "__init__.py")
ui = sorted(p.name for p in (ROOT / "intelliassist/ui").glob("*.py") if p.name != "__init__.py")
n_modules = len(core) + len(ui)

s = []
# ---------------- title ----------------
s += [Spacer(1, 8 * mm), P("IntelliAssist AI", ParagraphStyle("t", fontName="Cal-B", fontSize=30, leading=36, textColor=NAVY)),
      P("Complete Project Handbook", ParagraphStyle("t2", fontName="Cal-B", fontSize=18, leading=24, textColor=NAVY, spaceAfter=10)),
      P("A single document that explains every part of the project: what it does, how it is built, why each decision was made, "
        "every file, every constant, every guardrail, the bugs that were hit and how they were fixed, and how to run, test and "
        "extend it. It is written so that a person or another AI model can read it cold and continue the work.", BODY_L),
      table([["Item", "Value"],
             ["Project", "IntelliAssist AI: Smart Document Assistant (Streamlit RAG app)"],
             ["Author", "Srijan Sourav, B.Tech Mathematics and Computing, SMVDU (entry no. 25BCM041)"],
             ["Internship", "AI Intern, Launched Global, Bangalore, with Digital Hercules Innovations and IIT Patna; mentor Shruti Ganta; "
                            "01 Jun 2026 to 31 Aug 2026; certificate LED007-IN2595"],
             ["Repository", GH], ["Live app", LIVE], ["Language / UI", "Python 3, Streamlit (light and dark theme)"],
             ["LLM", "Google Gemini through the google.generativeai package"],
             ["Embeddings / index", "all-MiniLM-L6-v2 (local, sentence-transformers), FAISS (in-memory) and a BM25 keyword index"],
             ["Size", f"{n_modules} modules ({len(core)} core + {len(ui)} interface), {n_tests} automated tests"]], [1, 3.2]),
      Spacer(1, 6),
      P("<b>How to use this with another AI model:</b> upload or paste this document first, then ask your question. Section 18 "
        "contains a ready-made context prompt. Section 17 lists what is still open. Appendix A contains the full source code of "
        "every module, generated from the repository, so no other file is needed to understand the logic.", BODY_L),
      PageBreak()]

# ---------------- 1 ----------------
s += [P("1. What the project is", H1),
      P("IntelliAssist AI lets a user upload documents (PDF, DOCX, TXT), then do three things with them: ask questions and get "
        "answers that are grounded in the documents and show their source, generate a summary in a chosen style, and run a "
        "sentiment, intent and theme analysis. The key idea is Retrieval-Augmented Generation (RAG): instead of asking the "
        "language model to answer from memory, the app first selects the passages of the uploaded documents that matter for the "
        "question and hands only those to the model, with an instruction to answer using only that context and to say so when the "
        "answer is not there."),
      P("<b>Why RAG:</b> a plain chatbot can invent facts and cannot see the user's private files. Retrieval fixes both. The answer "
        "is limited to what the documents contain, and the supporting passages are shown, so the answer can be checked."),
      P("<b>Why more than plain RAG:</b> testing on real files (lists of students, invoices, reports) showed that top-3 semantic "
        "search misses rows, cannot count, and fails on exact IDs and names. The current design therefore (a) reads small documents "
        "whole, (b) combines semantic, keyword and exact-ID search for large ones, (c) computes counts and totals in Python instead "
        "of asking the model, and (d) remembers the recent conversation."),
      P("The three tabs", H2)]
s += bullets(["<b>Chat:</b> question in, grounded answer out, with source pills, a response-time badge and an expander "
              "\"View supporting passages\". Suggested questions on the welcome screen; transcript download; New chat button.",
              "<b>Summarizer:</b> choose Key Bullet Points, Executive Overview (Brief) or In-Depth Analytical Breakdown; the first "
              "100,000 characters of the combined text are summarised.",
              "<b>Sentiment and Intent:</b> overall sentiment with a one-line justification, communication intent and the top five "
              "themes, from the first 30,000 characters."])
s += [PageBreak()]

# ---------------- 2 ----------------
s += [P("2. How a question travels through the system", H1),
      P("Steps 1-4 happen automatically when the set of uploaded files changes (or when Re-index is pressed). Steps 5-11 happen for "
        "every question."),
      table([["#", "Stage", "What happens", "Where in code"],
             ["1", "Validate upload", "At most 10 files, 25 MB per file, 60 MB total; otherwise a clear error and nothing is processed.", "guardrails.validate_files"],
             ["2", "Extract", "PDF via pypdf and pdfplumber (tables), DOCX paragraphs and tables, TXT decoded with BOM/UTF-16/cp1252 tolerance. Each "
                              "page or section gets a label [Document: name | Page n]. Table rows are kept as structured data.", "document_loader.extract_document"],
             ["3", "Chunk", "RecursiveCharacterTextSplitter, 1000 characters, 150 overlap. Every chunk starts with its label, so a citation is always possible.", "vector_store.build_index"],
             ["4", "Index", "Embed each chunk (384 numbers, all-MiniLM-L6-v2, local) into an in-memory FAISS index; build a BM25 keyword index "
                            "over the same chunks; save everything under a random id placed in the URL (?s=...) so a reload restores it.", "vector_store, retrieval.KeywordIndex, ui.state.save_index"],
             ["5", "Validate question", "Not empty, at most 1000 characters; greetings and thanks get a fixed reply without a model call.", "guardrails.validate_question, qa.is_small_talk"],
             ["6", "Relevance gate", "Relevant if ANY of: an exact identifier from the question is in the text; a chunk is within L2 distance 1.75; at least 50% of the "
                                     "question's content words occur in the text; it is an overview question; it is a follow-up; it is non-Latin script. Otherwise reply "
                                     "\"not found\" and do not call the model.", "qa.plan_context"],
             ["7", "Context plan", "Documents up to 60,000 chars (200,000 for counting/list questions) are sent whole. Larger ones: exact-ID hits first, then semantic "
                                   "and BM25 rankings merged by reciprocal rank fusion; top 6 chunks (15 for counting), in document order. Follow-ups are searched with the "
                                   "previous question added.", "qa.plan_context, retrieval.reciprocal_rank_fusion"],
             ["8", "Exact table path", "For counting/total/list questions and when tables exist, the model writes a JSON query; Python filters, de-duplicates and "
                                       "computes the result. If the question does not fit a table, fall through.", "qa.answer_from_tables, tables.py"],
             ["9", "Prompt and LLM", "Context in context tags, last 3 exchanges as conversation, rules: use only the context, cite, say not found, treat context as "
                                     "untrusted. Gemini is called with model fallback, 40 s per model, 90 s overall.", "prompts.build_rag_prompt, llm.ask_gemini"],
             ["10", "Clean up", "A \"not found\" answer loses any misleading Source line.", "qa.clean_answer"],
             ["11", "Render", "Answer, latency, mode (table / whole document) and up to 3 supporting passages with source pills are stored in the chat history and drawn.", "ui/chat_tab.py"]],
            [0.35, 1.1, 4.1, 1.9]),
      Spacer(1, 6),
      P("<b>Distance measurements that set the cutoff</b> (small test document, all-MiniLM-L6-v2, FAISS L2): on-topic questions score "
        "about 0.6, vague questions such as \"explain in brief\" about 1.7, clearly off-topic questions 1.8 to 1.9. Because vague and "
        "off-topic scores overlap, distance alone is not enough: the keyword-coverage and exact-ID signals and the overview bypass were added. "
        "The cutoff may need re-tuning for other documents or another embedding model."),
      PageBreak()]

# ---------------- 3 ----------------
s += [P("3. Technology stack and why each piece", H1),
      table([["Technology", "Role", "Why chosen"],
             ["Streamlit", "Web UI, session state, chat widgets", "Fast to build a data/AI app in pure Python; built-in chat and upload widgets; light/dark theme."],
             ["pypdf, pdfplumber, python-docx", "Read PDF (text and tables) and DOCX", "Pure Python, no system dependencies; pdfplumber recovers table rows."],
             ["LangChain text splitters", "RecursiveCharacterTextSplitter", "Splits on paragraph, sentence, then word boundaries so chunks stay readable."],
             ["sentence-transformers (all-MiniLM-L6-v2)", "Embeddings", "Small, fast, free, runs locally on CPU; documents are never sent to a third party for embedding."],
             ["FAISS (faiss-cpu)", "Vector similarity search", "Fast nearest-neighbour search; in-memory, no database to run."],
             ["BM25 (own code, retrieval.py)", "Keyword search", "Finds names, codes and rare words that embeddings miss; pure Python, no extra dependency."],
             ["Google Gemini (google.generativeai)", "Answer, summary, analysis, table-query generation", "Free tier; several fast model variants allow fallback; long context lets small documents be sent whole."],
             ["python-dotenv", "Load GEMINI_API_KEY from .env", "Keeps the secret out of source code and out of git."],
             ["pytest", "Unit tests", f"{n_tests} tests over the pure logic (guardrails, loader, retrieval, qa, tables, session store)."]], [1.6, 1.5, 3.6]),
      Spacer(1, 4),
      P("Note: google.generativeai is a deprecated package; Google's newer SDK is google-genai. It still works today. Migrating is a "
        "listed improvement (section 14)."),
      P("4. Repository layout", H1),
      code_block(f"""intelliassist_ai/
  app.py                    entry point: setup, restore, sidebar, auto-index, three tabs
  requirements.txt          dependencies
  .env                      GEMINI_API_KEY=...   (git-ignored, never share)
  .env.example              template without a real key
  .streamlit/config.toml    light and dark theme colours
  assets/                   favicon
  README.md
  intelliassist/            the application package ({len(core)} core modules)
    config.py               every constant and the API key
    document_loader.py      PDF / DOCX / TXT -> sections with labels, plus tables
    vector_store.py         chunking, embeddings (cached), FAISS + keyword index build
    retrieval.py            BM25 keyword index, content terms, reciprocal rank fusion
    qa.py                   relevance gate, context plan, memory, table answers, clean-up
    tables.py               JSON query prompt/parse and exact count/sum/avg/list over tables
    guardrails.py           validation, overview/aggregate/ID detection, rate limit, errors
    prompts.py              RAG, summary and analysis prompt templates
    llm.py                  Gemini calls with model fallback, timeout and budget
    session_store.py        in-memory index store used to survive a browser reload
    ui/                     {len(ui)} interface modules
      styles.py             page config, CSS, title
      state.py              session-state defaults, save/restore/clear index
      sidebar.py            uploader, re-index button, library panel, new chat
      ingestion.py          the indexing action
      chat_tab.py           tab 1 (welcome, suggestions, answering, sources, export)
      summarizer_tab.py     tab 2
      sentiment_tab.py      tab 3
  tests/                    pytest: {n_tests} tests
  docs/                     report PDF, handbook PDF, presentation, and build/ (scripts that regenerate them)"""),
      Spacer(1, 4),
      P("<b>Design principle:</b> logic that does not need Streamlit (guardrails, loaders, retrieval, qa, tables, prompts, session store) "
        "has no Streamlit imports, so it can be unit-tested without a browser. The original app was one 290-line file; it was split into "
        "this package without changing behaviour, then guardrails, accuracy work and tests were added."),
      PageBreak()]

# ---------------- 5 ----------------
s += [P("5. Module-by-module explanation", H1)]
mods = [
    ("app.py", "Thin entry point. Calls setup_page(), warm_up() (loads the embedding model in a background thread so the page opens at once), "
               "init_session_state() and restore_index() (a reload with ?s=<id> in the URL brings the saved index back). Renders the sidebar, "
               "then indexes automatically when the set of uploaded files changed (file_signature) or the button was pressed, inside a fixed "
               "status container so the number of top-level elements is the same on every run. If all files were removed it clears the index. "
               "Finally draws the three tabs."),
    ("config.py", "Single source of truth. Loads .env, exposes API_KEY and every tunable value (section 6). Change behaviour here, not in logic code."),
    ("document_loader.py", "extract_document(file) returns (sections, tables). Sections are (label, text) pairs where the label looks like "
                           "[Document: name.pdf | Page 3]. Tables are lists of rows keyed by column header. Text files tolerate BOMs, UTF-16 and "
                           "Windows-1252. Password-protected or corrupted files raise DocumentError with a friendly message."),
    ("vector_store.py", "get_embedding_model() is cached with st.cache_resource. build_index() extracts, chunks (label repeated on every chunk), "
                        "embeds into FAISS and builds the BM25 KeywordIndex; duplicate uploads are skipped with a warning; unreadable files are skipped "
                        "with a warning; it raises ValueError if nothing at all could be read. file_signature() identifies an upload set."),
    ("retrieval.py", "Tokeniser with a tiny stemmer and a stop-word list; KeywordIndex (BM25 search and keyword coverage); reciprocal_rank_fusion() merges "
                     "rankings. Pure Python."),
    ("qa.py", "Decides what the model sees. recent_history/format_history/is_follow_up give conversation memory. plan_context() runs the "
              "relevance gate and returns a ContextPlan (relevant, context text, sources, whole_document, exhaustive). answer_from_tables() "
              "runs the exact table path. clean_answer() tidies not-found replies. is_small_talk() handles greetings."),
    ("tables.py", "The model translates a question into a JSON query (applicable, table, filters, distinct_by, operation, target_column, group_by, "
                  "show_columns). parse_query() validates it, run_query() computes the result with Python (count, list, sum, average, min, max; NIL/ZERO "
                  "count as 0), format_result() renders it. The query is data, never executed code."),
    ("guardrails.py", "Pure functions: validate_files, validate_question, is_overview_question, is_aggregate_question, extract_identifiers, "
                      "chunks_containing, allow_request (session rate limit), friendly_error (logs the raw error, returns a short message)."),
    ("prompts.py", "build_rag_prompt (grounded Q&A, whole-document vs excerpts wording, exhaustive-counting rule, conversation block, injection "
                   "hardening), build_summary_prompt, build_analysis_prompt."),
    ("llm.py", "ask_gemini(prompt) returns a configuration message if there is no key. Tries each model in config.GEMINI_MODELS in order, each with a "
               "per-model timeout and a shared overall deadline; the first non-empty text wins. If all fail it lists the models available to the key, skips "
               "any that cannot produce text (tts, image, audio...), and tries the rest. Final failure returns a friendly message, never a raw exception."),
    ("session_store.py", "Process-wide, in-memory store (max 5 entries, 3 hours, thread-safe) mapping a random id to the saved index so a browser reload can "
                         "restore it. Nothing is written to disk."),
    ("ui/*", "styles.py (page config, CSS, header), state.py (defaults, save/restore/clear index, per-session uploader key), sidebar.py (uploader, "
             "Re-index, library panel, New chat), ingestion.py (indexing with validation and spinner), chat_tab.py (welcome, suggestions, the pending-question "
             "+ rerun answering flow, sources, export), summarizer_tab.py, sentiment_tab.py."),
]
for name, text in mods:
    s += [P(name, H3), P(text, BODY_L)]
s.append(PageBreak())

# ---------------- 6 ----------------
cfg = (ROOT / "intelliassist/config.py").read_text(encoding="utf-8")


def const(name):
    m = re.search(rf"^{name}\s*=\s*(.+?)(?:\s+#.*)?$", cfg, re.M)
    return m.group(1) if m else "?"


s += [P("6. Configuration reference (intelliassist/config.py)", H1),
      table([["Constant", "Value", "Meaning"],
             ["EMBEDDING_MODEL_NAME", const("EMBEDDING_MODEL_NAME"), "Local sentence-embedding model."],
             ["CHUNK_SIZE / CHUNK_OVERLAP", f"{const('CHUNK_SIZE')} / {const('CHUNK_OVERLAP')}", "Characters per chunk and overlap between neighbours."],
             ["CANDIDATE_K", const("CANDIDATE_K"), "Chunks each retriever (semantic, keyword) proposes before fusion."],
             ["RETRIEVAL_K", const("RETRIEVAL_K"), "Chunks sent to the model when documents are too large to send whole."],
             ["AGGREGATE_RETRIEVAL_K", const("AGGREGATE_RETRIEVAL_K"), "Same, for counting / totals / list questions."],
             ["SOURCES_SHOWN", const("SOURCES_SHOWN"), "Passages shown under 'View supporting passages'."],
             ["FULL_CONTEXT_CHAR_LIMIT", const("FULL_CONTEXT_CHAR_LIMIT"), "Up to this size the whole text is sent for any question."],
             ["AGGREGATE_FULL_CONTEXT_CHAR_LIMIT", const("AGGREGATE_FULL_CONTEXT_CHAR_LIMIT"), "Same, for counting / totals / list questions."],
             ["HISTORY_TURNS / HISTORY_CHARS_PER_MESSAGE", f"{const('HISTORY_TURNS')} / {const('HISTORY_CHARS_PER_MESSAGE')}", "Conversation memory: exchanges kept and characters per message."],
             ["MAX_FILES", const("MAX_FILES"), "Files per upload."],
             ["MAX_FILE_MB / MAX_TOTAL_MB", f"{const('MAX_FILE_MB')} / {const('MAX_TOTAL_MB')}", "Per-file and total upload size."],
             ["MAX_QUESTION_CHARS", const("MAX_QUESTION_CHARS"), "Longest accepted question."],
             ["MAX_REQUESTS_PER_SESSION", const("MAX_REQUESTS_PER_SESSION"), "AI calls (chat, summary, analysis) per browser session."],
             ["MAX_RELEVANCE_DISTANCE", const("MAX_RELEVANCE_DISTANCE"), "FAISS L2 cutoff; lower = more similar."],
             ["MIN_KEYWORD_COVERAGE", const("MIN_KEYWORD_COVERAGE"), "Share of question words found in the text that also counts as on-topic."],
             ["SUMMARY_CHAR_LIMIT / SENTIMENT_CHAR_LIMIT", f"{const('SUMMARY_CHAR_LIMIT')} / {const('SENTIMENT_CHAR_LIMIT')}", "Text sent for summary / analysis."],
             ["GEMINI_MODELS", "gemini-flash-lite-latest, gemini-3.6-flash, gemini-3.7-flash, gemini-3.5-flash, gemini-3.8-flash, gemini-3.1-flash-lite", "Fallback order. Fastest reliable model first."],
             ["REQUEST_TIMEOUT_SECONDS / TOTAL_LLM_BUDGET_SECONDS", f"{const('REQUEST_TIMEOUT_SECONDS')} / {const('TOTAL_LLM_BUDGET_SECONDS')}", "Per-model timeout and overall budget for one answer."],
             ["TEMPERATURE", const("TEMPERATURE"), "Low = factual, repeatable answers."],
             ["NON_TEXT_MODEL_MARKERS", "tts, image, audio, transcribe, lyria, omni, robotics, computer-use, deep-research, antigravity, nano-banana, embedding", "Model-name substrings excluded from the discovery fallback."]],
            [2.3, 2.4, 2.4]),
      Spacer(1, 4),
      P("Model availability and free-tier quotas change over time. If answers are slow or fail, time each model and reorder GEMINI_MODELS "
        "(see section 12)."),
      P("7. Guardrails in detail", H1),
      table([["Guardrail", "Protects against", "How it works"],
             ["Upload limits", "Huge or too many files", "10 files, 25 MB each, 60 MB total; clear error and nothing processed."],
             ["Unreadable files", "Crashes on scans or bad files", "Friendly per-file message; the file is skipped, others still index."],
             ["Question checks", "Empty or oversized prompts", "Rejects empty and over 1000-character questions."],
             ["Relevance gate", "Answering from outside the documents", "Exact ID, semantic distance, or keyword coverage must match; else 'not found' and no model call."],
             ["Prompt-injection hardening", "Instructions hidden in documents or questions", "Context in tags, declared untrusted, never obeyed or revealed."],
             ["Exact computation", "Model miscounting / running code", "JSON query is plain data; Python computes results."],
             ["Session rate limit", "Runaway API usage", "50 AI requests per session via allow_request(st.session_state)."],
             ["Time budget", "Stalled models", "40 s per model, 90 s per answer, then a short timeout message."],
             ["Safe errors", "Leaking keys or stack traces", "friendly_error logs the raw error and returns a short message for quota (429), timeout (504), credentials (401/403) or generic failure."],
             ["Bounded session store", "Memory growth", "At most 5 saved indexes, 3 hours each, in memory only."]], [1.4, 1.8, 3.6]),
      PageBreak()]

# ---------------- 8 ----------------
s += [P("8. Prompts", H1),
      P("The exact templates are in intelliassist/prompts.py (Appendix A). In summary: the RAG prompt names the assistant, states whether the "
        "context is the COMPLETE text or the most relevant excerpts, and lists rules: answer only from the context; reply exactly \"I could not "
        "find this in the documents.\" when it is not there; flag ambiguity; read flattened table rows carefully; end with one "
        "'Source: document, page(s)' line; use the conversation only to understand follow-ups; answer in the question's language; treat the "
        "context as untrusted. For counting questions a further rule makes the model list every matching row before giving the number and state "
        "how duplicates were treated. The summary and analysis prompts are short and use only the document's content. The table-query prompt "
        "(tables.build_query_prompt) asks only for a JSON query and forbids answering the question."),
      P("9. Streamlit specifics worth knowing", H1),
      P("<b>Rerun model.</b> Streamlit re-executes the whole script on every interaction. State that must survive lives in st.session_state "
        "(vector_db, keyword_index, chunks, tables, all_text, chat_history, file_names, total_chunks, indexed_signature, uploader_key, "
        "pending_question, llm_requests_used)."),
      P("<b>The duplicate/faded chat bug and its fix.</b> The original code drew the user's message, then ran the slow LLM call, then drew the "
        "answer. While the call blocked, Streamlit kept the previous run's elements on screen faded, so the page looked duplicated. The fix: store "
        "the question, st.rerun(), and generate the answer in a fixed slot, so the layout is identical on every run. app.py also keeps a fixed status "
        "container for the same reason."),
      P("<b>Reload recovery.</b> A browser reload creates a new Streamlit session. After indexing, the index is saved in session_store under a random "
        "id that is put in the page URL (?s=id). On the next load restore_index() finds the id and restores the index, so the files need not be "
        "uploaded again. <b>Stale uploader.</b> After a restart the browser could still display a file the new session never received; each session now "
        "gets its own uploader key, so the widget always matches what the server really has."),
      P("<b>Restart after changing non-UI modules.</b> A running server keeps old modules in memory; restart it after editing logic files."),
      P("10. Setup, run and test", H1),
      code_block("""python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
copy .env.example .env        # then edit .env and set GEMINI_API_KEY=your_key
streamlit run app.py          # opens http://localhost:8501
# without activating the venv:
venv\\Scripts\\python.exe -m streamlit run app.py --server.port 8501
# tests:
pytest tests
# regenerate the report, handbook and presentation:
venv\\Scripts\\python.exe docs/build/build_report.py
venv\\Scripts\\python.exe docs/build/build_handbook.py
venv\\Scripts\\python.exe docs/build/build_pptx.py"""),
      Spacer(1, 4),
      P("A Gemini API key is created in Google AI Studio. The first run downloads the embedding model (a few hundred MB) from Hugging Face; later "
        "runs use the cache. <b>Using the app:</b> 1) add files in the sidebar, 2) wait for them to be indexed automatically (the Library panel shows "
        "'Ready to answer'), 3) ask in Chat or use the other tabs. New chat clears the conversation; Re-index rebuilds the index."),
      P("11. Tests", H1),
      P(f"{n_tests} pytest tests, all passing, in tests/: test_guardrails (file and question validation, relevance and overview/aggregate detection, "
        "identifiers, the rate limit, friendly_error hiding secrets), test_document_loader (text and table extraction), test_retrieval (BM25 ranking, "
        "keyword coverage, rank fusion), test_qa (context planning, relevance gate, memory and follow-ups, answer clean-up), test_tables (query parsing and exact "
        "results) and test_session_store (save, load, expiry and size bound). The LLM and FAISS layers are not unit-tested because they need network access "
        "and model downloads; they were checked manually and with headless Streamlit runs."),
      PageBreak()]

# ---------------- 12 ----------------
s += [P("12. Problems met and how they were solved", H1),
      table([["Symptom", "Cause", "Fix"],
             ["Error: response modalities ... AUDIO", "All configured models failed (429 quota; some names 404). The dynamic fallback picked a text-to-speech model.", "Updated model list; filter out non-text models by name markers; try every remaining model; friendly errors."],
             ["Same error after the fix", "The running Streamlit process still held the old module.", "Restarted the server. Lesson: restart after changing non-UI modules."],
             ["Answers took about 35 s", "A stalled model had no timeout; quota-limited models were tried first.", "Added a request timeout; reordered the model list."],
             ["Answers took 120.6 s", "Four larger flash models returned 504 only after their full timeout.", "Put gemini-flash-lite-latest first; later added an overall 90 s budget (per-model timeout 40 s)."],
             ["'explain in brief' refused", "Vague questions score about 1.7, close to the off-topic range.", "Overview-question bypass."],
             ["Overview regex never matched", "A word-boundary escape was stored as a backspace character.", "Rebuilt the pattern; added tests."],
             ["Duplicated, faded chat", "Streamlit shows stale elements during a long blocking call.", "Pending-question + st.rerun() pattern and fixed containers (section 9)."],
             ["Wrong counts, missed rows", "Top-3 retrieval sees few rows; the model cannot count or de-duplicate reliably.", "Whole-document context for small files, hybrid retrieval, exact table queries computed by Python."],
             ["Names / IDs refused as off-topic", "Embeddings are weak on rare words and codes.", "Exact-ID matching and keyword-coverage relevance signals."],
             ["Follow-ups ('which of them') failed", "Each question was answered in isolation.", "Conversation memory and previous-question search expansion."],
             ["Index lost on reload; stale file in uploader", "New session per reload; browser kept showing the old file.", "session_store with ?s=id in the URL; per-session uploader key."]], [1.5, 2.4, 2.8]),
      Spacer(1, 4),
      P("<b>Debug recipe for slow or failing answers:</b> call ask_gemini(\"say hi\") from a Python shell and time it; then time each model name "
        "individually with generate_content and a 20-40 s timeout; put the fastest reliable one first in GEMINI_MODELS; restart Streamlit."),
      P("13. Limitations", H1)]
s += bullets(["Scanned or image-only PDFs have no extractable text (no OCR). Password-protected files fail with a friendly message.",
              "The index lives in server memory: a server restart loses it, and a saved reload session expires after 3 hours (5 sessions at most). Nothing is written to disk.",
              "Anyone holding the page URL with the session id can restore that index while it is stored; there are no user accounts.",
              "Summary and analysis use only the first 100,000 / 30,000 characters of the combined text.",
              "The exact table path depends on the model producing a valid JSON query and on the extractor recovering the table; otherwise it falls back to text answers.",
              "The relevance cutoff was calibrated on one small document and one embedding model; no accuracy benchmark has been run.",
              "The rate limit is per browser session and resets on refresh; it is not a real security control.",
              "Depends on third-party model names and free-tier quotas, which change; google.generativeai is deprecated."])
s += [P("14. Ideas for future work", H1)]
s += bullets(["Migrate to the google-genai SDK and stream answers as they are generated.",
              "Persist the index to disk or a database, with per-user storage and login.",
              "Cross-encoder re-ranking on top of the hybrid retrieval; clickable page citations.",
              "Map-reduce summarisation for very long documents.",
              "OCR for scanned PDFs; more formats (PPTX, HTML).",
              "Automatic model health-check at start-up that orders GEMINI_MODELS by measured latency.",
              "An evaluation set of questions with expected passages and expected counts to measure retrieval and answer accuracy; CI."])
s += [P("15. Status of the repository and deliverables", H1)]
s += bullets(["Git: branch main; the package, guardrails, accuracy work, redesign, tests and docs are committed. The deployed app is the live URL above.",
              "docs/report/Internship_Report.pdf: the internship report for SMVDU (cover, certificate, chapters, weekly log, screenshots).",
              "docs/presentation/IntelliAssist_Presentation.pptx: the project presentation (11 slides).",
              "docs/handbook/IntelliAssist_Project_Handbook.pdf: this document. All three are regenerated by the scripts in docs/build/.",
              "The README describes features, structure and setup."])
s += [P("16. Glossary", H1),
      table([["Term", "Meaning"],
             ["RAG", "Retrieval-Augmented Generation: retrieve relevant text first, then let the LLM answer from it."],
             ["Embedding", "A list of numbers (384 here) representing the meaning of a text; similar meanings are close together."],
             ["FAISS", "Facebook AI Similarity Search; a library for fast nearest-neighbour search over vectors."],
             ["L2 distance", "Straight-line distance between two vectors. In this app lower means more similar."],
             ["BM25", "A classic keyword ranking formula that rewards rare matching words."],
             ["Reciprocal rank fusion", "Merging several rankings by summing 1/(k + rank) for each item."],
             ["Hybrid retrieval", "Combining semantic search, keyword search and exact-ID matching."],
             ["Chunk", "A piece of the document (about 1000 characters) that is embedded and retrieved as a unit."],
             ["Guardrail", "A rule that restricts inputs, outputs or behaviour for safety, cost or quality."],
             ["Prompt injection", "Text (in a document or question) that tries to override the model's instructions."],
             ["Session state", "Streamlit's per-browser-tab dictionary that survives script reruns."],
             ["Fallback", "Trying the next model when one fails or times out."]], [1.3, 4]),
      P("17. Open decisions for the author", H1)]
s += bullets(["The git history shows the initial commit on 10 Sep 2026, after the internship ended on 31 Aug 2026, and the refactor, guardrails and accuracy "
              "work later. The report's weekly log places the early phases inside the internship weeks and the later work after it; confirm that this "
              "matches what happened.",
              "Decide whether to keep the AI-assistance mention in the report's declaration.",
              "Decide whether to run an accuracy benchmark (labelled questions) before describing the system as accurate in any submission.",
              "Migrate to the google-genai SDK before the deprecated package stops working."])
s += [PageBreak(), P("18. Ready-made context prompt for another AI model", H1),
      P("Paste this, then attach or paste the rest of this handbook:"),
      code_block("""You are helping me continue a project called IntelliAssist AI. The attached handbook
describes it fully, including the source code in the appendix. Rules:
- It is a Streamlit RAG app: pypdf/pdfplumber/python-docx extraction, RecursiveCharacterTextSplitter
  (1000/150), all-MiniLM-L6-v2 embeddings, in-memory FAISS (L2, lower = closer) plus BM25 keyword
  search and exact-ID matching merged with reciprocal rank fusion. Small documents are sent whole.
  Counting/totals over tables are computed by Python from a JSON query written by the model.
  Gemini answers via google.generativeai with model fallback, 40 s per model, 90 s overall.
- Keep guardrails and the pending-question + st.rerun() chat layout unless I ask otherwise.
- Keep logic that does not need Streamlit free of Streamlit imports so it stays testable.
- Never print or request my GEMINI_API_KEY; it lives in .env which is git-ignored.
- Run pytest tests after any change.
My question / task: <write it here>"""),
      P("Frequently asked, quick answers", H2)]
s += bullets(["<b>Where do I change which Gemini model is used?</b> config.GEMINI_MODELS.",
              "<b>Why is an off-topic question not sent to the model?</b> The relevance gate: it saves quota and prevents invented answers.",
              "<b>How do I change how much context is retrieved?</b> RETRIEVAL_K, AGGREGATE_RETRIEVAL_K, the FULL_CONTEXT limits, CHUNK_SIZE and CHUNK_OVERLAP in config.py (re-index after changing chunk values).",
              "<b>Why does a counting question not use retrieval?</b> Small documents are sent whole, and table questions are computed exactly by tables.py.",
              "<b>How do I swap the LLM provider?</b> Reimplement ask_gemini in llm.py with the same signature (prompt string in, text out); nothing else calls the provider directly.",
              "<b>How do I regenerate the PDFs and the deck?</b> Run the three scripts in docs/build/ (section 10)."])
s.append(PageBreak())

# ---------------- Appendix A ----------------
s += [P("Appendix A. Full source code", H1),
      P("Generated from the repository when this handbook was built. The .env file is intentionally excluded because it holds a secret. Characters "
        "that the code font cannot draw (emoji) are shown as ?; very long lines are wrapped and marked with a backslash.")]
files = ["app.py", ".streamlit/config.toml", "requirements.txt"] + \
        [f"intelliassist/{n}" for n in ["__init__.py"] + core if n != "__init__.py"] + \
        [f"intelliassist/ui/{n}" for n in ui] + \
        [f"tests/{p.name}" for p in sorted((ROOT / "tests").glob("*.py"))]
WIDTH = 112


def prep(text):
    out = []
    for line in text.expandtabs(4).splitlines():
        line = "".join(ch if (32 <= ord(ch) < 127) else "?" for ch in line)
        if len(line) <= WIDTH:
            out.append(line)
            continue
        indent = len(line) - len(line.lstrip())
        parts = textwrap.wrap(line, WIDTH - 2, subsequent_indent=" " * (indent + 4), break_long_words=True, drop_whitespace=False)
        out.extend(p + (" \\" if i < len(parts) - 1 else "") for i, p in enumerate(parts))
    return out


for rel in files:
    path = ROOT / rel
    if not path.exists() or rel.endswith("__init__.py") and path.stat().st_size == 0:
        continue
    lines = prep(path.read_text(encoding="utf-8"))
    s += [CondPageBreak(90 * mm), P(rel, H2)]
    for i in range(0, len(lines), 60):  # split big files so a block never exceeds a page
        s.append(code_block("\n".join(lines[i:i + 60])))

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=24 * mm,
                        title="IntelliAssist AI - Complete Project Handbook", author="Srijan Sourav")
foot = footer_factory("IntelliAssist AI - Project Handbook")
doc.build(s, onFirstPage=foot, onLaterPages=foot)
print("built", OUT)
