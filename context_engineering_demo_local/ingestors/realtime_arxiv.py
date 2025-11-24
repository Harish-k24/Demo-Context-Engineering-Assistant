"""
Real-time arXiv search and indexing
Fetches papers on-demand when indexed data is insufficient
"""
import httpx
import urllib.parse
from vector.embed import encode
from vector.faiss_store import upsert

def search_and_index_arxiv(query: str, max_results=3, relevance_threshold=0.5, timeout=20):
    """
    Search arXiv in real-time and optionally index the results.
    
    Args:
        query: Search query for arXiv
        max_results: Maximum number of papers to fetch
        relevance_threshold: Minimum score to trigger arXiv search
        timeout: HTTP timeout in seconds (default: 20s to prevent long waits)
        
    Returns:
        List of papers with text and source
    """
    print(f"🔍 Real-time arXiv search for: '{query}' (timeout: {timeout}s)")
    
    base = "https://export.arxiv.org/api/query"
    url = f"{base}?search_query={urllib.parse.quote(query)}&start=0&max_results={max_results}"
    
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as c:
            r = c.get(url)
            r.raise_for_status()
            
            # Parse XML for titles and summaries
            papers = []
            current_entry = {}
            in_entry = False
            
            for line in r.text.splitlines():
                if "<entry>" in line:
                    in_entry = True
                    current_entry = {}
                elif "</entry>" in line and in_entry:
                    if "title" in current_entry:
                        papers.append({
                            "text": current_entry.get("title", ""),
                            "summary": current_entry.get("summary", "")[:500],  # First 500 chars
                            "source": "arxiv:realtime"
                        })
                    in_entry = False
                elif in_entry:
                    if "<title>" in line and "arxiv query results" not in line.lower():
                        title = line.split("<title>")[1].split("</title>")[0].strip()
                        current_entry["title"] = title
                    elif "<summary>" in line:
                        summary = line.split("<summary>")[1].split("</summary>")[0].strip()
                        current_entry["summary"] = summary
            
            print(f"✅ Found {len(papers)} papers from arXiv")
            return papers
            
    except httpx.TimeoutException:
        print(f"⏱️  arXiv search timed out after {timeout}s - skipping")
        return []
    except httpx.HTTPError as e:
        print(f"⚠️  arXiv HTTP error: {e}")
        return []
    except Exception as e:
        print(f"⚠️  Real-time arXiv search failed: {e}")
        return []


def auto_index_arxiv_results(papers, original_query=None):
    """
    Automatically index fetched arXiv papers as TEMPORARY content.
    This content is tagged for later cleanup and can be filtered from searches.
    
    Args:
        papers: List of paper dicts with 'text' and 'source'
        original_query: The query that triggered this search (for better future matching)
    """
    if not papers:
        return
    
    try:
        # Prepare chunks for indexing
        chunks = []
        for paper in papers:
            # Index combined title + summary for better semantic matching
            combined_text = paper["text"]
            if paper.get("summary"):
                combined_text += f"\n\n{paper['summary']}"
            
            chunks.append({
                "text": combined_text,
                "source": "arxiv:auto"  # Mark as auto-indexed
            })
        
        # IMPORTANT: Also index the original query to ensure perfect match on repeat queries
        if original_query and len(papers) > 0:
            chunks.append({
                "text": f"arXiv papers about: {original_query}",
                "source": "arxiv:auto"
            })
        
        # Encode and upsert with metadata tags
        # Mark as TEMPORARY so it can be filtered out or cleaned up later
        embeddings = encode([c["text"] for c in chunks])
        
        # Generate query_id from original query
        import hashlib
        query_id = hashlib.md5(original_query.encode()).hexdigest()[:8] if original_query else None
        
        upsert(chunks, embeddings, query_id=query_id, is_temporary=True)
        
        print(f"✅ Auto-indexed {len(chunks)} chunks from {len(papers)} papers (temporary, query_id: {query_id})")
        
    except Exception as e:
        print(f"⚠️ Auto-indexing failed: {e}")
