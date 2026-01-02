import chromadb
from chromadb.config import Settings
from typing import List, Dict
import os
from backend.app.config import *

class VectorStore:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VectorStore, cls).__new__(cls)
            # persistent client for ChromaDB
            cls._instance.client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIRECTORY)
            cls._instance.collection = cls._instance.client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"}
            )
        return cls._instance

    def add_documents(self, chunks: List[Dict], embeddings: List[List[float]], doc_id: str):
        """Store document chunks with embeddings and metadata"""
        # Add doc_id to each chunk's metadata
        for chunk in chunks:
            chunk["metadata"]["doc_id"] = doc_id
        
        self.collection.add(
            embeddings=embeddings,
            documents=[chunk["text"] for chunk in chunks],
            metadatas=[chunk["metadata"] for chunk in chunks],
            ids=[f"{doc_id}_chunk_{chunk['chunk_id']}" for chunk in chunks]
        )

    def search(self, query_embedding: List[float], top_k: int = 5) -> List[Dict]:
        """Retrieve top-k relevant chunks from the vector store"""
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        formatted_results = []
        if results["documents"]:
            for i in range(len(results["documents"][0])):
                formatted_results.append({
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "id": results["ids"][0][i]
                })
        
        return formatted_results
