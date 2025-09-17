import streamlit as st
import os
from dotenv import load_dotenv
from consultai.ingestion import load_documents
from consultai.retriever import SimpleRetriever
from consultai.chat import compose_answer
from consultai.db import init_db, save_conversation
from consultai.api_client import APIClient

# Load environment variables
load_dotenv()

# Initialize database
init_db()

# Page config
st.set_page_config(
    page_title="ConsultAI",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state
if "mode" not in st.session_state:
    st.session_state.mode = "pdf"
if "retriever" not in st.session_state:
    st.session_state.retriever = SimpleRetriever()
if "pdf_history" not in st.session_state:
    st.session_state.pdf_history = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.title("🤖 ConsultAI — Your AI Assistant")

# Mode Selection
st.markdown("### Choose Your Mode:")
col1, col2 = st.columns(2)

with col1:
    if st.button("📄 PDF Document Assistant", use_container_width=True, type="primary" if st.session_state.mode == "pdf" else "secondary"):
        st.session_state.mode = "pdf"

with col2:
    if st.button("💬 General AI Chat", use_container_width=True, type="primary" if st.session_state.mode == "chat" else "secondary"):
        st.session_state.mode = "chat"

st.markdown("---")

# Mode-specific interface
if st.session_state.mode == "pdf":
    # PDF MODE
    st.markdown("## 📄 PDF Document Assistant")
    st.markdown("*Upload documents and ask questions about their content*")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### 📁 Upload Documents")
        uploaded_files = st.file_uploader(
            "Upload PDFs or Text files", 
            type=["pdf", "txt"], 
            accept_multiple_files=True,
            key="pdf_uploader"
        )
        
        if uploaded_files:
            with st.spinner("Processing documents..."):
                docs = load_documents(uploaded_files)
                st.session_state.retriever.add_documents(docs)
            st.success(f"✅ Loaded {len(docs)} document chunks")
            
            # Show uploaded files
            st.markdown("**Uploaded Files:**")
            for file in uploaded_files:
                st.write(f"• {file.name} ({file.size/1024:.1f} KB)")
        else:
            st.info("👆 Upload documents to start asking questions")
    
    with col2:
        st.markdown("### 💬 Ask Questions About Your Documents")
        
        # Chat interface for PDF mode
        query = st.text_input("Ask a question about your documents:", key="pdf_query", placeholder="e.g., What are the key features mentioned?")
        
        if st.button("Send", key="pdf_send") and query:
            if not uploaded_files:
                st.warning("Please upload documents first!")
            else:
                with st.spinner("Analyzing documents..."):
                    retriever = st.session_state.retriever
                    retrieved = retriever.retrieve(query, top_k=3)
                    answer = compose_answer(query, retrieved)
                    st.session_state.pdf_history.append((query, answer, retrieved))
                    save_conversation(query, answer, [r[0] for r in retrieved])
        
        # Display PDF chat history
        if st.session_state.pdf_history:
            st.markdown("### 📋 Chat History")
            for q, a, ctx in reversed(st.session_state.pdf_history):
                with st.expander(f"Q: {q}", expanded=len(st.session_state.pdf_history) == 1):
                    st.markdown(f"**Answer:** {a}")
                    if ctx:
                        st.markdown("**Sources:**")
                        for i, (passage, pscore, best_sent, sscore) in enumerate(ctx, 1):
                            st.write(f"{i}. {best_sent[:200]}..." if len(best_sent) > 200 else f"{i}. {best_sent}")

else:
    # CHAT MODE
    st.markdown("## 💬 General AI Chat")
    st.markdown("*Ask any questions - powered by free AI APIs*")
    
    # API Status
    api_client = APIClient()
    groq_configured = bool(os.getenv('GROQ_API_KEY'))
    hf_configured = bool(os.getenv('HF_API_KEY'))
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if groq_configured:
            st.success("✅ Groq API Ready")
        else:
            st.error("❌ Groq API Not Configured")
    with col2:
        if hf_configured:
            st.success("✅ HuggingFace API Ready")
        else:
            st.error("❌ HuggingFace API Not Configured")
    with col3:
        # Test Ollama
        try:
            import requests
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            if response.status_code == 200:
                st.success("✅ Ollama Running")
            else:
                st.error("❌ Ollama Not Running")
        except:
            st.error("❌ Ollama Not Available")
    
    if not (groq_configured or hf_configured):
        st.warning("⚠️ No API keys configured. See setup instructions below.")
        with st.expander("🔧 Quick Setup Instructions"):
            st.markdown("""
            **Option 1: Groq (Recommended)**
            1. Get free API key: https://console.groq.com/
            2. Add to `.env` file: `GROQ_API_KEY=your_key_here`
            
            **Option 2: HuggingFace**
            1. Get free token: https://huggingface.co/settings/tokens
            2. Add to `.env` file: `HF_API_KEY=your_token_here`
            
            **Option 3: Ollama (Local)**
            1. Install: https://ollama.ai/
            2. Run: `ollama pull llama3.2:1b`
            """)
    
    # Chat interface for general mode
    col1, col2 = st.columns([3, 1])
    with col1:
        chat_query = st.text_input("Ask me anything:", key="chat_query", placeholder="e.g., What is machine learning?")
    with col2:
        send_chat = st.button("Send", key="chat_send", use_container_width=True)
    
    if send_chat and chat_query:
        with st.spinner("Thinking..."):
            # Use API client directly for general chat
            response = api_client.get_fallback_response(chat_query)
            st.session_state.chat_history.append((chat_query, response))
    
    # Display chat history
    if st.session_state.chat_history:
        st.markdown("### 💭 Chat History")
        for q, a in reversed(st.session_state.chat_history):
            with st.container():
                st.markdown(f"**You:** {q}")
                st.markdown(f"**AI:** {a}")
                st.markdown("---")

# Sidebar info
with st.sidebar:
    st.markdown("### 🎯 Current Mode")
    if st.session_state.mode == "pdf":
        st.info("📄 **PDF Document Mode**\nAsk questions about uploaded documents")
    else:
        st.info("💬 **General Chat Mode**\nAsk any questions using AI APIs")
    
    st.markdown("### 📊 Statistics")
    st.write(f"PDF Conversations: {len(st.session_state.pdf_history)}")
    st.write(f"Chat Messages: {len(st.session_state.chat_history)}")
    
    if st.button("🗑️ Clear All History"):
        st.session_state.pdf_history = []
        st.session_state.chat_history = []
        st.success("History cleared!")
        st.rerun()
