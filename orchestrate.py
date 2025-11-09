# orchestrate.py
from vector.embed import encode
from vector.milvus_store import upsert, search
from ingestors.docs_tensorlake import read_docs
from ingestors.firecrawl_web import crawl
from ingestors.arxiv import search_arxiv
from memory.zep_store import append, recent
from agents.filter_agent import filter_context
from agents.synth_agent import synthesize_answer

def build_index(docs_dir="data/docs", urls=None):
    """
    Build the vector index from documents, web pages, and arXiv papers.
    """
    chunks = read_docs(docs_dir)
    
    if urls:
        chunks += crawl(urls)
    
    chunks += search_arxiv("context engineering", max_results=5)
    
    if chunks:
        embs = encode([c["text"] for c in chunks])
        upsert(chunks, embs)
        print(f"Indexed {len(chunks)} chunks")
    else:
        print("No chunks to index")

def run_query(q: str, user="harish"):
    """
    Execute a query using the context engineering workflow:
    1. Retrieve relevant chunks from Milvus
    2. Filter context (top 6 most relevant)
    3. Synthesize answer
    4. Store to memory
    """
    try:
        # Encode query and search vector DB
        qv = encode([q])[0]
        hits = search(qv, topk=12)
        
        # Filter context - keep top 6 most relevant
        filtered = filter_context(hits, top_k=6)
        
        # Synthesize answer
        answer = synthesize_answer(q, filtered)
        
        # Store to memory
        append(user, q, answer)
        
        return {
            "answer": answer,
            "sources": filtered,
            "recent": recent(user)
        }
    except Exception as e:
        # Handle Milvus connection errors gracefully
        print(f"Query error: {e}")
        error_answer = synthesize_answer(q, [])  # Empty context triggers error message
        append(user, q, error_answer)
        
        return {
            "answer": error_answer,
            "sources": [],
            "recent": recent(user),
            "error": str(e)
        }
