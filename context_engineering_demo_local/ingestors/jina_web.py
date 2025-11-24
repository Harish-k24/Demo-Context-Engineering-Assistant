# ingestors/jina_web.py
"""
Jina AI Reader - Free web scraping API
URL: https://jina.ai/reader
Free tier: 1M tokens/month (very generous)
No API key required for basic usage!
"""

import httpx

def crawl(urls: list[str]):
    """
    Scrape web pages using Jina AI Reader (FREE)
    
    Features:
    - No API key needed
    - Converts any URL to clean markdown
    - Handles JavaScript-heavy sites
    - 1M tokens/month free tier
    
    Args:
        urls: List of URLs to scrape
        
    Returns:
        List of chunks with text and source
    """
    out = []
    
    with httpx.Client(timeout=30) as client:
        for url in urls:
            try:
                # Jina Reader API: Just prepend r.jina.ai/ to any URL
                reader_url = f"https://r.jina.ai/{url}"
                
                print(f"📥 Scraping with Jina Reader: {url}")
                
                response = client.get(reader_url)
                response.raise_for_status()
                
                markdown = response.text
                
                if markdown:
                    # Split into paragraphs
                    chunks = [
                        {"text": chunk.strip(), "source": f"web:{url}"}
                        for chunk in markdown.split("\n\n")
                        if chunk.strip() and len(chunk.strip()) > 50
                    ]
                    out.extend(chunks)
                    print(f"✅ Scraped {len(chunks)} chunks from {url}")
                else:
                    print(f"⚠️ No content extracted from {url}")
                    
            except httpx.HTTPStatusError as e:
                print(f"❌ HTTP error scraping {url}: {e.response.status_code}")
            except Exception as e:
                print(f"❌ Error scraping {url}: {e}")
    
    return out


def crawl_with_metadata(urls: list[str]):
    """
    Scrape with full metadata using Jina API
    Returns title, description, and content
    """
    out = []
    
    with httpx.Client(timeout=30) as client:
        for url in urls:
            try:
                # Use JSON format for metadata
                reader_url = f"https://r.jina.ai/{url}"
                
                response = client.get(
                    reader_url,
                    headers={"Accept": "application/json"}
                )
                response.raise_for_status()
                
                data = response.json()
                
                # Extract content
                content = data.get("data", {}).get("content", "")
                title = data.get("data", {}).get("title", "")
                description = data.get("data", {}).get("description", "")
                
                # Combine title, description, and content
                full_text = f"# {title}\n\n{description}\n\n{content}" if title else content
                
                if full_text:
                    chunks = [
                        {"text": chunk.strip(), "source": f"web:{url}", "title": title}
                        for chunk in full_text.split("\n\n")
                        if chunk.strip() and len(chunk.strip()) > 50
                    ]
                    out.extend(chunks)
                    print(f"✅ Scraped {len(chunks)} chunks from: {title}")
                    
            except Exception as e:
                print(f"❌ Error scraping {url}: {e}")
    
    return out
