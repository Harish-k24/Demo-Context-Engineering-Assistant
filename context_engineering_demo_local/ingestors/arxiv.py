# ingestors/arxiv.py
import httpx
import urllib.parse
import os

def search_arxiv(q: str, max_results=None):
    if max_results is None:
        max_results = int(os.getenv("ARXIV_MAX_RESULTS", "5"))
    
    base = "https://export.arxiv.org/api/query"  # Use HTTPS
    url = f"{base}?search_query={urllib.parse.quote(q)}&start=0&max_results={max_results}"
    
    try:
        with httpx.Client(timeout=30, follow_redirects=True) as c:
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
    except Exception as e:
        print(f"arXiv search warning: {e}")
        return []
