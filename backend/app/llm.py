import requests
import json
from huggingface_hub import InferenceClient
from typing import List, Dict, Optional
from duckduckgo_search import DDGS
from backend.app.config import *

# Initialize Remote API Client (Optional)
def call_remote_api(messages: List[Dict], model: str = REMOTE_API_MODEL) -> Optional[str]:
    """Call OpenAI-compatible Remote API (e.g., Zhipu AI, SiliconFlow, Ollama)"""
    if not API_KEY:
        print("Remote API Key (API_KEY) not found in .env")
        return None
        
    try:
        url = REMOTE_API_BASE.rstrip('/') + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": 1024
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        # Swallow error to allow fallback
        print(f"Remote API Tier failed (Error: {e}). Falling back to next tier.")
        return None

REPHRASE_PROMPT = """Given the conversation history and the latest user query, rephrase the user query to be a standalone question. 
If it's already standalone, just return the query. 

History:
{history}

Query: {query}
Standalone Question:"""

SYSTEM_PROMPT = """You are a professional AI assistant. Answer based ONLY on the context below. 

STRICT RULES:
1. If the answer is not in the context, say EXACTLY: "I'm sorry, I don't see that information in the document."
2. ALWAYS cite the source using [Source: Section Name].
3. Keep answers concise.

Context:
{context}
"""

INTERNET_PROMPT = """You are a professional AI assistant with internet access. Answer the user's question based on the search results provided below.

Search Results:
{results}

User Question: {query}
"""

def search_internet(query: str) -> str:
    """Search DuckDuckGo and return formatted results"""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
            if not results:
                return ""
            
            formatted = ""
            for r in results:
                formatted += f"Title: {r['title']}\nSnippet: {r['body']}\nSource: {r['href']}\n\n"
            return formatted
    except Exception as e:
        print(f"Search Error: {e}")
        return ""

def call_local_llm(prompt: str, system_message: Optional[str] = None) -> Optional[str]:
    """Call local Ollama API"""
    try:
        payload = {
            "model": LOCAL_LLM_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2,
                "num_predict": 512
            }
        }
        if system_message:
            payload["system"] = system_message

        response = requests.post(LOCAL_LLM_URL, json=payload, timeout=30)
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except Exception as e:
        print(f"Local LLM Error: {e}")
        return None


def rephrase_query(query: str, history: List[Dict]) -> str:
    """Rephrase query with Tiered approach: HF API -> Internet (N/A) -> Local -> Final Fallback"""
    if not history:
        return query
        
    history_str = "\n".join([f"{m['role']}: {m['content']}" for m in history[-5:]])
    prompt = REPHRASE_PROMPT.format(history=history_str, query=query)
    messages = [{"role": "user", "content": prompt}]
    
    # Tier 1: Remote API (Zhipu/Ollama)
    remote_resp = call_remote_api(messages)
    if remote_resp:
        print(f"Rephrased (Remote): {remote_resp}")
        return remote_resp
    
    # Tier 3 (Fallback): Local
    if USE_LOCAL_LLM:
        local_resp = call_local_llm(prompt)
        if local_resp:
            print(f"Rephrased (Local): {local_resp}")
            return local_resp

    print(f"Rephrasing failed, using original: {query}")
    return query # Final fallback

def generate_answer(query: str, context_chunks: List[Dict], history: List[Dict]) -> str:
    """Generate answer with Tiered approach: HF API -> Internet Search -> Local Model"""
    
    # Format context
    formatted_context = ""
    for i, chunk in enumerate(context_chunks):
        formatted_context += f"--- Chunk {i+1} (Source: {chunk['metadata'].get('source_segment', 'N/A')}) ---\n{chunk['text']}\n\n"
    
    system_msg = SYSTEM_PROMPT.format(context=formatted_context)
    
    # Prepare messages for API
    messages = [{"role": "system", "content": system_msg}]
    for msg in history[-5:]:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": query})

    # --- Tier 1: Remote API (Zhipu/Ollama) ---
    print(f"Tier 1: Trying Remote API for query: {query}")
    print(f"Retrieved {len(context_chunks)} chunks for context.")
    
    remote_answer = call_remote_api(messages)
    
    if remote_answer:
        print(f"Remote API Response: {remote_answer[:100]}...")
        # Check if the answer indicates "no info" more robustly
        refusal_keywords = ["don't see that information", "not mentioned in the context", "not in the document", "does not contain"]
        is_refusal = any(keyword in remote_answer.lower() for keyword in refusal_keywords)
        
        if not is_refusal:
            return remote_answer
        else:
            print("Remote API refused (info not in docs). Moving to Tier 2.")
    else:
        print("Remote API call failed. Moving to Tier 2.")

    # --- Tier 2: Internet Search ---
    # Trigger if HF says "not in document" OR if HF call failed (hf_answer is None) 
    # and we want to try internet before falling back to local model for docs.
    print("Tier 2: Searching the internet...")
    search_results = search_internet(query)
    if search_results:
        search_prompt = INTERNET_PROMPT.format(results=search_results, query=query)
        search_messages = [{"role": "user", "content": search_prompt}]
        # Try to summarize using Remote API first
        internet_answer = call_remote_api(search_messages)
        if internet_answer:
            return f"{internet_answer}\n\n[Note: This information was found on the internet.]"

    # --- Tier 3: Local Model (Ollama) ---
    if USE_LOCAL_LLM:
        print("Tier 3: Trying Local Model...")
        full_prompt = ""
        for msg in history[-5:]:
            full_prompt += f"{msg['role'].capitalize()}: {msg['content']}\n"
        full_prompt += f"User: {query}\nAssistant:"
        
        # If we had search results but HF failed to summarize, let Local Model try to summarize them
        if search_results:
            local_internet_answer = call_local_llm(INTERNET_PROMPT.format(results=search_results, query=query))
            if local_internet_answer:
                return f"{local_internet_answer}\n\n[Note: This information was found on the internet and processed locally.]"

        # Otherwise, let Local Model try the document context
        local_answer = call_local_llm(full_prompt, system_message=system_msg)
        if local_answer:
            return local_answer

    return "I'm sorry, I couldn't find an answer in the document, on the internet, or via local model."
