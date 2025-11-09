# app/main.py
from fastapi import FastAPI, Query
from orchestrate import build_index, run_query
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Context Engineering Demo", version="1.0.0")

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
def index(docs_dir: str = "data/docs", urls: list[str] | None = None):
    """
    Build the vector index from documents, web pages, and arXiv papers.
    
    Args:
        docs_dir: Path to directory containing markdown documents
        urls: Optional list of URLs to crawl with Firecrawl
    """
    try:
        build_index(docs_dir, urls)
        return {"status": "indexed", "docs_dir": docs_dir, "urls": urls or []}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/ask")
def ask(q: str = Query(..., description="The question to ask"), user: str = "harish"):
    """
    Query the context engineering system.
    
    Args:
        q: The question/query
        user: User identifier for memory tracking
    
    Returns:
        Dict with answer, sources, and recent memory
    """
    try:
        return run_query(q, user)
    except Exception as e:
        return {"error": str(e)}
