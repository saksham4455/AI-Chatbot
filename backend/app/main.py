from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import uuid

from backend.app.ingestion import fetch_google_doc
from backend.app.embeddings import chunk_document, generate_embeddings, get_query_embedding
from backend.app.vector_store import VectorStore
from backend.app.llm import rephrase_query, generate_answer

app = FastAPI(title="AI Doc Chatbot API")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for conversations (Use Redis/DB for production)
conversations: Dict[str, List[Dict]] = {}

class IngestRequest(BaseModel):
    url: str

class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None

@app.post("/ingest")
async def ingest_doc(request: IngestRequest):
    try:
        # 1. Fetch
        doc_data = fetch_google_doc(request.url)
        
        # 2. Chunk
        chunks = chunk_document(doc_data["content"])
        
        # 3. Embed
        embeddings = generate_embeddings([c["text"] for c in chunks])
        
        # 4. Store
        vs = VectorStore()
        vs.add_documents(chunks, embeddings, doc_data["doc_id"])
        
        return {
            "message": "Document ingested successfully",
            "doc_id": doc_data["doc_id"],
            "chunks": len(chunks)
        }
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        session_id = request.session_id or str(uuid.uuid4())
        history = conversations.get(session_id, [])
        
        # 1. Rephrase query based on history
        standalone_query = rephrase_query(request.query, history)
        
        # 2. Get query embedding
        query_embedding = get_query_embedding(standalone_query)
        
        # 3. Retrieve relevant chunks
        vs = VectorStore()
        relevant_chunks = vs.search(query_embedding, top_k=5)
        
        if not relevant_chunks:
            return {
                "answer": "The document hasn't been ingested yet or is empty. Please provide a Google Doc link first.",
                "session_id": session_id,
                "sources": []
            }
        
        # 4. Generate answer
        answer = generate_answer(standalone_query, relevant_chunks, history)
        
        # 5. Update history
        history.append({"role": "user", "content": request.query})
        history.append({"role": "assistant", "content": answer})
        conversations[session_id] = history[-10:] # Keep last 10 messages (5 turns)
        
        return {
            "answer": answer,
            "session_id": session_id,
            "sources": [c["metadata"]["source_segment"] for c in relevant_chunks]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
