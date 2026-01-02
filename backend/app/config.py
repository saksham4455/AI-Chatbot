import os
from dotenv import load_dotenv

load_dotenv()

HF_API_TOKEN = os.getenv("HF_API_TOKEN")
API_KEY = os.getenv("API_KEY", HF_API_TOKEN) # Fallback to HF_API_TOKEN if API_KEY not set

CHROMA_PERSIST_DIRECTORY = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
COLLECTION_NAME = "google_doc_chunks"

# LLM Configuration
USE_LOCAL_LLM = os.getenv("USE_LOCAL_LLM", "true").lower() == "true"
LOCAL_LLM_URL = os.getenv("LOCAL_LLM_URL", "http://localhost:11434/api/generate")
LOCAL_LLM_MODEL = os.getenv("LOCAL_LLM_MODEL", "llama3.2")

# Remote API Configuration (Tier 1) - Defaulting to Zhipu AI but configurable
REMOTE_API_BASE = os.getenv("REMOTE_API_BASE", "https://open.bigmodel.cn/api/paas/v4/")
REMOTE_API_MODEL = os.getenv("REMOTE_API_MODEL", "glm-4-flash")

# Hugging Face Models (Legacy or specific tasks)
EMBEDDING_MODEL = "all-MiniLM-L6-v2" # Local model
LLM_MODEL = os.getenv("LLM_MODEL", "mistralai/Mistral-7B-Instruct-v0.2") # Inference API model

CONVERSATION_HISTORY_LIMIT = 5
