from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List, Dict
from backend.app.config import *

# Initialize local embedding model
model = SentenceTransformer(EMBEDDING_MODEL)

def chunk_document(content: str, chunk_size: int = 1000, overlap: int = 150) -> List[Dict]:
    """Split document into semantic chunks with metadata"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    
    chunks = splitter.split_text(content)
    
    chunked_docs = []
    for i, chunk in enumerate(chunks):
        lines = chunk.strip().split('\n')
        potential_header = lines[0] if len(lines[0]) < 100 else f"Section {i+1}"
        
        chunked_docs.append({
            "text": chunk,
            "chunk_id": i,
            "metadata": {
                "source_segment": potential_header,
                "index": i,
                "total": len(chunks)
            }
        })
    
    return chunked_docs

def generate_embeddings(texts: List[str]) -> List[List[float]]:
    """Generate embeddings for a list of strings using local SentenceTransformer"""
    try:
        embeddings = model.encode(texts)
        return embeddings.tolist()
    except Exception as e:
        raise Exception(f"Failed to generate embeddings with Hugging Face: {str(e)}")

def get_query_embedding(query: str) -> List[float]:
    """Generate embedding for a single query string using local SentenceTransformer"""
    try:
        embedding = model.encode([query])[0]
        return embedding.tolist()
    except Exception as e:
        raise Exception(f"Failed to generate query embedding with Hugging Face: {str(e)}")
