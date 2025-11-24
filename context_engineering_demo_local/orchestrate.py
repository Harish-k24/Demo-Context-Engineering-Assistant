# orchestrate.py
import os
from vector.embed import encode
from vector.faiss_store import upsert, search, cleanup_temporary_content, get_index_stats
from ingestors.docs_tensorlake import read_docs
from ingestors.web_scraper import crawl  # Use unified scraper with auto-fallback
from ingestors.arxiv import search_arxiv
from ingestors.realtime_arxiv import search_and_index_arxiv, auto_index_arxiv_results
from memory.zep_store import append, recent
from agents.filter_agent import filter_context
from agents.synth_agent import synthesize_answer
from agents.query_expansion import expand_query
from cache import get_query_cache

# Initialize query cache
# Cache query results for 1 hour (3600 seconds) with max 100 entries
query_cache = get_query_cache(max_size=100, ttl_seconds=3600, persist=True)

def build_index(docs_dir="data/docs", urls=None, arxiv_query=None):
    """
    Build the vector index from documents, web pages, and arXiv papers.
    
    Args:
        docs_dir: Directory containing local documents
        urls: Optional list of URLs to scrape (uses Jina AI - free)
        arxiv_query: Query for arXiv papers (default: "machine learning")
    """
    chunks = read_docs(docs_dir)
    
    if urls:
        # Use unified web scraper with auto-fallback (Jina AI → BeautifulSoup)
        web_chunks = crawl(urls, method="auto")
        chunks += web_chunks
        print(f"Scraped {len(web_chunks)} chunks from {len(urls)} URL(s)")
    
    # Fetch arXiv papers with customizable query
    if arxiv_query is None:
        arxiv_query = "machine learning"  # More relevant default than "context engineering"
    
    arxiv_results = search_arxiv(arxiv_query, max_results=5)
    print(f"Fetched {len(arxiv_results)} papers from arXiv for query: '{arxiv_query}'")
    chunks += arxiv_results
    
    if chunks:
        embs = encode([c["text"] for c in chunks])
        upsert(chunks, embs)
        print(f"Indexed {len(chunks)} chunks total")
    else:
        print("No chunks to index")

def run_query(q: str, user="harish", enable_realtime_arxiv=True, include_temporary=False, use_cache=True):
    """
    Execute a query using the context engineering workflow:
    0. Expand query if it's a follow-up (resolve pronouns)
    1. Check cache for recent identical query (if use_cache=True)
    2. Auto-build index if empty (first-run initialization)
    3. Clean up stale temporary content (auto-indexed arXiv)
    4. Retrieve relevant chunks from FAISS (excluding temporary by default)
    5. If results are poor, search arXiv in real-time or web scraping
    6. Filter context (top 6 most relevant)
    7. Synthesize answer with conversation context
    8. Store to memory
    9. Cache result for future queries
    
    Args:
        q: Query string
        user: User identifier
        enable_realtime_arxiv: If True, search arXiv when no good results found
        include_temporary: If True, include temporary auto-indexed content in search
        use_cache: If True, check cache and store results (default: True)
    """
    # Get conversation history for follow-up question expansion
    conversation_history = recent(user)
    
    # Expand query if it's a follow-up (e.g., "its population" → "India's population")
    original_query = q
    q = expand_query(q, conversation_history)
    
    if q != original_query:
        print(f"🔍 Query expanded: '{original_query}' → '{q}'")
    
    # Check cache first (skip for realtime queries or if cache disabled)
    cache_key_params = {
        "enable_realtime_arxiv": enable_realtime_arxiv,
        "include_temporary": include_temporary
    }
    
    if use_cache:
        cached_result = query_cache.get(q, user=user, **cache_key_params)
        if cached_result is not None:
            print(f"✅ Cache HIT for query: '{q[:60]}...'")
            print(f"📊 Cache stats: {query_cache.get_stats()}")
            return cached_result
        else:
            print(f"❌ Cache MISS for query: '{q[:60]}...'")
    
    try:
        # Check if index is empty and auto-build if needed (first-run initialization)
        stats = get_index_stats()
        if stats['total_vectors'] == 0:
            print("⚠️  Index is empty! Auto-building from data/docs/...")
            docs_dir = os.getenv("DOCS_DIR", "data/docs")
            if os.path.exists(docs_dir):
                build_index(docs_dir=docs_dir, arxiv_query="machine learning")
                print("✅ Index auto-built successfully")
            else:
                print(f"⚠️  Docs directory '{docs_dir}' not found. Index remains empty.")
        
        # Clean up stale temporary content before query
        # Remove temporary arXiv content older than configured days
        max_age = int(os.getenv("ARXIV_AUTO_INDEX_TTL", "7"))  # Default: 7 days
        cleanup_temporary_content(max_age_days=max_age)
        
        # Show index stats
        stats = get_index_stats()
        print(f"📊 Index: {stats['permanent_chunks']} permanent, {stats['temporary_chunks']} temporary chunks")
        
        # Encode query and search vector DB
        # By default, exclude temporary content to get clean, permanent results
        qv = encode([q])[0]
        hits = search(qv, topk=12, exclude_temporary=not include_temporary)
        
        # Check if we have good results from local index
        # Strategy: ALWAYS search local first, then decide if we need web fallback
        scores = [h.get('score', 0) for h in hits]
        avg_score = sum(scores) / len(scores) if scores else 0
        max_score = max(scores) if scores else 0
        
        print(f"📊 Local search: {len(hits)} results, avg={avg_score:.3f}, max={max_score:.3f}")
        
        # Trigger web search/arXiv if:
        # 1. No results at all, OR
        # 2. Best match score < 0.75 (lowered from 0.90 for better recall)
        # This ensures we prefer local indexed content unless it's clearly not relevant
        
        # PERFORMANCE: Disable slow web scraping by default
        # Set ENABLE_WEB_FALLBACK=true in .env to enable
        enable_web_fallback = os.getenv("ENABLE_WEB_FALLBACK", "false").lower() == "true"
        has_good_results = len(hits) >= 3 and max_score >= 0.75
        
        # Real-time web search fallback (arXiv or general web)
        arxiv_papers = []
        web_results = []
        
        if enable_realtime_arxiv and not has_good_results and enable_web_fallback:
            reason = []
            if len(hits) < 3:
                reason.append(f"only {len(hits)} results")
            if max_score < 0.75:
                reason.append(f"max score {max_score:.3f} < 0.75")
            
            reason_str = ", ".join(reason)
            
            # Determine if query is academic (use arXiv) or general (use web search)
            academic_keywords = ['machine learning', 'deep learning', 'neural', 'algorithm', 'research', 
                               'paper', 'study', 'analysis', 'model', 'training']
            is_academic = any(keyword in q.lower() for keyword in academic_keywords)
            
            if is_academic:
                print(f"⚡ Triggering real-time arXiv search ({reason_str})...")
                # Use shorter timeout to prevent long waits
                arxiv_timeout = int(os.getenv("ARXIV_SEARCH_TIMEOUT", "20"))
                arxiv_papers = search_and_index_arxiv(q, max_results=5, timeout=arxiv_timeout)
                
                if arxiv_papers:
                    # Auto-index for future queries
                    auto_index_arxiv_results(arxiv_papers, original_query=q)
                    
                    # Add to current results with score lower than local
                    for paper in arxiv_papers:
                        # Use min to ensure arXiv is always lower than best local result
                        arxiv_score = min(0.45, max_score - 0.05) if max_score > 0 else 0.35
                        hits.append({
                            "text": f"{paper['text']}\n\nSummary: {paper.get('summary', 'N/A')}",
                            "source": "arxiv:realtime",
                            "score": arxiv_score
                        })
                    print(f"✅ Added {len(arxiv_papers)} arXiv papers (supplementary)")
            else:
                # For general queries, use web search instead
                print(f"🌐 Triggering web search ({reason_str})...")
                try:
                    # Use web scraper to get fresh information
                    # This could search Google and scrape top results
                    web_chunks = crawl([f"https://www.google.com/search?q={q}"], method="auto")
                    
                    if web_chunks:
                        web_results = web_chunks[:3]  # Top 3 web results
                        for chunk in web_results:
                            # Give web results LOWER score than local to prioritize local content
                            # Use min to ensure web is always lower than best local result
                            web_score = min(0.40, max_score - 0.05) if max_score > 0 else 0.30
                            hits.append({
                                "text": chunk['text'],
                                "source": chunk.get('source', 'web:realtime'),
                                "score": web_score
                            })
                        print(f"✅ Added {len(web_results)} web results (supplementary)")
                except Exception as e:
                    print(f"⚠️ Web search failed: {e}")
        
        # Filter context - keep top 6 most relevant
        filtered = filter_context(hits, top_k=6)
        
        # Synthesize answer with conversation context (already retrieved earlier)
        answer = synthesize_answer(q, filtered, conversation_history)
        
        # Store to memory (use original query, not expanded)
        append(user, original_query, answer)
        
        # Add metadata about real-time search
        result = {
            "answer": answer,
            "sources": filtered,
            "recent": recent(user)
        }
        
        if arxiv_papers or web_results:
            result["realtime_search"] = {
                "used": True,
                "arxiv_papers": len(arxiv_papers),
                "web_results": len(web_results),
                "reason": f"Max local score {max_score:.3f} < 0.90"
            }
        
        # Cache the result for future queries
        if use_cache:
            query_cache.set(q, result, user=user, **cache_key_params)
            print(f"💾 Cached result for query: '{q[:60]}...'")
        
        return result
        
    except Exception as e:
        # Handle FAISS/storage connection errors gracefully
        print(f"Query error: {e}")
        error_answer = synthesize_answer(q, [])  # Empty context triggers error message
        append(user, q, error_answer)
        
        error_result = {
            "answer": error_answer,
            "sources": [],
            "recent": recent(user),
            "error": str(e)
        }
        
        # Don't cache error results
        return error_result
