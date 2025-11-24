# ingestors/web_scraper.py
"""
Unified Web Scraper with Multiple Free Options
Automatically tries the best available method
"""

import os
from typing import List, Dict

def crawl(urls: List[str], method: str = "auto") -> List[Dict]:
    """
    Scrape web pages using the best available free method
    
    Methods (in order of preference):
    1. "jina" - Jina AI Reader (FREE, 1M tokens/month, no API key)
    2. "beautifulsoup" - BeautifulSoup (FREE, unlimited, no API)
    3. "scrapingbee" - ScrapingBee (1000 credits/month free)
    4. "firecrawl" - Firecrawl (500 pages/month free)
    5. "auto" - Try methods in order until one works
    
    Args:
        urls: List of URLs to scrape
        method: Scraping method to use ("auto", "jina", "beautifulsoup", etc.)
        
    Returns:
        List of chunks with text and source
    """
    
    if method == "auto":
        # Try methods in order of preference
        methods = ["jina", "beautifulsoup", "scrapingbee", "firecrawl"]
        
        for m in methods:
            print(f"🔄 Trying method: {m}")
            try:
                result = crawl(urls, method=m)
                if result:
                    print(f"✅ Successfully scraped using: {m}")
                    return result
            except Exception as e:
                print(f"⚠️ {m} failed: {e}")
                continue
        
        print("❌ All scraping methods failed")
        return []
    
    elif method == "jina":
        # Jina AI Reader - FREE, no API key needed!
        try:
            from .jina_web import crawl as jina_crawl
            print("🌐 Using Jina AI Reader (FREE - 1M tokens/month)")
            return jina_crawl(urls)
        except ImportError:
            print("⚠️ Jina scraper not available")
            return []
    
    elif method == "beautifulsoup":
        # BeautifulSoup - 100% FREE, no limits
        try:
            from .beautifulsoup_web import crawl as bs_crawl
            print("🔧 Using BeautifulSoup (FREE - Unlimited)")
            return bs_crawl(urls)
        except ImportError as e:
            print(f"⚠️ BeautifulSoup not installed: {e}")
            print("   Install with: pip install beautifulsoup4 html2text lxml")
            return []
    
    elif method == "scrapingbee":
        # ScrapingBee - 1000 credits/month free
        api_key = os.getenv("SCRAPINGBEE_API_KEY")
        if not api_key:
            print("⚠️ SCRAPINGBEE_API_KEY not set")
            print("   Get free API key: https://www.scrapingbee.com/")
            return []
        
        try:
            from .scrapingbee_web import crawl as sb_crawl
            print("🐝 Using ScrapingBee (1000 credits/month free)")
            return sb_crawl(urls, api_key)
        except ImportError:
            print("⚠️ ScrapingBee scraper not available")
            return []
    
    elif method == "firecrawl":
        # Firecrawl - 500 pages/month free
        api_key = os.getenv("FIRECRAWL_API_KEY")
        if not api_key:
            print("⚠️ FIRECRAWL_API_KEY not set")
            print("   Get free API key: https://www.firecrawl.dev/")
            return []
        
        try:
            from .firecrawl_web import crawl as fc_crawl
            print("🔥 Using Firecrawl (500 pages/month free)")
            return fc_crawl(urls, api_key)
        except ImportError:
            print("⚠️ Firecrawl not available")
            return []
    
    else:
        print(f"❌ Unknown method: {method}")
        print("   Available: auto, jina, beautifulsoup, scrapingbee, firecrawl")
        return []


def get_available_methods() -> Dict[str, bool]:
    """
    Check which scraping methods are available
    
    Returns:
        Dict of method names and availability
    """
    status = {
        "jina": False,
        "beautifulsoup": False,
        "scrapingbee": False,
        "firecrawl": False
    }
    
    # Check Jina (always available - no dependencies)
    try:
        import httpx
        status["jina"] = True
    except:
        pass
    
    # Check BeautifulSoup
    try:
        import bs4
        import html2text
        status["beautifulsoup"] = True
    except:
        pass
    
    # Check ScrapingBee
    if os.getenv("SCRAPINGBEE_API_KEY"):
        status["scrapingbee"] = True
    
    # Check Firecrawl
    if os.getenv("FIRECRAWL_API_KEY"):
        status["firecrawl"] = True
    
    return status


def print_scraping_options():
    """Print available scraping options with setup instructions"""
    print("\n" + "="*60)
    print("  WEB SCRAPING OPTIONS")
    print("="*60 + "\n")
    
    status = get_available_methods()
    
    print("Available Methods:\n")
    
    # Jina AI
    icon = "✅" if status["jina"] else "❌"
    print(f"{icon} Jina AI Reader")
    print("   • FREE: 1M tokens/month")
    print("   • No API key needed")
    print("   • Setup: Already available!")
    if not status["jina"]:
        print("   • Install: pip install httpx")
    print()
    
    # BeautifulSoup
    icon = "✅" if status["beautifulsoup"] else "❌"
    print(f"{icon} BeautifulSoup")
    print("   • FREE: Unlimited")
    print("   • No API key needed")
    print("   • Best for: Simple HTML pages")
    if not status["beautifulsoup"]:
        print("   • Install: pip install beautifulsoup4 html2text lxml")
    print()
    
    # ScrapingBee
    icon = "✅" if status["scrapingbee"] else "❌"
    print(f"{icon} ScrapingBee")
    print("   • FREE: 1000 credits/month")
    print("   • Handles JavaScript")
    if not status["scrapingbee"]:
        print("   • Setup: Get API key from https://www.scrapingbee.com/")
        print("   • Add to .env: SCRAPINGBEE_API_KEY=your-key")
    print()
    
    # Firecrawl
    icon = "✅" if status["firecrawl"] else "❌"
    print(f"{icon} Firecrawl")
    print("   • FREE: 500 pages/month")
    print("   • Clean markdown output")
    if not status["firecrawl"]:
        print("   • Setup: Get API key from https://www.firecrawl.dev/")
        print("   • Add to .env: FIRECRAWL_API_KEY=your-key")
    print()
    
    print("="*60)
    print(f"Recommended: Use 'auto' mode (tries all available methods)")
    print("="*60 + "\n")


if __name__ == "__main__":
    print_scraping_options()
