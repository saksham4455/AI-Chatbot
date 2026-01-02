import re
import requests
from typing import Dict
from backend.app.config import *

def extract_doc_id(url: str) -> str:
    """Extract document ID from Google Docs URL"""
    # Pattern for document ID
    match = re.search(r'/document/d/([a-zA-Z0-9-_]+)', url)
    if not match:
        raise ValueError("Invalid Google Docs URL. Please provide a valid URL like: https://docs.google.com/document/d/.../edit")
    return match.group(1)

def fetch_google_doc(url: str) -> Dict[str, str]:
    """Fetch document content from Google Docs using export to txt"""
    doc_id = extract_doc_id(url)
    export_url = f"https://docs.google.com/document/d/{doc_id}/export?format=txt"
    
    try:
        response = requests.get(export_url, timeout=15)
        response.raise_for_status()
        
        content = response.text.strip()
        if not content:
            raise ValueError("The document appears to be empty.")
            
        return {
            "content": content,
            "doc_id": doc_id,
            "url": f"https://docs.google.com/document/d/{doc_id}/edit"
        }
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 403:
            raise PermissionError("Access denied. Please make sure the document is shared with 'Anyone with the link' (Public).")
        elif e.response.status_code == 404:
            raise ValueError("Document not found. Please check the URL.")
        raise Exception(f"Failed to fetch document: {str(e)}")
    except Exception as e:
        raise Exception(f"An unexpected error occurred: {str(e)}")
