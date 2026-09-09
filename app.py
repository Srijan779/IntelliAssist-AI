import streamlit as st
import os
from dotenv import load_dotenv

# Document readers
from pypdf import PdfReader
import docx

# LangChain and Vector store
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import google.generativeai as genai

# Load environment variables from .env silently
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY", "")

st.set_page_config(page_title="IntelliAssist AI", page_icon="📄", layout="wide")

st.title("📄 IntelliAssist AI: Smart Document AI Assistant")
st.write("Upload documents (PDF, TXT, DOCX) to chat, summarize, and extract insights.")

# Sidebar (API key input completely removed for security)
with st.sidebar:
    st.header("📂 Document Upload")
    
    uploaded_files = st.file_uploader(
        "Choose PDF, TXT, or DOCX files", 
        type=["pdf", "txt", "docx"], 
        accept_multiple_files=True
    )
    
    process_btn = st.button("Process Documents", type="primary")

# Initialize session state variables
if "vector_db" not in st.session_state:
    st.session_state.vector_db = None
if "all_text" not in st.session_state:
    st.session_state.all_text = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Helper function to extract text
def extract_text_from_file(file):
    extracted_text = ""
    file_name = file.name
    
    if file_name.endswith(".pdf"):
        pdf_reader = PdfReader(file)
        for i, page in enumerate(pdf_reader.pages):
            page_content = page.extract_text()
            if page_content:
                extracted_text += f"\n[Document: {file_name} | Page {i+1}]\n" + page_content
                
    elif file_name.endswith(".docx"):
        doc = docx.Document(file)
        extracted_text += f"\n[Document: {file_name}]\n"
        for paragraph in doc.paragraphs:
            if paragraph.text:
                extracted_text += paragraph.text + "\n"
                
    elif file_name.endswith(".txt"):
        extracted_text += f"\n[Document: {file_name}]\n"
        extracted_text += file.read().decode("utf-8", errors="ignore")
        
    return extracted_text

# Caching the embedding model
@st.cache_resource
def get_embedding_model():
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Robust Gemini API caller targeting the latest active flash endpoints
def ask_gemini(prompt_text):
    if not API_KEY:
        return "⚠️ Error: GEMINI_API_KEY not found in .env file. Please check your .env file."
        
    genai.configure(api_key=API_KEY)
    
    # Priority list starting with currently active models
    models_to_try = [
        "gemini-3.6-flash",
        "gemini-3.7-flash",
        "gemini-3.5-flash",
        "gemini-2.0-flash",
        "gemini-pro"
    ]
    
    for model_name in models_to_try:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt_text)
            if response and response.text:
                return response.text
        except Exception:
            continue
            
    # Fallback to dynamically discover available text model for this key
    try:
        for m in genai.list_models():
            if "generateContent" in m.supported_generation_methods:
                model = genai.GenerativeModel(m.name)
                response = model.generate_content(prompt_text)
                return response.text
    except Exception as e:
        return f"Error contacting Gemini API: {str(e)}"

    return "No compatible Gemini model found for this key."

# Processing pipeline
if process_btn:
    if not uploaded_files:
        st.warning("Please upload at least one document.")
    else:
        with st.spinner("Extracting text and building vector database..."):
            combined_text = ""
            for uploaded_file in uploaded_files:
                combined_text += extract_text_from_file(uploaded_file) + "\n\n"
            
            st.session_state.all_text = combined_text

            # 1. Text chunking
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=150
            )
            chunks = text_splitter.split_text(combined_text)

            # 2. Embedding generation & Vector Store
            embedding_model = get_embedding_model()
            vector_db = FAISS.from_texts(chunks, embedding=embedding_model)
            st.session_state.vector_db = vector_db
            
            st.success(f"Success! Processed {len(uploaded_files)} file(s) into {len(chunks)} chunks.")

# Dashboard Tabs
tab1, tab2, tab3 = st.tabs(["💬 Document Chatbot", "📝 Text Summarizer", "📊 Sentiment & Intent Analysis"])

# TAB 1: RAG Chatbot
with tab1:
    st.subheader("Chat with your Documents")
    
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            
    user_question = st.chat_input("Ask a question about your uploaded documents...")
    
    if user_question:
        st.session_state.chat_history.append({"role": "user", "content": user_question})
        with st.chat_message("user"):
            st.write(user_question)
            
        if st.session_state.vector_db is None:
            reply = "Please upload and process your documents in the sidebar first."
            with st.chat_message("assistant"):
                st.write(reply)
            st.session_state.chat_history.append({"role": "assistant", "content": reply})
        else:
            with st.chat_message("assistant"):
                with st.spinner("Searching document context and generating answer..."):
                    # Retrieve top 3 relevant chunks from FAISS
                    docs = st.session_state.vector_db.similarity_search(user_question, k=3)
                    context = "\n\n".join([doc.page_content for doc in docs])
                    
                    rag_prompt = f"""
                    You are an intelligent document assistant named IntelliAssist AI.
                    Answer the question using ONLY the provided context below.
                    Always include a brief 'Source / Citation' line at the end citing the document or page number if available in the text.
                    
                    Context:
                    {context}
                    
                    Question: {user_question}
                    
                    Answer:
                    """
                    
                    bot_answer = ask_gemini(rag_prompt)
                    st.write(bot_answer)
                    st.session_state.chat_history.append({"role": "assistant", "content": bot_answer})

# TAB 2: Text Summarization
with tab2:
    st.subheader("Automated Document Summarizer")
    if not st.session_state.all_text:
        st.info("Upload and process documents to generate a summary.")
    else:
        summary_style = st.selectbox(
            "Select Summary Format:",
            ["Key Bullet Points", "Short Executive Summary", "Detailed Section-by-Section Summary"]
        )
        
        if st.button("Generate Summary"):
            with st.spinner("Generating summary via Gemini..."):
                sample_text = st.session_state.all_text[:8000]
                summarize_prompt = f"Please provide a {summary_style} of the following document text:\n\n{sample_text}"
                summary_output = ask_gemini(summarize_prompt)
                st.write(summary_output)

# TAB 3: Sentiment & Intent Analysis
with tab3:
    st.subheader("NLP Sentiment & Intent Analysis")
    if not st.session_state.all_text:
        st.info("Upload and process documents to analyze sentiment and communication intent.")
    else:
        if st.button("Analyze Document Tone & Intent"):
            with st.spinner("Analyzing document semantics..."):
                sample_text = st.session_state.all_text[:6000]
                analysis_prompt = f"""
                Analyze the following document extract and provide:
                1. Overall Sentiment (Positive / Neutral / Negative / Formal / Urgent) with a 1-sentence reason.
                2. Communication Intent (e.g., Informational, Academic, Request, Policy/Contract).
                3. Top 5 Key Themes or Topics mentioned.
                
                Text:
                {sample_text}
                """
                analysis_output = ask_gemini(analysis_prompt)
                st.write(analysis_output)