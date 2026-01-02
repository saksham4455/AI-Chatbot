# ⚠️ Project Status: Setup Required

> **IMPORTANT NOTE**: Currently, this chatbot may not function as expected on all local environments due to high resource requirements for local models options.
> - **Issue**: The local model integration requires significant system resources (RAM/GPU) which might exceed standard laptop capabilities.
> - **Solution**: For best performance, **enable the API configuration** in the `.env` file. The system is designed to work smoothly once a valid API key (e.g., Zhipu AI, OpenAI-compatible) is provided.
> - **Cleanup**: Unused files and caches are being cleaned up to streamline the project.

# AI Doc Chatbot - 3-Tier RAG System

A powerful AI Chatbot that interacts with your Google Documents using a sophisticated 3-tier response logic. It combines local document retrieval (RAG) with internet search and local model fallbacks.

## 🚀 Key Features

- **Google Doc Ingestion**: Seamlessly fetch and process content from public Google Docs.
- **RAG (Retrieval Augmented Generation)**: Uses ChromaDB to find the most relevant parts of your documents to answer questions.
- **Internet Integration**: If the documentation doesn't have the answer, the AI automatically searches the web.
- **3-Tier LLM Architecture**:
    1.  **Tier 1 (Remote API)**: Primary response tier using high-performance APIs (supported: Zhipu AI, SiliconFlow, or any OpenAI-compatible endpoint).
    2.  **Tier 2 (Internet Search)**: Fallback to DuckDuckGo search for real-time information.
    3.  **Tier 3 (Local LLM)**: Ultimate fallback using **Ollama** (Llama 3.2) for private, offline processing.

## 🏗️ Architecture

### Backend (FastAPI)
- **Framework**: FastAPI for high-performance async API endpoints.
- **Vector Database**: **ChromaDB** for storing document embeddings.
- **Embeddings**: `sentence-transformers/all-MiniLM-L6-v2` (runs locally).
- **LLM Logic**: Custom tiered routing in `backend/app/llm.py`.

### Frontend (React + Vite)
- **Modern UI**: Clean, responsive chat interface with document ingestion tools.
- **Tech Stack**: React, Vite, TailwindCSS (optional components).

## 🛠️ Setup & Installation

### 1. Prerequisites
- Python 3.9+
- Node.js & npm
- [Ollama](https://ollama.com/) (for Tier 3 functionality)

### 2. Environment Configuration
Create a `.env` file in the root directory:

```env
# Tier 1 API Key (e.g., Zhipu AI)
API_KEY="your_api_key_here"

# Vector Store Path
CHROMA_PERSIST_DIRECTORY=./chroma_db

# Local LLM (Ollama) Settings
USE_LOCAL_LLM=true
LOCAL_LLM_MODEL=llama3.2
```

### 3. Run the Project

**Start Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload
```

**Start Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 📖 How it Works (3-Tier Logic)

When you ask a question, the system:
1.  **Retrieves** the top 5 relevant chunks from your ingested documents.
2.  **Attempts Tier 1**: Asks the Remote API to answer using those chunks.
3.  **Falls back to Tier 2**: If the chunks don't have the info, it performs an internet search and asks the API to summarize findings.
4.  **Falls back to Tier 3**: If the API is down or unavailable, it uses your local **Ollama** instance to generate a response from the documents or search results.

---
*Created for Advanced Agentic Coding - Project Shutdown Phase*
