import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import sys
import os

# Add the backend directory to sys.path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app

client = TestClient(app)

def test_health_check():
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

@patch("app.main.fetch_google_doc")
@patch("app.main.generate_embeddings")
@patch("app.main.VectorStore")
def test_ingest_mocked(mock_vs, mock_embeddings, mock_fetch):
    """Test ingestion with mocked dependencies."""
    # Mocking fetch_google_doc
    mock_fetch.return_value = {
        "content": "This is a test document.",
        "doc_id": "test_doc_123"
    }
    
    # Mocking generate_embeddings
    mock_embeddings.return_value = [[0.1] * 768]
    
    # Mocking VectorStore
    mock_vs_instance = MagicMock()
    mock_vs.return_value = mock_vs_instance
    
    response = client.post("/ingest", json={"url": "https://docs.google.com/document/d/test"})
    
    assert response.status_code == 200
    assert response.json()["message"] == "Document ingested successfully"
    assert response.json()["doc_id"] == "test_doc_123"

@patch("app.main.rephrase_query")
@patch("app.main.get_query_embedding")
@patch("app.main.VectorStore")
@patch("app.main.generate_answer")
def test_chat_mocked(mock_gen_answer, mock_vs, mock_get_embedding, mock_rephrase):
    """Test chat with mocked dependencies."""
    # Mocking rephrase_query
    mock_rephrase.return_value = "standalone query"
    
    # Mocking get_query_embedding
    mock_get_embedding.return_value = [0.1] * 768
    
    # Mocking VectorStore search
    mock_vs_instance = MagicMock()
    mock_vs_instance.search.return_value = [
        {"text": "Relevant chunk", "metadata": {"source_segment": "Segment 1"}}
    ]
    mock_vs.return_value = mock_vs_instance
    
    # Mocking generate_answer
    mock_gen_answer.return_value = "This is a mocked answer."
    
    response = client.post("/chat", json={"query": "Hello?", "session_id": "test_session"})
    
    assert response.status_code == 200
    assert "answer" in response.json()
    assert response.json()["answer"] == "This is a mocked answer."
    assert response.json()["session_id"] == "test_session"
