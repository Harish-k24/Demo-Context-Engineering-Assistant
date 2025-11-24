# app/main.py
from fastapi import FastAPI, Query, Body
from pydantic import BaseModel
from orchestrate import build_index, run_query
from dotenv import load_dotenv
from typing import Optional, List

load_dotenv()

app = FastAPI(title="Context Engineering Demo", version="1.0.0")

# Request model for index endpoint
class IndexRequest(BaseModel):
    docs_dir: str = "data/docs"
    urls: Optional[List[str]] = None
    arxiv_query: Optional[str] = None

@app.get("/")
def root():
    return {
        "message": "Context Engineering Workflow API",
        "endpoints": {
            "POST /index": "Build vector index from docs, web, and arXiv",
            "GET /ask": "Query the system with context engineering workflow"
        }
    }

@app.post("/index")
def index(request: IndexRequest):
    """
    Build the vector index from documents, web pages, and arXiv papers.
    
    Args:
        request: IndexRequest containing:
            - docs_dir: Path to directory containing markdown documents
            - urls: Optional list of URLs to scrape (uses Jina AI - free, no API key needed)
            - arxiv_query: Query for arXiv papers (default: "machine learning")
    """
    try:
        build_index(request.docs_dir, request.urls, request.arxiv_query)
        return {
            "status": "indexed", 
            "docs_dir": request.docs_dir, 
            "urls": request.urls or [],
            "arxiv_query": request.arxiv_query or "machine learning (default)"
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/ask")
def ask(
    q: str = Query(..., description="The question to ask"), 
    user: str = "harish",
    enable_realtime_arxiv: bool = True
):
    """
    Query the context engineering system.
    
    Args:
        q: The question/query
        user: User identifier for memory tracking
        enable_realtime_arxiv: Enable real-time arXiv search when indexed data is insufficient
    
    Returns:
        Dict with answer, sources, recent memory, and optional real-time arXiv metadata
    """
    try:
        return run_query(q, user, enable_realtime_arxiv)
    except Exception as e:
        return {"error": str(e)}
