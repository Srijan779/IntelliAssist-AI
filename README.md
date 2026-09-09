Markdown
# IntelliAssist AI: Smart Document AI Assistant

IntelliAssist AI is an end-to-end intelligent document assistant built using Python, Streamlit, LangChain, FAISS, and Google Gemini API. It enables users to upload documents (PDF, TXT, DOCX) and perform contextual Question Answering (with source and page citations), automated document summarization, and NLP sentiment/intent analysis.

## Features
- **Multi-Document Ingestion**: Supports `.pdf`, `.docx`, and `.txt` files.
- **RAG Architecture**: Text chunking with `RecursiveCharacterTextSplitter` and dense semantic vector retrieval.
- **BERT Embeddings**: Uses Hugging Face's `all-MiniLM-L6-v2` transformer model.
- **Contextual Q&A with Citations**: Accurate, grounded answers citing document names and page numbers.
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
├── app.py              # Main Streamlit web application & RAG logic
├── requirements.txt    # Python dependencies
├── .env                # Environment variables (Gemini API Key)
├── .gitignore          # Files ignored by Git (.env, venv/)
└── README.md           # Project documentation

Installation & Setup
1. Clone the Repository
Bash
git clone [https://github.com/](https://github.com/)<YOUR_USERNAME>/IntelliAssist-AI.git
cd IntelliAssist-AI

2. Set Up Virtual Environment  
Bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate

3. Install Dependencies  
Bash
pip install -r requirements.txt

4. Configure API Key
Create a .env file in the root directory and add your Google Gemini API Key:

Plaintext
GEMINI_API_KEY=your_gemini_api_key_here

5. Run the Application
Bash
streamlit run app.py
Open your browser and navigate to http://localhost:8501.

How It Works
Document Upload: Users upload single or multiple documents via the sidebar.

Text Extraction & Chunking: Document text is extracted and divided into 1000-character chunks with 150-character overlap using RecursiveCharacterTextSplitter.

Vector Store: Chunks are embedded using Hugging Face's all-MiniLM-L6-v2 and indexed into an in-memory FAISS database.

Context Retrieval: When a query is asked, FAISS performs cosine similarity search to retrieve the top 3 relevant chunks.

Generation: The retrieved context and question are passed to Google Gemini to formulate a grounded response with source and page citations.