# ingestors/beautifulsoup_web.py
"""
BeautifulSoup + Requests - Traditional web scraping (100% FREE)
No API, no limits, works offline
Best for: Simple HTML pages without heavy JavaScript
"""

import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import html2text

def crawl(urls: list[str]):
    """
    Scrape web pages using BeautifulSoup (100% FREE, no API)
    
    Features:
    - No API key needed
    - No rate limits
    - Works offline
    - Converts HTML to markdown
    
    Args:
        urls: List of URLs to scrape
        
    Returns:
        List of chunks with text and source
    """
    out = []
    h2t = html2text.HTML2Text()
    h2t.ignore_links = False
    h2t.ignore_images = True
    h2t.ignore_emphasis = False
    
    with httpx.Client(
        timeout=30,
        follow_redirects=True,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
    ) as client:
        for url in urls:
            try:
                print(f"📥 Scraping with BeautifulSoup: {url}")
                
                response = client.get(url)
                response.raise_for_status()
                
                # Parse HTML
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Remove script and style elements
                for element in soup(['script', 'style', 'nav', 'footer', 'header']):
                    element.decompose()
                
                # Get title
                title = soup.find('title')
                title_text = title.get_text().strip() if title else ""
                
                # Get main content (try different containers)
                main_content = (
                    soup.find('main') or 
                    soup.find('article') or 
                    soup.find('div', class_='content') or
                    soup.find('div', id='content') or
                    soup.body
                )
                
                if main_content:
                    # Convert to markdown
                    markdown = h2t.handle(str(main_content))
                    
                    # Add title at the beginning
                    if title_text:
                        markdown = f"# {title_text}\n\n{markdown}"
                    
                    # Split into chunks
                    chunks = [
                        {"text": chunk.strip(), "source": f"web:{url}"}
                        for chunk in markdown.split("\n\n")
                        if chunk.strip() and len(chunk.strip()) > 50
                    ]
                    out.extend(chunks)
                    print(f"✅ Scraped {len(chunks)} chunks from {url}")
                else:
                    print(f"⚠️ No main content found in {url}")
                    
            except httpx.HTTPStatusError as e:
                print(f"❌ HTTP error scraping {url}: {e.response.status_code}")
            except Exception as e:
                print(f"❌ Error scraping {url}: {e}")
    
    return out


def crawl_with_links(url: str, max_depth=1):
    """
    Scrape a URL and optionally follow internal links
    
    Args:
        url: Starting URL
        max_depth: How many levels of links to follow (0 = just the URL)
        
    Returns:
        List of chunks from all scraped pages
    """
    visited = set()
    to_visit = [(url, 0)]
    all_chunks = []
    
    while to_visit:
        current_url, depth = to_visit.pop(0)
        
        if current_url in visited or depth > max_depth:
            continue
            
        visited.add(current_url)
        
        # Scrape current page
        chunks = crawl([current_url])
        all_chunks.extend(chunks)
        
        # Find links if we haven't reached max depth
        if depth < max_depth:
            try:
                with httpx.Client(timeout=15) as client:
                    response = client.get(current_url)
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # Find all links
                    for link in soup.find_all('a', href=True):
                        href = urljoin(current_url, link['href'])
                        
                        # Only follow links from same domain
                        if urlparse(href).netloc == urlparse(url).netloc:
                            if href not in visited:
                                to_visit.append((href, depth + 1))
            except:
                pass
    
    return all_chunks
