# ingestors/firecrawl_web.py
import os
import httpx

API = "https://api.firecrawl.dev/v1/scrape"

def crawl(urls: list[str], api_key=None):
    if api_key is None:
        api_key = os.getenv("FIRECRAWL_API_KEY")
    
    if not api_key:
        return []
    
    out = []
    with httpx.Client(timeout=30) as client:
        for u in urls:
            try:
                r = client.post(
                    API,
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={"url": u, "formats": ["markdown"]}
                )
                r.raise_for_status()
                md = r.json().get("markdown", "") or ""
                out += [{"text": t, "source": f"web:{u}"} for t in md.split("\n\n") if t.strip()]
            except Exception as e:
                print(f"Error crawling {u}: {e}")
    return out
