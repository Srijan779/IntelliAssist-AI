"""Builds docs/report/Internship_Report.pdf (written in simple words).
Run from the project root:  venv/Scripts/python.exe docs/build/build_report.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Image, PageBreak, SimpleDocTemplate, Spacer

from common import (BODY, FRAME_W, H1, H2, NAVY, P, bullets, code_block, figure, footer_factory, numbered, table)

IMG = Path("docs/build/img")
OUT = "docs/report/Internship_Report.pdf"
GH = "https://github.com/Srijan779/IntelliAssist-AI"
LIVE = "https://srijan779-intelliassist-ai-app-ilnbh7.streamlit.app/"

foot = footer_factory("Internship Report")


def on_page(canvas, doc):
    if doc.page == 1:
        canvas.saveState()
        canvas.setStrokeColor(NAVY)
        canvas.setLineWidth(1.2)
        canvas.rect(14 * mm, 14 * mm, A4[0] - 28 * mm, A4[1] - 28 * mm)
        canvas.setLineWidth(0.5)
        canvas.rect(17 * mm, 17 * mm, A4[0] - 34 * mm, A4[1] - 34 * mm)
        canvas.restoreState()
    elif doc.page > 2:
        foot(canvas, doc)
        canvas.saveState()
        canvas.setFont("Cal", 8.5)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawString(20 * mm, A4[1] - 12 * mm,
                          "Submitted by Srijan Sourav  |  Entry No. 25BCM041  |  Shri Mata Vaishno Devi University")
        canvas.restoreState()


def center(text, size, font="Times-Roman", color=colors.black, after=4):
    return P(text, ParagraphStyle("c", fontName=font, fontSize=size, leading=size * 1.25,
                                  alignment=1, textColor=color, spaceAfter=after))


CAPTION = ParagraphStyle("c2", parent=BODY, fontName="Cal-I", fontSize=9, alignment=1)

s = []
# ---------------- cover ----------------
s += [Spacer(1, 38 * mm), center("INTERNSHIP REPORT", 30, "Times-Bold", NAVY, after=6),
      center("ARTIFICIAL INTELLIGENCE INTERNSHIP", 11, "Times-Bold", after=24),
      center("<i>Submitted by</i>", 10), center("SRIJAN SOURAV", 15, "Times-Bold"),
      center("Entry No.: 25BCM041", 10, "Times-Bold", after=22),
      center("BACHELOR OF TECHNOLOGY", 10.5, "Times-Bold"), center("<i>in</i>", 9),
      center("MATHEMATICS AND COMPUTING", 10.5, after=14)]
logo = Image(str(IMG / "logo.png"), width=42 * mm, height=41 * mm)
logo.hAlign = "CENTER"
s += [logo, Spacer(1, 10 * mm),
      center("SHRI MATA VAISHNO DEVI UNIVERSITY,<br/>KATRA", 17, "Times-Bold", NAVY, after=10),
      center("(School of Mathematics)", 10, "Times-Bold"), center("JAMMU &amp; KASHMIR - 182 320", 9, "Times-Bold"),
      center("Session 2026-27", 9, "Times-Bold"), PageBreak()]

# ---------------- certificate ----------------
cert_w = FRAME_W + 20 * mm
cert = Image(str(IMG / "certificate.png"), width=cert_w, height=cert_w * 1311 / 1853)
cert.hAlign = "CENTER"
s += [Spacer(1, 55 * mm), cert, PageBreak()]

# ---------------- particulars ----------------
s += [center("INTERNSHIP REPORT", 20, "Times-Bold", NAVY, after=2),
      center("ARTIFICIAL INTELLIGENCE INTERNSHIP", 10.5, "Times-Bold", after=2),
      center("Hosted by Launched Global, Bangalore, Karnataka", 10, after=14),
      table([["Particular", "Details"],
             ["Student", "Srijan Sourav"],
             ["Program", "B.Tech - Mathematics and Computing (2nd Semester)"],
             ["College / University", "Shri Mata Vaishno Devi University"],
             ["Entry number", "25bcm041"],
             ["Organization", "Launched Global, Bangalore, Karnataka (in association with Digital Hercules Innovations and IIT Patna)"],
             ["Internship Domain", "Artificial Intelligence / Natural Language Processing"],
             ["Project", "IntelliAssist AI: Smart Document Assistant"],
             ["Role", "AI Intern"], ["Mentor", "Shruti Ganta"],
             ["Internship Start", "01 June 2026"],
             ["Internship Duration", "13 weeks (01 June 2026 to 31 August 2026)"],
             ["Certificate No.", "LED007-IN2595"]], [1, 2.6]), PageBreak()]

# ---------------- contents ----------------
s += [P("Table of Contents", H1)]
for i, t in enumerate(["Student Declaration", "Acknowledgement", "Abstract / Executive Summary", "Chapter 1. Introduction",
                       "Chapter 2. Internship Overview", "Chapter 3. Training and Learning Phase",
                       "Chapter 4. Project Work - IntelliAssist AI", "Chapter 5. Weekly Work Log",
                       "Chapter 6. Challenges Faced", "Chapter 7. Skills Developed", "Chapter 8. Learning Outcomes",
                       "Chapter 9. Self-Assessment", "Chapter 10. Conclusion and Future Scope",
                       "Internship Completion Certificate"], 1):
    s.append(P(f"{i}. {t}", BODY))
s.append(PageBreak())

# ---------------- declaration / acknowledgement / abstract ----------------
s += [P("Student Declaration", H1),
      P("I, Srijan Sourav, a B.Tech - Mathematics and Computing (2nd Semester) student at Shri Mata Vaishno Devi "
        "University (Entry No. 25bcm041), declare that this report is a true record of my learning and project work during my "
        "internship at Launched Global, Bangalore, Karnataka from 01 June 2026 to 31 August 2026, and of the work on the "
        "project that followed."),
      P("During the internship I learned the basics of Retrieval-Augmented Generation (RAG), sentence embeddings, vector search "
        "and large language model (LLM) APIs. I built a project called IntelliAssist AI, a smart document assistant, with "
        "guidance from my mentor, Shruti Ganta. This report names the libraries, models, services and tools I used, including "
        "AI coding assistance."),
      P("This report is written for academic and internship evaluation. What it describes is based on the work I did and the "
        "measurements I made."),
      Spacer(1, 10), P("<b>Srijan Sourav</b><br/>Entry No. 25bcm041", BODY), PageBreak(),
      P("Acknowledgement", H1),
      P("I thank Launched Global, Bangalore, Karnataka for giving me this internship. It showed me how applications are built on "
        "top of large language models, and how they are tested and made safe."),
      P("I am very thankful to my mentor, Shruti Ganta, for her guidance and patience. Her feedback kept me focused and helped "
        "me finish on time."),
      P("I also thank the staff of Launched Global for their support."),
      P("I am grateful to Shri Mata Vaishno Devi University and my teachers for the foundation that made this internship "
        "possible. Finally, I thank my family and friends for their support."), PageBreak(),
      P("Abstract / Executive Summary", H1),
      P("This report describes what I learned and built during my internship at Launched Global, Bangalore, Karnataka from "
        "01 June 2026 to 31 August 2026, under my mentor Shruti Ganta. I did the internship as a B.Tech - Mathematics and "
        "Computing (2nd Semester) student at Shri Mata Vaishno Devi University."),
      P("I first learned the basics. I learned how large language models answer questions, why they sometimes give confident "
        "answers that are wrong, and how Retrieval-Augmented Generation (RAG) helps. RAG gives the model short passages from the "
        "user's own documents to answer from. I also studied sentence embeddings, vector search with FAISS, the Gemini API and "
        "Streamlit."),
      P("Then I built IntelliAssist AI, a web app that answers questions about documents. It uses Python, Streamlit, LangChain, "
        "FAISS, Hugging Face embeddings (all-MiniLM-L6-v2) and the Google Gemini API. A user uploads PDF, DOCX or TXT files and "
        "asks questions. The app answers only from those files, names the source, and shows the passages it used. It can also "
        "write summaries in three styles and describe the tone and purpose of a document."),
      P("I first wrote the app as one small script. I then split it into 17 modules and wrote 37 automated tests. I added "
        "guardrails: limits on uploads and questions, a check that refuses questions the documents cannot answer, protection "
        "against instructions hidden in documents, a limit on requests, and safe error messages. When I tried real documents, I "
        "found accuracy problems. I fixed them with a better search that combines meaning, keywords and exact IDs, by reading "
        "small documents in full, by doing counting and totals in code instead of asking the model, and by letting the app "
        "remember the recent chat. I also redesigned the screen as a chat app that indexes files automatically, has a dark "
        "theme, and keeps your documents after a page reload. I fixed real faults along the way, such as a wrong model being "
        "chosen, answers taking 35 seconds, and a duplicated chat layout."),
      P(f"The internship taught me how applied NLP works and what it takes to turn a prototype into an app people can rely on. "
        f"The code is at {GH} and the live app is at {LIVE}."), PageBreak()]

# ---------------- Chapter 1 ----------------
s += [P("Chapter 1. Introduction", H1), P("1.1 Background", H2),
      P("Students and companies keep a lot of knowledge in PDF, Word and text files. Finding one answer in a long document is "
        "slow, and keyword search misses answers that use different words. General chatbots reply fluently, but they have not "
        "read your private files, and they can state wrong facts with confidence. This is called hallucination."),
      P("Retrieval-Augmented Generation (RAG) reduces this problem. The documents are cut into small passages and indexed. When "
        "you ask a question, the app finds the most useful passages and gives them to the language model, which must answer "
        "only from them. You can then check the answer against those passages."),
      P("1.2 Purpose of the Internship", H2),
      P("The purpose was to learn how to build applications on top of language models: to learn the ideas, try them, and build a "
        "working document assistant that is reliable enough to use."),
      P("1.3 Internship Objectives", H2)]
s += bullets(["Understand how RAG works and why it reduces wrong answers.",
              "Learn embeddings, chunking and vector search with FAISS.",
              "Use an LLM API (Google Gemini) and handle its failures.",
              "Build an app that answers questions from uploaded documents, with sources.",
              "Organise the code so that it is easy to maintain and test.",
              "Add guardrails so the app is safe, limits its cost, and admits when it does not know.",
              "Make answers accurate on real documents, including counting and exact lookups.",
              "Learn to test, document and present my work."])
s += [P("1.4 Scope of Work", H2)]
s += bullets(["Basics of RAG, embeddings and vector search.",
              "Building IntelliAssist AI with Python, Streamlit, LangChain, FAISS and the Gemini API.",
              "Summary and tone/intent features.",
              "Restructuring the code, adding guardrails, fixing bugs and writing tests.",
              "Accuracy work: better search, exact table answers and chat memory.",
              "A new chat screen, putting the app online, documentation and a presentation."])
s += [P("1.5 Internship Duration", H2),
      P("The internship ran for 13 weeks, from 01 June 2026 to 31 August 2026, at Launched Global, Bangalore, Karnataka."),
      P("1.6 How This Report Is Organised", H2),
      P("The report follows the usual internship format. It covers the internship details, the training, the project, the weekly "
        "log, the challenges, skills, learning outcomes, self-assessment, and the conclusion. It ends with the completion "
        "certificate."), PageBreak()]

# ---------------- Chapter 2 ----------------
s += [P("Chapter 2. Internship Overview", H1), P("2.1 Internship Details", H2),
      table([["Field", "Details"], ["Student Name", "Srijan Sourav"],
             ["Program", "B.Tech - Mathematics and Computing (2nd Semester)"],
             ["College / University", "Shri Mata Vaishno Devi University"], ["Entry Number", "25bcm041"],
             ["Host Organization", "Launched Global, Bangalore, Karnataka (in association with Digital Hercules Innovations and IIT Patna)"],
             ["Internship Domain", "Artificial Intelligence / Natural Language Processing"], ["Role", "AI Intern"],
             ["Mentor", "Shruti Ganta"], ["Project", "IntelliAssist AI: Smart Document Assistant (individual project)"],
             ["Duration", "13 weeks (01 June 2026 to 31 August 2026)"],
             ["Mode", "Online mentorship programme on Artificial Intelligence"], ["Certificate", "LED007-IN2595"]], [1, 2.6]),
      P("2.2 How I Worked", H2),
      P("The internship was an online mentorship programme on Artificial Intelligence, run by Digital Hercules Innovations with "
        "Launched Global, Bangalore, Karnataka. I worked on my own project with guidance from my mentor, Shruti Ganta. I did "
        "the design, coding, testing and documentation myself."),
      P("2.3 Main Milestones", H2)]
s += bullets(["Learned RAG, embeddings and vector search, and built a first working prototype in one Streamlit script.",
              "Added summaries and tone/intent analysis.",
              "Split the 290-line script into modules without changing how it behaves. It now has 17 modules.",
              "Added guardrails: upload limits, question checks, a relevance check, protection against hidden instructions, a request limit and safe errors.",
              "Found and fixed real faults (wrong model, slow answers, duplicated chat layout).",
              "Made answers more accurate: better search, reading small documents in full, exact table answers and chat memory.",
              "Redesigned the screen as a chat app with automatic indexing, a dark theme and recovery after a reload.",
              "Grew the automated tests from 9 to 37, put the app online, and wrote this report, a handbook and a presentation."])
s.append(PageBreak())

# ---------------- Chapter 3 ----------------
s += [P("Chapter 3. Training and Learning Phase", H1), P("3.1 Learning the Basics", H2),
      P("I spent the first part of the internship understanding the basics before building anything. Shruti Ganta explained the "
        "main ideas step by step, so I had a base before the hands-on work."),
      P("3.2 What I Studied", H2)]
s += bullets(["How language models answer questions, and why they can hallucinate.",
              "RAG: find the relevant text first, then write the answer from it.",
              "Chunking: cutting text into overlapping passages (1000 characters, 150 overlap here).",
              "Embeddings: turning text into numbers so that similar meanings sit close together.",
              "Vector search with FAISS, and what a distance score means (lower means more similar).",
              "Keyword search (BM25), which finds names, codes and rare words that embeddings can miss.",
              "Prompt design: telling the model to use only the given text and to give sources.",
              "Using an LLM API: model names, quotas, timeouts and errors.",
              "Building web apps with Streamlit."])
s += [P("3.3 Experiments", H2),
      P("I needed a rule for deciding that a question is not covered by the documents. So I measured the FAISS distance between "
        "different kinds of questions and the closest passage of a small test document, using all-MiniLM-L6-v2. Figure 3.1 "
        "shows the results."),
      table([["Question type", "Example", "Distance to closest passage"],
             ["On-topic", "what causes climate change", "about 0.6"],
             ["Vague overview", "explain in brief", "about 1.7"],
             ["Clearly off-topic", "who won the football world cup", "about 1.8 to 1.9"]], [1, 2, 1.4]),
      P("Figure 3.1: Measured distances for three kinds of questions (small test document).", CAPTION),
      P("On-topic questions are much closer to the document than off-topic ones. This led me to a cutoff of 1.75. Vague "
        "questions fall in between, so one cutoff cannot separate them from off-topic ones. Later, on real documents, I saw that "
        "names and rare words can also be missed by the distance score even when they appear in the text. So the final check "
        "uses three signals (Section 4.5)."),
      P("3.4 RAG in Practice", H2),
      P("The main lesson was that an answer is only as good as the passages found for it. That is why the app shows the passages "
        "used under every answer, so the user can see what the answer is based on."),
      P("3.5 Working with the Gemini API", H2),
      P("A hosted model is not always available. Model names get retired, free quota runs out, and a request can hang. So the "
        "app tries a list of models in order, stops each try after a time limit, has an overall time budget, and ends with a "
        "safe message (Chapter 4)."),
      P("3.6 How I Learned", H2)]
s += bullets(["Understand an idea in simple words first.", "Try it in a small experiment and measure the result.",
              "Ask my mentor when something was unclear.", "Write down what I learned and link it to the project.",
              "Fix problems from evidence: reproduce them first instead of guessing."])
s.append(PageBreak())

# ---------------- Chapter 4 ----------------
s += [P("Chapter 4. Project Work - IntelliAssist AI", H1), P("4.1 Project Introduction", H2),
      P("<b>Project Name:</b> IntelliAssist AI: Smart Document Assistant<br/>"
        "<b>Project Type:</b> Web app that answers questions about documents (RAG)<br/>"
        "<b>My Role:</b> Developer, with guidance from my mentor, Shruti Ganta<br/>"
        f"<b>Code:</b> {GH}<br/><b>Live app:</b> {LIVE}"),
      P("With IntelliAssist AI you upload PDF, DOCX and TXT files, ask questions, get summaries and see the tone and purpose of a "
        "document. Answers come only from your documents, name their source, and come with the passages used, so you can "
        "check them."),
      P("4.1.1 Problem", H2),
      P("Finding one answer in a long document by reading or keyword search is slow. A general chatbot may answer from memory "
        "with no source. People need a tool that understands the question, answers from the document, shows the source, and "
        "says so when the document does not have the answer."),
      P("4.1.2 Main Goal", H2),
      P("To build an app that indexes uploaded documents, finds the passages that matter for a question, gives a cited answer, "
        "calculates exact numbers when needed, and does not guess when nothing relevant is found."),
      P("4.1.3 Key Features", H2)]
s += bullets(["Upload several PDF, DOCX and TXT files. The app keeps document names and page numbers, and reads tables as rows.",
              "Better search: it looks for meaning (all-MiniLM-L6-v2 with FAISS), for keywords (BM25) and for exact IDs, then "
              "merges the results. Small documents are given to the model in full.",
              "Answers with sources, the time taken, and a panel showing the passages used.",
              "Exact table answers: counts, totals, averages and filtered lists are calculated by code. The model only turns the "
              "question into a small query.",
              "Chat memory, so follow-ups like \"count them once each\" work.",
              "A summary in three styles, plus a tone, purpose and key-theme analysis.",
              "A chat screen with a welcome page, suggested questions, light and dark themes, automatic indexing, a library panel, "
              "a New chat button and chat download.",
              "Your documents stay available after a page reload, without uploading again.",
              "Guardrails for input, relevance, security, cost and errors."])
s += [P("4.2 Technologies Used", H2),
      table([["Part", "Technology"], ["Language", "Python"], ["Screen", "Streamlit"],
             ["Reading files", "pypdf, pdfplumber (tables) and python-docx"],
             ["Chunking and vector search", "LangChain text splitters and FAISS (faiss-cpu)"],
             ["Keyword search", "BM25 and rank merging, written in plain Python (retrieval.py)"],
             ["Embeddings", "Hugging Face sentence-transformers, all-MiniLM-L6-v2 (runs on the same computer)"],
             ["Language model", "Google Gemini API"],
             ["Settings", "python-dotenv (.env file, kept out of git)"], ["Testing", "pytest (37 automated tests)"],
             ["Tools", "Git, VS Code, and an AI coding assistant (Claude Code) used during development"]], [1, 2.6]),
      P("4.3 Project Structure", H2),
      code_block("""intelliassist_ai/
|-- app.py                     small Streamlit entry point
|-- intelliassist/
|    |-- config.py             settings and limits in one place
|    |-- document_loader.py    reads PDF / DOCX / TXT text and tables
|    |-- vector_store.py       chunking, embeddings, FAISS, index building
|    |-- retrieval.py          BM25 keyword search, rank merging
|    |-- qa.py                 decides what the model sees; chat memory
|    |-- tables.py             exact counts, totals and lists over tables
|    |-- llm.py                Gemini client with model fallback and time limit
|    |-- prompts.py            prompt templates
|    |-- guardrails.py         checks, limits, safe errors
|    |-- session_store.py      keeps the index after a page reload
|    +-- ui/                   screen code: styles, state, sidebar, ingestion
|                              and the three tabs
|-- tests/                     pytest tests (37)
|-- docs/                      report, handbook, presentation, build scripts
|-- requirements.txt, .env.example, README.md"""),
      Spacer(1, 6),
      P("The first version was one 290-line script. I split it into small modules without changing what it does, so each file has "
        "one job and the logic can be tested without a browser. There are now 10 core modules and 7 screen modules."),
      P("4.4 How the App Works", H2),
      P("Steps 1 to 4 run once, automatically, when files are added. Steps 5 to 10 run for every question.")]
s += numbered(["The user adds files. The app checks their number and size, reads the text with page markers, and keeps tables as rows.",
               "The text is cut into 1000-character chunks that overlap by 150 characters.",
               "Each chunk is turned into numbers with all-MiniLM-L6-v2 and stored in an in-memory FAISS index. A keyword (BM25) "
               "index is built from the same chunks.",
               "The index is saved in memory under a random id that is put in the page address, so a reload can bring it back.",
               "The question is checked (not empty, at most 1000 characters). Greetings get a fixed reply with no model call.",
               "Relevance check: the question must match the documents by an exact ID, by closeness (cutoff 1.75), or by enough "
               "shared keywords. If not, the app says it could not find the answer and does not call the model.",
               "Choosing the text: small documents (up to 60,000 characters, or 200,000 for counting and list questions) are given "
               "to the model in full, so no row can be missed. Larger documents use the combined search: exact IDs first, then "
               "meaning and keywords merged (6 chunks, or 15 for counting). For a follow-up, the previous question is searched too.",
               "For counting, totals and lists over tables, the model only writes a small JSON query, and Python works out the exact result.",
               "Otherwise Gemini gets the question, the last three exchanges and the text. It is told to treat the text as data, "
               "answer only from it and give the source.",
               "The answer, the time taken and the passages used are shown."])
s += [P("The summary and the tone analysis send only a limited part of the text (the first 100,000 and 30,000 characters) to "
        "Gemini, which keeps their cost bounded."),
      P("4.5 Guardrails and Safety", H2),
      P("An early review showed that my only protection was one sentence in the prompt asking the model to use the text only. A "
        "model can ignore that. So I added a guardrail module, so that safety does not depend on the model obeying a prompt."),
      table([["Guardrail", "What it does"],
             ["Upload limits", "At most 10 files, 25 MB per file and 60 MB in total. Otherwise a clear error."],
             ["Unreadable files", "Scanned or damaged files give a friendly message instead of a crash."],
             ["Question checks", "Empty questions and questions over 1000 characters are rejected."],
             ["Relevance check", "A question must match by exact ID, by closeness, or by enough shared keywords. If not, the app says "
              "\"not found\" and does not call the AI."],
             ["Protection from hidden instructions", "Document text is marked as untrusted data, and the model is told not to obey it."],
             ["Exact calculation", "The table query is plain data, never code, so nothing the model writes is run."],
             ["Request limit", "50 AI requests per session, shared by chat, summary and analysis."],
             ["Time limit", "Each model try stops after 40 seconds, and a whole answer after 90 seconds."],
             ["Safe errors", "Raw errors are kept in the server log. Users see short, simple messages."]], [1.2, 3]),
      Spacer(1, 6),
      P("Vague questions such as \"explain in brief\" match no single chunk well. So questions that clearly ask about the whole "
        "document (for example with \"explain\", \"summarize\" or \"overview\") are allowed through. Off-topic questions are "
        "still refused."),
      P("4.6 The Screen", H2),
      P("I redesigned the screen as a clean chat app. The sidebar has the file uploader, a Re-index button, a library panel "
        "(status, number of files, chunks and words, and file names) and a New chat button. The main area has three tabs: Chat, "
        "Summarizer, and Sentiment and Intent. Files are indexed automatically when added. The chat tab starts with a welcome "
        "screen and suggested questions. Answers appear in chat bubbles with the source, the time taken and a panel of the "
        "passages used, and the chat can be downloaded. The theme follows the system light or dark setting."),
      P("Figure 4.1 shows the app before any file is added. Figure 4.2 shows the live app after a PDF of student shortage cases "
        "(1 file, 53 chunks, 7,888 words) was added and I clicked \"Summarize this document\". The app read the whole document, "
        "named the source file and pages, and answered in 2.18 seconds. Figures 4.3 and 4.4 show an earlier version of the screen."),
      figure(IMG / "fig_new_ui.png", "Figure 4.1: The current IntelliAssist AI screen before any file is added."),
      figure(IMG / "app_answer_c.png", "Figure 4.2: The live app after indexing a PDF: the library panel, the answer, its source "
             "and the time taken (2.18 s)."),
      figure(IMG / "fig_old_a.png", "Figure 4.3: An earlier version of the screen after indexing a PDF (the LeetCode 10-Problem "
             "Reference Sheet, 7 chunks, 927 words)."),
      figure(IMG / "fig_old_b.png", "Figure 4.4: The earlier version's answer with its source, the time taken (120.6 s, when four "
             "models timed out; see Section 6.4) and the passages panel."),
      P("4.7 Settings", H2),
      P("All settings are in config.py: chunk size and overlap, how many candidates each search proposes (20), how many chunks to "
        "send for large documents (6, or 15 for counting), the size limits for sending a whole document, how many past exchanges "
        "to remember (3), the relevance cutoff (1.75), the keyword threshold (0.5), upload and question limits, the request limit "
        "(50), the text limits for summary and analysis, the time limit per model (40 seconds), the overall time budget (90 "
        "seconds) and the list of Gemini models. The API key is read from a .env file that is kept out of git."),
      P("4.8 Testing", H2),
      P("There are 37 automated pytest tests. They check reading of text and tables, file and question checks, ID detection, the "
        "relevance rules, the request limit, that error messages do not leak secrets, detection of overview and counting "
        "questions, keyword ranking and rank merging, the exact table queries, the text-choosing and chat-memory logic, and the "
        "reload store. All pass. I also tested the app by hand with PDF files of 172.6 KB, 236 KB and 10.9 MB, ran it without a "
        "browser through Streamlit's test tools, and compared answers with the documents, including counting questions on tables."),
      P("4.9 Responsible Use", H2)]
s += bullets(["Documents are handled in memory. Nothing is written to disk. To survive a page reload, the index is kept in server "
              "memory for at most 3 hours, for at most 5 sessions, under a random id in the page address.",
              "For a normal question the model gets the question, the recent chat and either the matching passages or, for small "
              "documents, the whole text. The summary and analysis tabs send a limited part of the text.",
              "The API key is kept in a .env file outside git, and error messages never show it.",
              "Users should upload only documents they are allowed to share with an outside AI service."])
s += [P("4.10 Limitations", H2)]
s += bullets(["The index lives in server memory. A server restart loses it, and a saved session expires after 3 hours.",
              "Scanned or image-only documents are not supported (no OCR).",
              "The request limit resets when the page is refreshed, and there is no login.",
              "Anyone who has the page address with the session id can bring back that index while it is stored.",
              "The prompt wording reduces, but does not remove, the risk of hidden instructions. There is no filter on the output.",
              "I chose the relevance cutoff using a small sample. It should be tuned again on real documents.",
              "I judged answer quality by reading answers against the documents. I did not run an accuracy benchmark.",
              "The google-generativeai package I use is deprecated. The newer package is google-genai."])
s += [P("4.11 Final Outcome", H2),
      P("IntelliAssist AI is a complete, working app and it is online. It answers questions from uploaded documents with sources, "
        "shows the passages it used, calculates counts and totals exactly, remembers the conversation, refuses to guess when the "
        "documents do not have the answer, and gives summaries and tone analysis. It taught me how to take a RAG prototype and "
        "turn it into a structured, tested and guarded app."),
      PageBreak()]

# ---------------- Chapter 5 ----------------
s += [P("Chapter 5. Weekly Work Log", H1),
      table([["Week", "Main work", "What I learned / result"],
             ["Weeks 1-3<br/>(01 June - 21 June)", "Orientation and basics: how LLMs answer, hallucination, RAG, embeddings and vector search. "
              "Planned the app.", "A basic understanding and vocabulary for the coming weeks."],
             ["Weeks 4-6<br/>(22 June - 12 July)", "Built the first prototype in one Streamlit script: upload, chunking, FAISS index, chat, "
              "summary and sentiment tabs.", "A working RAG pipeline with sources and visible passages."],
             ["Weeks 7-9<br/>(13 July - 02 August)", "Split the script into modules and wrote the first automated tests.",
              "How to keep logic apart from the screen, and how to test it."],
             ["Weeks 10-11<br/>(03 August - 16 August)", "Added the guardrails: upload limits, question checks, relevance check, protection "
              "from hidden instructions, request limit and safe errors. Chose the relevance cutoff.",
              "How to make a system refuse instead of guess, and to pick limits from measurements."],
             ["Weeks 12-13<br/>(17 August - 31 August)", "Ran the app on real PDFs and fixed the faults: model fallback, timeouts, chat layout. "
              "Wrote the report and presentation.", "How to debug from evidence, and to document and present my work."],
             ["After the internship<br/>(September - December 2026)", "Made answers more accurate: better search, reading small documents in "
              "full, exact table answers and chat memory. Redesigned the screen, added automatic indexing, a dark theme and reload "
              "recovery, put the app online, grew the tests to 37 and updated the documents.",
              "Accuracy comes from measuring failures on real data. Exact tasks like counting belong in code, not in the model."]],
            [1.15, 3, 2.2]),
      P("5.1 Typical Activities", H2)]
s += bullets(["Studying RAG, embeddings and FAISS, and noting what each taught me.",
              "Writing Python code for loading documents, searching, prompts and the Gemini client.",
              "Measuring distances between questions and passages to choose the relevance cutoff.",
              "Testing the app with real PDFs and reproducing every failure before fixing it.",
              "Writing automated tests and documentation.", "Discussing progress with my mentor."])
s.append(PageBreak())

# ---------------- Chapter 6 ----------------
s += [P("Chapter 6. Challenges Faced", H1), P("6.1 A New Field", H2),
      P("RAG and vector search were new to me. I learned the ideas first, built a small prototype and measured what it did before "
        "adding features."),
      P("6.2 Choosing the Relevance Cutoff", H2),
      P("If the cutoff is too strict, good questions are refused. If it is too loose, the app answers questions the documents do "
        "not cover. I measured on-topic, vague and off-topic questions (Figure 3.1) and set the cutoff at 1.75. Vague questions "
        "could not be told apart from off-topic ones by score, so questions that clearly ask about the whole document are let "
        "through. Later, questions with a name or an ID were wrongly refused, because embeddings handle such words badly. I added "
        "the exact-ID and keyword signals, so a question counts as on-topic if its words really appear in the documents."),
      P("6.3 Model Availability and Quota", H2),
      P("Users saw an error saying that the TEXT response type is not supported and only AUDIO is accepted (Figure 6.1). I listed "
        "the models my key could use and tried each one. The main models gave quota errors (429) or had been retired (404). "
        "The last-resort fallback then picked the first model that could generate content, which was a text-to-speech model. I "
        "updated the model list and made the fallback skip models that cannot write text (tts, image, audio and similar) and try "
        "the rest."),
      figure(IMG / "fig_tts_error.png", "Figure 6.1: The error shown when the fallback chose a text-to-speech model."),
      P("6.4 Slow Answers", H2),
      P("One answer took about 35 seconds. Timing each model showed that one model hung until its deadline, the app had no time "
        "limit, and models with no quota were tried first. I added a time limit per request and moved the reliable model up. A "
        "direct call then took about 3 seconds. Later the larger models stopped giving quick quota errors and instead timed out "
        "(error 504). One answer took 120.6 seconds (Figure 4.4): four models each waited 30 seconds before the lite model "
        "answered. I put the reliable model first. Once answers started to include whole documents, I raised the per-model limit "
        "to 40 seconds and added an overall budget of 90 seconds, so a chain of failing models can never take minutes."),
      P("6.5 Duplicated Chat Layout", H2),
      P("While waiting for an answer, the chat tab showed a faded second copy of the page (Figure 6.2). The layout changed between "
        "runs, because the answer was drawn below the input box, so Streamlit showed the old layout under the new one. I changed "
        "the flow: store the question, rerun, and make the answer in a fixed place. The new screen also keeps the same number of "
        "top-level elements on every run, for the same reason."),
      figure(IMG / "fig_dup_layout.png", "Figure 6.2: The faded copy of the page shown while an answer was being made (outlined in green)."),
      P("6.6 Wrong Counts and Missed Rows", H2),
      P("On documents with tables, such as a list of students with several rows per person, the model miscounted, missed rows "
        "that were not in the retrieved chunks, and could not count each person once. Retrieving more chunks only helped a "
        "little. I made three changes. Small documents are now given to the model in full. The search now finds exact IDs and "
        "keywords as well as meaning. And for counting, totals, averages and filtered lists, the model only turns the question "
        "into a JSON query (filters, the column to count once, the operation), and Python works out the exact result. The query "
        "is only data, so nothing the model writes is run."),
      P("6.7 Old Server, Old Uploader and a Hidden Bug", H2),
      P("One fix did not show in the browser because the running server still had the old code. Restarting it solved this. In "
        "another case, a pattern meant to detect overview questions never matched, because a word-boundary mark had been saved as "
        "a backspace character. Unit tests and sample questions found it, and I rebuilt the pattern. After a reload or a server "
        "restart, the browser could also keep showing an uploaded file that the new session never received. I gave each session "
        "its own uploader id, and added a way to bring back the index named in the page address after a reload."),
      P("6.8 Managing Time", H2),
      P("Learning a new field while also building, testing and documenting a project in a short time needed planning. Learning the "
        "basics first, building a prototype, and only then adding structure, guardrails and accuracy work helped me finish."),
      P("6.9 Using Outside AI Services Responsibly", H2),
      P("Uploaded documents can be private. I limited what is sent to the model, kept the API key out of the code, and made sure "
        "error messages do not show internal details."), PageBreak()]

# ---------------- Chapters 7-9 ----------------
s += [P("Chapter 7. Skills Developed", H1), P("7.1 Technical Skills", H2)]
s += bullets(["Python, and organising a project as a package.", "Building a web app with Streamlit.",
              "Using LangChain text splitters, FAISS, BM25 and sentence embeddings.",
              "Using the Google Gemini API with fallbacks, time limits and a time budget.",
              "Writing prompts for grounded, cited answers, and for turning a question into a structured query.",
              "Writing automated tests with pytest.", "Using environment variables for settings, and Git for version control."])
s += [P("7.2 AI and NLP Skills", H2)]
s += bullets(["Understanding RAG and where it falls short.",
              "Choosing chunk size, overlap and how much to retrieve; combining meaning search and keyword search.",
              "Reading distance scores and choosing a relevance cutoff from measurements.",
              "Knowing when not to use the model: exact counting and lookups are done by code.",
              "Designing guardrails: input limits, relevance checks, protection from hidden instructions and request limits.",
              "Judging answer quality against the sources."])
s += [P("7.3 Professional Skills", H2)]
s += bullets(["Learning with the guidance of a mentor.", "Debugging from evidence: reproduce, find the cause, fix, check.",
              "Managing time.", "Documentation, report writing and presenting.", "Self-learning and consistency."])
s += [PageBreak(), P("Chapter 8. Learning Outcomes", H1), P("8.1 Academic Ideas I Used", H2),
      P("I used what I learned in my course, such as programming, data structures, mathematics and problem solving, in a real "
        "project. Ideas like vectors, distances, thresholds, ranking and counting became much clearer when I used them to build "
        "and tune the search."),
      P("8.2 Industry Exposure", H2),
      P("I learned that a working demo is only the start. A reliable AI app also needs a clear structure, tests, limits on cost "
        "and input, honest behaviour when it does not know, and safe handling of errors and secrets. I also saw that hosted AI "
        "services can fail because of quota, retired models and slow replies, and the app must handle this."),
      P("8.3 Good Practices I Learned", H2)]
s += bullets(["Base answers on retrieved text and show the sources.", "Make the app say \"not found\" instead of guessing.",
              "Treat document text as untrusted input to the model.",
              "Do exact work (counting, totals) in code, and let the model only translate the question.",
              "Use limits and time limits to control cost and input.",
              "Keep secrets in environment files and never show raw errors to users.",
              "Keep logic apart from the screen and test the logic.",
              "Measure before choosing a limit, and reproduce a bug before fixing it."])
s += [P("8.4 Professional Ethics", H2),
      P("AI tools must be used responsibly. I used only documents I was allowed to use, was careful about what is sent to an "
        "outside service, and have been honest about the limits of the app, including that I have not yet run an accuracy "
        "benchmark."),
      P("8.5 Career Insights", H2),
      P("The internship made me more interested in applied AI and showed me what to learn next: testing AI systems, deployment, "
        "and the security of LLM apps."),
      PageBreak(), P("Chapter 9. Self-Assessment", H1), P("9.1 Strengths", H2)]
s += bullets(["Interest in AI and willingness to learn.", "Following my mentor's guidance and using it.",
              "Not stopping in debugging until I find the cause.", "Curiosity about how systems work and how they fail.",
              "Explaining my work clearly in writing."])
s += [P("9.2 Areas to Improve", H2)]
s += bullets(["Testing AI systems with labelled question sets and numbers.", "Deployment, containers and continuous integration.",
              "Deeper retrieval methods, such as re-ranking with a second model.",
              "Security of LLM apps beyond basic protection.", "Reading scanned documents with OCR.",
              "Permanent storage and user accounts."])
s += [P("9.3 Reflection", H2),
      P("Before this internship I had used AI chatbots but had never built an app around one. During the internship I learned how "
        "retrieval makes answers checkable, built a working tool of my own, and saw how much extra work it takes to make it "
        "reliable."),
      P("The biggest lesson was that a good AI app needs good retrieval, honest behaviour when unsure, careful engineering and "
        "constant testing. Reproducing each failure before fixing it saved time and gave results I could check."), PageBreak()]

# ---------------- Chapter 10 ----------------
s += [P("Chapter 10. Conclusion and Future Scope", H1), P("10.1 Conclusion", H2),
      P("My internship at Launched Global, Bangalore, Karnataka, from 01 June 2026 to 31 August 2026, was a practical first step "
        "into building apps on large language models. I learned the basics with my mentor, Shruti Ganta, and built IntelliAssist "
        "AI, a document assistant with sources, summaries and tone analysis. I split it into tested modules, added guardrails, and "
        "fixed real faults I found while running it. Afterwards I improved its accuracy with better search, exact table answers "
        "and chat memory, redesigned the screen, and put it online. The completion certificate describes me as a keen and "
        "enthusiastic candidate."),
      P("The internship helped me connect classroom learning with a real project and gave me a clear direction for my studies."),
      P("10.2 Future Scope", H2)]
s += bullets(["A permanent store and separate document collections for each user, with login.",
              "OCR for scanned PDFs, and more file types.", "A second model to re-rank the search results.",
              "A set of labelled questions to measure search quality, counting accuracy and answer correctness.",
              "Summaries that cover very long documents completely.",
              "Showing answers as they are being written.",
              "Docker, continuous integration, better logging and a move to the google-genai SDK."])
s += [P("10.3 Recommendations", H2)]
s += bullets(["Keep limits configurable so they can be tuned for different documents.",
              "Always show the sources of an AI answer.", "Treat uploaded text as untrusted input.",
              "Use code, not the model, for counting and exact lookups.", "Test every guardrail with automated tests.",
              "Use outside AI services only with documents you are allowed to share."])
s += [P("10.4 Career Plans", H2),
      P("I plan to keep learning applied AI by improving this project, learning to test LLM systems properly, and working on more "
        "projects. I also hope to do more internships and certifications during my degree."),
      PageBreak(), Spacer(1, 55 * mm), cert]

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=22 * mm, bottomMargin=24 * mm,
                        title="Internship Report - IntelliAssist AI", author="Srijan Sourav", subject="Internship report, SMVDU")
doc.build(s, onFirstPage=on_page, onLaterPages=on_page)
print("built", OUT)
