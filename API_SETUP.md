# 🚀 Free API Setup Guide

## Quick Setup (Choose ONE option)

### Option 1: Groq API (Recommended - Fastest)
1. Go to https://console.groq.com/
2. Sign up for free account
3. Create API key 
4. Copy `.env.example` to `.env`
5. Add your key: `GROQ_API_KEY=your_key_here`

### Option 2: Hugging Face API  
1. Go to https://huggingface.co/settings/tokens
2. Create free account
3. Generate access token
4. Add to `.env`: `HF_API_KEY=your_token_here`

### Option 3: Ollama (Local - No API needed)
1. Install from https://ollama.ai/
2. Run: `ollama pull llama3.2:1b`
3. Start Ollama service
4. No configuration needed!

## How It Works

### With API Keys:
- **PDF questions** → Answered from your documents
- **General questions** → Answered by AI API
- **Mixed questions** → Combines both sources

### Without API Keys:
- **PDF questions** → Answered from your documents  
- **General questions** → Fallback message with setup instructions

## Example Queries

**PDF-based (works without API):**
- "What are Java features?"
- "Explain inheritance from this document"

**General knowledge (needs API):**
- "What is Python?"
- "How does machine learning work?"
- "Explain quantum computing"

**Mixed (uses both):**
- "Compare Java (from PDF) with Python"
- "How does this document's approach differ from industry standards?"