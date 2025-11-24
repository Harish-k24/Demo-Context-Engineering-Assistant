# ingestors/arxiv.py
import httpx
import urllib.parse
import os

def search_arxiv(q: str, max_results=None, timeout=20):
    """Search arXiv papers with configurable timeout
    
    Args:
        q: Search query
        max_results: Maximum results (default from env or 5)
        timeout: HTTP timeout in seconds (default: 20)
    """
    if max_results is None:
        max_results = int(os.getenv("ARXIV_MAX_RESULTS", "5"))
    
    base = "https://export.arxiv.org/api/query"  # Use HTTPS
    url = f"{base}?search_query={urllib.parse.quote(q)}&start=0&max_results={max_results}"
    
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as c:
            r = c.get(url)
            r.raise_for_status()
            
            # Lightweight XML parse
            items = []
            for line in r.text.splitlines():
                if "<title>" in line:
                    title = line.split("<title>")[1].split("</title>")[0]
                    if title.lower() != "arxiv api query results":
                        items.append({"text": title, "source": "arxiv"})
            
            return [{"text": t["text"], "source": "arxiv"} for t in items]
    except httpx.TimeoutException:
        print(f"⏱️ arXiv search timed out after {timeout}s")
        return []
    except httpx.HTTPError as e:
        print(f"⚠️ arXiv HTTP error: {e}")
        return []
    except Exception as e:
        print(f"arXiv search warning: {e}")
        return []
