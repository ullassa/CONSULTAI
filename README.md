# 🤖 ConsultAI - Advanced Document & Chat Assistant

**ConsultAI** is a sophisticated Retrieval-Augmented Generation (RAG) chatbot with dual functionality:
- **📄 PDF Document Assistant**: Upload documents and ask questions about their content
- **💬 General AI Chat**: Ask any questions using free AI APIs (Groq, HuggingFace, Ollama)

![ConsultAI Demo](https://img.shields.io/badge/Status-Production%20Ready-green)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Latest-red)

## 🚀 Features

### 📄 PDF Document Mode
- **Multi-format Support**: PDF and TXT file uploads
- **Smart Text Extraction**: Uses PyPDF2 and pdfplumber
- **Intelligent Chunking**: 800-character chunks with 200-character overlap
- **Advanced Retrieval**: TF-IDF with sentence-level scoring
- **Source Citations**: Shows supporting passages with confidence scores
- **Conversation History**: Persistent chat logs in SQLite

### 💬 General Chat Mode
- **Multiple AI APIs**: Groq (fastest), HuggingFace, Ollama
- **Automatic Fallback**: Tries APIs in order of preference
- **Free API Support**: No subscription required
- **Local Option**: Ollama for completely offline usage
- **API Status Dashboard**: Real-time status of all configured APIs

### 🎯 Smart Response System
- **Query Classification**: Automatically detects factual vs explanatory questions
- **Hybrid Responses**: Combines document content with general knowledge
- **Deduplication**: Avoids redundant content in responses
- **Contextual Answers**: Tailored responses based on query type

## 📦 Installation

### Prerequisites
- Python 3.8+
- Git

### Quick Setup
```bash
# Clone the repository
git clone https://github.com/ullassa/CONSULTAI.git
cd CONSULTAI

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

## 🔧 API Configuration (Optional)

To enable general AI chat, configure at least one API:

### Option 1: Groq API (Recommended - Fastest)
1. Get free API key: https://console.groq.com/
2. Copy `.env.example` to `.env`
3. Add: `GROQ_API_KEY=your_key_here`

### Option 2: HuggingFace API
1. Get free token: https://huggingface.co/settings/tokens
2. Add to `.env`: `HF_API_KEY=your_token_here`

### Option 3: Ollama (Local - No API needed)
1. Install: https://ollama.ai/
2. Run: `ollama pull llama3.2:1b`
3. Start Ollama service

## 🎮 Usage

### PDF Document Assistant
1. Click **"📄 PDF Document Assistant"**
2. Upload PDF or TXT files
3. Ask questions about the content
4. View answers with source citations

### General AI Chat
1. Click **"💬 General AI Chat"**
2. Ask any questions
3. Get AI-powered responses
4. Works with or without document context

### Example Queries

**PDF-based (Document Mode):**
```
"What are the key features of Java?"
"Explain inheritance from this document"
"Summarize the main concepts"
```

**General Knowledge (Chat Mode):**
```
"What is machine learning?"
"How does blockchain work?"
"Explain quantum computing"
```

**Hybrid (Best of both):**
```
"Compare Java features with Python"
"How does this approach differ from industry standards?"
```

## 🏗️ Project Structure

```
ConsultAI/
├── app.py                 # Main Streamlit application (dual-mode UI)
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── API_SETUP.md          # Detailed API setup guide
├── consultai/            # Core package
│   ├── __init__.py       # Package initialization
│   ├── ingestion.py      # PDF/TXT processing & chunking
│   ├── retriever.py      # TF-IDF based document retrieval
│   ├── chat.py           # Smart answer composition
│   ├── api_client.py     # Multi-API client (Groq/HF/Ollama)
│   ├── db.py            # SQLite conversation storage
│   └── utils.py         # Utility functions
├── data/                # Sample documents
└── conversations.db     # Chat history (auto-created)
```

## 🔧 Technical Details

### Core Technologies
- **Frontend**: Streamlit with custom dual-mode interface
- **Retrieval**: TF-IDF vectorization with scikit-learn
- **Document Processing**: PyPDF2, pdfplumber for text extraction
- **Database**: SQLite for conversation persistence
- **APIs**: Multi-provider support (Groq, HuggingFace, Ollama)

### Advanced Features
- **Sentence-level Scoring**: Enhanced precision in retrieval
- **Query Intent Recognition**: Factual vs explanatory classification
- **Adaptive Responses**: Document-based or API-based depending on content
- **Real-time API Status**: Dashboard showing service availability
- **Graceful Degradation**: Works without API configuration

## 🚀 Deployment Options

### Local Development
```bash
streamlit run app.py
```

### Docker Deployment
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Cloud Platforms
- **Streamlit Cloud**: Direct GitHub integration
- **Heroku**: Web app deployment
- **AWS/GCP/Azure**: Container or serverless deployment

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Streamlit** for the amazing web app framework
- **scikit-learn** for TF-IDF implementation
- **Groq** for fast and generous free API
- **HuggingFace** for democratizing AI access
- **Ollama** for local AI model hosting

## 📧 Support

- **Issues**: https://github.com/ullassa/CONSULTAI/issues
- **Discussions**: https://github.com/ullassa/CONSULTAI/discussions

---

**⭐ Star this repository if you find it useful!**