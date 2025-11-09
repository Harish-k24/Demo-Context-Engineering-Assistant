# 🔑 API Keys Configuration Guide

**Version:** 1.0.0  
**Last Updated:** November 9, 2025  
**Purpose:** Complete guide to configuring API keys for Context Engineering Assistant

---

## 📋 Quick Summary

| API Key | Required? | Purpose | Free Tier | Documentation |
|---------|-----------|---------|-----------|---------------|
| **Milvus** | ✅ Required | Vector database | ✅ Free (self-hosted) | Local Docker setup |
| **arXiv** | ✅ Included | Academic papers | ✅ Free (no key needed) | Public API |
| **OpenAI** | ⚠️ Optional | AI agents | ❌ Paid only | [OpenAI Docs](https://platform.openai.com/docs) |
| **Firecrawl** | ⚠️ Optional | Web scraping | ✅ 500 pages/month | [Firecrawl Docs](https://docs.firecrawl.dev) |
| **Zep** | ⚠️ Optional | Enhanced memory | ✅ Limited free tier | [Zep Docs](https://docs.getzep.com) |

---

## 🚀 Quick Start (Minimum Setup)

### Without Any API Keys

The system **fully works** without any external API keys! You only need:

```powershell
# 1. Start Milvus (local Docker)
docker-compose up -d

# 2. Configure .env (already set)
# Uses default settings - no API keys needed

# 3. Run the application
py -m streamlit run app_ui.py
```

**What works without API keys:**
- ✅ Local document search
- ✅ arXiv paper search (free public API)
- ✅ Basic text synthesis
- ✅ Local JSONL memory storage
- ✅ Full UI features

**What's limited:**
- ❌ No web scraping (need Firecrawl)
- ❌ No AI agent synthesis (need OpenAI)
- ❌ No advanced memory (need Zep)

---

## 🔧 Complete Setup Guide

### 1️⃣ Required: Milvus Vector Database

**Already configured!** Runs via Docker - no API key needed.

```env
MILVUS_HOST=127.0.0.1
MILVUS_PORT=19530
MILVUS_COLLECTION=ce_chunks
```

**Setup:**
```powershell
# Start Milvus
docker-compose up -d

# Verify it's running
docker-compose ps
# Should show: milvus-standalone, milvus-minio, milvus-etcd (all healthy)
```

**Troubleshooting:** See [docs/MILVUS_FIX.md](./MILVUS_FIX.md)

---

### 2️⃣ Free: arXiv API

**No configuration needed!** arXiv is a free public API.

```env
ARXIV_MAX_RESULTS=5
```

**How it works:**
- Searches academic papers automatically
- No rate limits for reasonable use
- No authentication required

---

### 3️⃣ Optional: OpenAI API (for AI Agents)

**Purpose:** Enable CrewAI agents for intelligent synthesis and filtering

#### Getting Your API Key

1. **Sign Up:** Visit [platform.openai.com](https://platform.openai.com)
2. **Create Key:** Go to [API Keys](https://platform.openai.com/api-keys)
3. **Copy Key:** Format: `sk-proj-...` (keep it secret!)

#### Configuration

Edit `.env`:
```env
# Uncomment and add your key:
OPENAI_API_KEY=sk-proj-your-actual-api-key-here
```

#### What This Enables

**With OpenAI:**
- ✅ AI-powered answer synthesis
- ✅ Intelligent context filtering
- ✅ Better quality responses
- ✅ Multi-agent orchestration

**Without OpenAI:**
- ✅ Still works with text-based synthesis
- ⚠️ Answers are less sophisticated
- ⚠️ No agent-based filtering

#### Cost Estimate

- **GPT-3.5-turbo:** ~$0.002 per query
- **GPT-4:** ~$0.03 per query
- **Typical usage:** $5-10/month for regular use

#### Testing

```powershell
# Verify API key works
py -c "import os; from crewai import Agent; print('OpenAI configured!' if os.getenv('OPENAI_API_KEY') else 'No API key')"
```

---

### 4️⃣ Optional: Firecrawl API (for Web Scraping)

**Purpose:** Scrape and index web pages with clean markdown extraction

#### Getting Your API Key

1. **Sign Up:** Visit [firecrawl.dev](https://www.firecrawl.dev)
2. **Get Key:** Go to [API Keys](https://www.firecrawl.dev/app/api-keys)
3. **Copy Key:** Format: `fc-...`

#### Configuration

Edit `.env`:
```env
# Uncomment and add your key:
FIRECRAWL_API_KEY=fc-your-actual-api-key-here
```

#### What This Enables

**With Firecrawl:**
- ✅ Scrape web pages via UI or API
- ✅ Clean markdown extraction
- ✅ Index web content alongside docs
- ✅ Multi-page crawling

**Without Firecrawl:**
- ⚠️ Web scraping disabled
- ✅ Local documents still work
- ✅ arXiv papers still work

#### Free Tier

- **500 pages/month** free
- **Paid plans:** Start at $20/month for 5K pages

#### Testing

```powershell
# Test via API
curl -X POST http://localhost:8000/index -H "Content-Type: application/json" -d '{\"urls\": [\"https://example.com\"]}'
```

---

### 5️⃣ Optional: Zep Memory System

**Purpose:** Advanced conversation memory with entity extraction

#### Setup Options

**Option A: Zep Cloud (Recommended)**
1. **Sign Up:** [getzep.com](https://www.getzep.com)
2. **Get Credentials:** API URL + API Key
3. **Configure:**

```env
ZEP_API_URL=https://api.getzep.com
ZEP_API_KEY=your-zep-cloud-api-key
```

**Option B: Self-Hosted Zep**
1. **Run Zep Server:** Follow [Zep deployment guide](https://docs.getzep.com/deployment)
2. **Configure:**

```env
ZEP_API_URL=http://localhost:8000
ZEP_API_KEY=your-local-zep-key  # Optional for local
```

#### What This Enables

**With Zep:**
- ✅ Entity extraction from conversations
- ✅ Long-term memory persistence
- ✅ Semantic memory search
- ✅ User profiling

**Without Zep:**
- ✅ Still works with JSONL file memory
- ⚠️ No entity extraction
- ⚠️ Basic conversation history only

#### Free Tier

- **Zep Cloud:** Free tier available (limited)
- **Self-hosted:** Free (requires infrastructure)

---

## 📝 Environment File Reference

### Complete .env Template

```env
# ========================================
# Required Configuration
# ========================================
MILVUS_HOST=127.0.0.1
MILVUS_PORT=19530
MILVUS_COLLECTION=ce_chunks
EMBED_MODEL=sentence-transformers/all-MiniLM-L6-v2
ARXIV_MAX_RESULTS=5

# ========================================
# Optional API Keys
# ========================================

# OpenAI (for AI agents)
# OPENAI_API_KEY=sk-proj-your-key-here

# Firecrawl (for web scraping)
# FIRECRAWL_API_KEY=fc-your-key-here

# Zep (for enhanced memory)
# ZEP_API_URL=http://localhost:8000
# ZEP_API_KEY=your-zep-key-here

# ========================================
# Application Settings
# ========================================
API_HOST=localhost
API_PORT=8000
STREAMLIT_PORT=8501
LOG_LEVEL=INFO
DEFAULT_TOP_K=6
MAX_TOP_K=12
QUERY_TIMEOUT=30
```

### Using .env.example

```powershell
# Copy template to .env
copy .env.example .env

# Edit .env with your API keys
notepad .env
```

---

## 🔒 Security Best Practices

### 1. Protect Your Keys

```powershell
# ✅ DO: Use environment variables
$env:OPENAI_API_KEY="sk-..."
py app.py

# ❌ DON'T: Hardcode in source code
api_key = "sk-123..."  # NEVER DO THIS
```

### 2. Git Security

`.gitignore` already includes:
```ignore
.env
.env.local
.env.*.local
```

**Verify:**
```powershell
# Check .env is ignored
git status
# Should NOT show .env file
```

### 3. Key Rotation

- **Rotate OpenAI keys:** Every 90 days
- **Monitor usage:** Check [OpenAI usage dashboard](https://platform.openai.com/usage)
- **Revoke compromised keys:** Immediately if exposed

### 4. Use Read-Only Keys

- **OpenAI:** Use restricted API keys when possible
- **Firecrawl:** Use read-only keys for production
- **Zep:** Configure minimum required permissions

### 5. Rate Limiting

```env
# Add to .env for safety
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=3600  # 1 hour
```

---

## 🧪 Testing Your Configuration

### Test Script

Create `test_api_keys.py`:

```python
import os
from dotenv import load_dotenv

load_dotenv()

def test_config():
    print("🔍 Testing API Configuration...\n")
    
    # Required
    print("✅ REQUIRED:")
    print(f"  Milvus Host: {os.getenv('MILVUS_HOST', 'NOT SET')}")
    print(f"  Embed Model: {os.getenv('EMBED_MODEL', 'NOT SET')}")
    
    # Optional
    print("\n⚠️ OPTIONAL:")
    openai = os.getenv('OPENAI_API_KEY')
    print(f"  OpenAI: {'✅ Configured' if openai else '❌ Not set (using fallback)'}")
    
    firecrawl = os.getenv('FIRECRAWL_API_KEY')
    print(f"  Firecrawl: {'✅ Configured' if firecrawl else '❌ Not set (web scraping disabled)'}")
    
    zep = os.getenv('ZEP_API_KEY')
    print(f"  Zep: {'✅ Configured' if zep else '❌ Not set (using JSONL)'}")
    
    print("\n📊 System Status:")
    total = 3  # Required configs
    optional = sum([bool(openai), bool(firecrawl), bool(zep)])
    print(f"  Required: {total}/3 ✅")
    print(f"  Optional: {optional}/3")
    print(f"  System Ready: {'✅ YES' if total == 3 else '❌ NO'}")

if __name__ == "__main__":
    test_config()
```

Run test:
```powershell
py test_api_keys.py
```

### Manual Tests

```powershell
# Test Milvus connection
docker-compose ps

# Test FastAPI with all endpoints
curl http://localhost:8000/

# Test Streamlit UI
py -m streamlit run app_ui.py
# Visit: http://localhost:8501
```

---

## 🆘 Troubleshooting

### Issue: "OPENAI_API_KEY not found"

**Solution:**
```powershell
# Check if .env is loaded
py -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('OPENAI_API_KEY'))"

# If returns None, check:
# 1. .env file exists in project root
# 2. Key is uncommented (no # at start)
# 3. No extra spaces around =
```

### Issue: "Invalid API key"

**Solutions:**
- **OpenAI:** Verify key starts with `sk-` or `sk-proj-`
- **Firecrawl:** Verify key starts with `fc-`
- **Check expiration:** Some keys expire
- **Regenerate:** Create new key in dashboard

### Issue: "Rate limit exceeded"

**Solutions:**
```env
# Reduce concurrent requests
MAX_CONCURRENT_REQUESTS=5

# Add delays
REQUEST_DELAY_MS=1000

# Upgrade tier or wait for reset
```

### Issue: ".env not loading"

**Check:**
```python
# Add to top of your Python files
from dotenv import load_dotenv
load_dotenv()  # Must call this!
```

---

## 📚 Additional Resources

### Official Documentation

- **OpenAI:** [platform.openai.com/docs](https://platform.openai.com/docs)
- **Firecrawl:** [docs.firecrawl.dev](https://docs.firecrawl.dev)
- **Zep:** [docs.getzep.com](https://docs.getzep.com)
- **Milvus:** [milvus.io/docs](https://milvus.io/docs)

### Project Documentation

- **[README.md](../README.md)** - Project overview
- **[AGENTS.md](./AGENTS.md)** - Agent system details
- **[STARTUP_COMPLETE.md](./STARTUP_COMPLETE.md)** - Quick start guide
- **[MILVUS_FIX.md](./MILVUS_FIX.md)** - Milvus troubleshooting

### Community & Support

- **GitHub Issues:** Report bugs and request features
- **Documentation:** All guides in `docs/` folder
- **Examples:** See `data/stubs/` for sample data

---

## 📋 Checklist

### Initial Setup
- [ ] Copy `.env.example` to `.env`
- [ ] Configure Milvus settings (default OK)
- [ ] Start Milvus: `docker-compose up -d`
- [ ] Test Milvus: `docker-compose ps`
- [ ] Install packages: `pip install -r requirements.txt`

### Optional API Keys (as needed)
- [ ] Get OpenAI API key → Add to `.env`
- [ ] Get Firecrawl API key → Add to `.env`
- [ ] Setup Zep (cloud or self-hosted) → Add to `.env`

### Security
- [ ] Verify `.env` in `.gitignore`
- [ ] Never commit `.env` to Git
- [ ] Use `.env.example` for templates
- [ ] Rotate keys regularly

### Testing
- [ ] Run `py test_api_keys.py`
- [ ] Start FastAPI: `uvicorn app.app:app --reload`
- [ ] Start UI: `py -m streamlit run app_ui.py`
- [ ] Test a query through UI
- [ ] Verify memory storage works

---

**Last Updated:** November 9, 2025  
**Maintained by:** Harish Kumar  
**Version:** 1.0.0
