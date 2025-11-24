# ingestors/scrapingbee_web.py
"""
ScrapingBee API - Free tier available
URL: https://www.scrapingbee.com
Free tier: 1,000 API credits/month
Handles JavaScript rendering
"""

import os
import httpx

def crawl(urls: list[str], api_key=None):
    """
    Scrape web pages using ScrapingBee API
    
    Free tier: 1,000 credits/month
    Get API key: https://www.scrapingbee.com/
    
    Features:
    - JavaScript rendering
    - Screenshot capability
    - Premium proxies
    - CAPTCHA handling
    
    Args:
        urls: List of URLs to scrape
        api_key: ScrapingBee API key (or set SCRAPINGBEE_API_KEY in .env)
        
    Returns:
        List of chunks with text and source
    """
    if api_key is None:
        api_key = os.getenv("SCRAPINGBEE_API_KEY")
    
    if not api_key:
        print("⚠️ ScrapingBee API key not found. Set SCRAPINGBEE_API_KEY in .env")
        print("   Get free API key: https://www.scrapingbee.com/")
        return []
    
    out = []
    base_url = "https://app.scrapingbee.com/api/v1/"
    
    with httpx.Client(timeout=60) as client:
        for url in urls:
            try:
                print(f"📥 Scraping with ScrapingBee: {url}")
                
                params = {
                    "api_key": api_key,
                    "url": url,
                    "render_js": "false",  # Set to "true" for JavaScript sites
                    "premium_proxy": "false",  # Set to "true" for blocked sites
                    "extract_rules": {
                        "title": "//title",
                        "content": "//body//text()"
                    }
                }
                
                response = client.get(base_url, params=params)
                response.raise_for_status()
                
                html = response.text
                
                # Simple HTML to text conversion
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(html, 'html.parser')
                
                # Remove unwanted elements
                for element in soup(['script', 'style', 'nav', 'footer']):
                    element.decompose()
                
                text = soup.get_text(separator='\n\n')
                
                # Clean and split into chunks
                chunks = [
                    {"text": chunk.strip(), "source": f"web:{url}"}
                    for chunk in text.split("\n\n")
                    if chunk.strip() and len(chunk.strip()) > 50
                ]
                
                out.extend(chunks)
                print(f"✅ Scraped {len(chunks)} chunks from {url}")
                
            except httpx.HTTPStatusError as e:
                print(f"❌ HTTP error scraping {url}: {e.response.status_code}")
            except Exception as e:
                print(f"❌ Error scraping {url}: {e}")
    
    return out
