# 🌐 Free Web Scraping Guide

## Overview

This project now supports **multiple free web scraping options** with automatic fallback. No paid APIs required!

## 🎯 Available Methods

### 1. **Jina AI Reader** ⭐ RECOMMENDED

**Best choice for most use cases**

| Feature | Details |
|---------|---------|
| **Cost** | FREE - 1M tokens/month |
| **API Key** | Not needed! |
| **Setup Time** | 0 minutes (works immediately) |
| **Quality** | Excellent (clean markdown) |
| **JavaScript** | ✅ Supported |
| **Rate Limit** | Very generous |

**Usage:**
```python
from ingestors.jina_web import crawl

urls = ["https://example.com"]
chunks = crawl(urls)
```

**How it works:**
- Simply prepends `https://r.jina.ai/` to any URL
- Converts webpage to clean markdown
- Handles JavaScript-heavy sites
- No installation or configuration needed

**Website:** https://jina.ai/reader

---

### 2. **BeautifulSoup** 

**100% free, unlimited, works offline**

| Feature | Details |
|---------|---------|
| **Cost** | FREE - Unlimited |
| **API Key** | Not needed |
| **Setup Time** | 1 minute (install packages) |
| **Quality** | Good (depends on site structure) |
| **JavaScript** | ❌ Not supported |
| **Rate Limit** | None |

**Setup:**
```bash
pip install beautifulsoup4 html2text lxml
```

**Usage:**
```python
from ingestors.beautifulsoup_web import crawl

urls = ["https://example.com"]
chunks = crawl(urls)
```

**Best for:**
- Simple HTML pages
- Blogs and documentation sites
- When you need offline capability
- Sites without heavy JavaScript

---

### 3. **ScrapingBee** (Optional)

**Free tier with JavaScript support**

| Feature | Details |
|---------|---------|
| **Cost** | FREE - 1,000 credits/month |
| **API Key** | Required (free signup) |
| **Setup Time** | 5 minutes |
| **Quality** | Excellent |
| **JavaScript** | ✅ Supported |
| **Rate Limit** | 1,000 requests/month |

**Setup:**
```bash
# 1. Get API key from https://www.scrapingbee.com/
# 2. Add to .env file:
SCRAPINGBEE_API_KEY=your-api-key-here
```

**Usage:**
```python
from ingestors.scrapingbee_web import crawl

urls = ["https://example.com"]
chunks = crawl(urls)
```

**Best for:**
- JavaScript-heavy sites
- Sites that block simple scrapers
- When you need premium proxies

---

### 4. **Firecrawl** (Optional)

**Original implementation - still supported**

| Feature | Details |
|---------|---------|
| **Cost** | FREE - 500 pages/month |
| **API Key** | Required (free signup) |
| **Setup Time** | 5 minutes |
| **Quality** | Excellent |
| **JavaScript** | ✅ Supported |
| **Rate Limit** | 500 pages/month |

**Setup:**
```bash
# 1. Get API key from https://www.firecrawl.dev/
# 2. Add to .env file:
FIRECRAWL_API_KEY=your-api-key-here
```

**Best for:**
- Clean markdown output
- When you already have Firecrawl API key

---

## 🚀 Quick Start

### Option 1: Use Unified Scraper (Recommended)

The unified scraper automatically tries all available methods:

```python
from ingestors.web_scraper import crawl

# Auto mode - tries best available method
urls = ["https://python.org", "https://docs.python.org"]
chunks = crawl(urls, method="auto")

# Or specify a method
chunks = crawl(urls, method="jina")
```

### Option 2: Use Jina Directly (Simplest)

```python
from ingestors.jina_web import crawl

urls = ["https://example.com"]
chunks = crawl(urls)

# With metadata
from ingestors.jina_web import crawl_with_metadata
chunks = crawl_with_metadata(urls)
```

### Option 3: Use BeautifulSoup (No API)

```python
from ingestors.beautifulsoup_web import crawl

urls = ["https://example.com"]
chunks = crawl(urls)

# Crawl with internal links
from ingestors.beautifulsoup_web import crawl_with_links
chunks = crawl_with_links("https://example.com", max_depth=1)
```

---

## 🧪 Testing

Check which methods are available:

```bash
python test_web_scraping.py
```

Or check programmatically:

```python
from ingestors.web_scraper import get_available_methods, print_scraping_options

# Check availability
methods = get_available_methods()
print(methods)
# {'jina': True, 'beautifulsoup': True, 'scrapingbee': False, 'firecrawl': False}

# Print detailed info
print_scraping_options()
```

---

## 📊 Comparison

| Method | Cost | API Key | JavaScript | Quality | Setup |
|--------|------|---------|------------|---------|-------|
| **Jina AI** | Free (1M/mo) | ❌ No | ✅ Yes | ⭐⭐⭐⭐⭐ | None |
| **BeautifulSoup** | Free (unlimited) | ❌ No | ❌ No | ⭐⭐⭐ | 1 min |
| **ScrapingBee** | Free (1K/mo) | ✅ Yes | ✅ Yes | ⭐⭐⭐⭐⭐ | 5 min |
| **Firecrawl** | Free (500/mo) | ✅ Yes | ✅ Yes | ⭐⭐⭐⭐ | 5 min |

---

## 💡 Recommendations

### For Most Users:
**Use Jina AI Reader** - No setup, great quality, generous limits

### For Simple Sites:
**Use BeautifulSoup** - Unlimited, no API, works offline

### For JavaScript Sites:
**Use Jina AI** (works for most) or **ScrapingBee** (if blocked)

### For Production:
**Use unified scraper with auto mode** - Automatic fallback ensures reliability

---

## 🔧 Configuration

Update your `.env` file:

```bash
# Web Scraping Configuration

# Option 1: Jina AI (FREE, no API key needed)
# No configuration needed - works out of the box!

# Option 2: BeautifulSoup (FREE, unlimited)
# Install: pip install beautifulsoup4 html2text lxml

# Option 3: ScrapingBee (1000 credits/month free)
# SCRAPINGBEE_API_KEY=your-api-key-here

# Option 4: Firecrawl (500 pages/month free)
# FIRECRAWL_API_KEY=your-api-key-here

# Default method (if not specified)
WEB_SCRAPING_METHOD=jina
```

---

## 📝 Usage in Project

### In orchestrate.py:

```python
from ingestors.web_scraper import crawl

def build_index(docs_dir="data/docs", urls=None, arxiv_query=None):
    chunks = read_docs(docs_dir)
    
    if urls:
        # Uses auto mode - tries best available method
        web_chunks = crawl(urls, method="auto")
        chunks += web_chunks
    
    # ... rest of indexing
```

### Via API:

```python
import requests

# Add URLs to index
response = requests.post(
    "http://localhost:8000/index",
    json={
        "docs_dir": "data/docs",
        "urls": ["https://python.org", "https://docs.python.org"]
    }
)
```

### Via UI:

1. Go to http://localhost:8501
2. Click "🔄 Rebuild Index"
3. URLs will be scraped automatically

---

## 🐛 Troubleshooting

### "No content scraped"

**Try:**
1. Check internet connection
2. Verify URL is accessible
3. Try different scraping method
4. Check if site blocks scrapers

### "HTTP 403 Error"

Some sites block automated requests.

**Solution:**
- Use Jina AI (bypasses most blocks)
- Use ScrapingBee with premium proxies
- Add custom User-Agent header

### "JavaScript not rendering"

**Solution:**
- Use Jina AI (handles JavaScript)
- Use ScrapingBee with `render_js=True`
- BeautifulSoup doesn't support JavaScript

### "Rate limit exceeded"

**Solution:**
- Jina AI: 1M tokens/month (very generous)
- Switch to BeautifulSoup (unlimited)
- Wait for quota reset

---

## 🎓 Examples

### Example 1: Scrape Documentation

```python
from ingestors.web_scraper import crawl

docs_urls = [
    "https://docs.python.org/3/tutorial/",
    "https://docs.python.org/3/library/"
]

chunks = crawl(docs_urls, method="jina")
print(f"Scraped {len(chunks)} chunks from Python docs")
```

### Example 2: Scrape Blog Posts

```python
from ingestors.beautifulsoup_web import crawl

blog_urls = [
    "https://realpython.com/python-list-comprehension/",
    "https://realpython.com/python-decorators/"
]

chunks = crawl(blog_urls)
# Works great for blogs with clean HTML
```

### Example 3: Scrape with Depth

```python
from ingestors.beautifulsoup_web import crawl_with_links

# Scrape main page + linked pages
chunks = crawl_with_links(
    "https://fastapi.tiangolo.com/",
    max_depth=2  # Follow links 2 levels deep
)
```

### Example 4: Check Before Scraping

```python
from ingestors.web_scraper import get_available_methods

methods = get_available_methods()

if methods['jina']:
    print("Using Jina AI (best option)")
    from ingestors.jina_web import crawl
elif methods['beautifulsoup']:
    print("Using BeautifulSoup (fallback)")
    from ingestors.beautifulsoup_web import crawl
else:
    print("No scraping methods available!")
```

---

## 🎉 Summary

**You now have 4 web scraping options:**

1. ⭐ **Jina AI** - Use this first (FREE, no setup)
2. 🔧 **BeautifulSoup** - Fallback for simple sites
3. 🐝 **ScrapingBee** - For blocked/JS sites (optional)
4. 🔥 **Firecrawl** - Original method (optional)

**Best practice:** Use unified scraper with `method="auto"` for automatic fallback!

**No API keys needed** to get started - Jina AI and BeautifulSoup work immediately! 🚀
