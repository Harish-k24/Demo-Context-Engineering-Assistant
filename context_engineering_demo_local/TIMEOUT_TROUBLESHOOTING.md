# ⏱️ Query Timeout Troubleshooting Guide

## 🎯 Quick Fix

If you're experiencing **"Query timed out"** errors, try these solutions in order:

### 1️⃣ Increase Timeout in UI (Fastest)

1. Open the Streamlit UI at http://localhost:8501
2. Go to **Sidebar → Advanced Settings**
3. Increase **Query Timeout** slider:
   - 60s for text-only mode (fast)
   - 120s for LLM synthesis (default)
   - 180s+ for web scraping enabled

### 2️⃣ Disable Slow Features (Recommended)

Edit `.env` file and set:

```bash
# Fast mode: Disable LLM synthesis (saves 60-90s)
DISABLE_LLM_SYNTHESIS=true

# Skip web scraping (saves 10-20s)
ENABLE_WEB_FALLBACK=false
```

Then restart the services:
```powershell
.\start_all.ps1
```

### 3️⃣ Optimize Configuration

Edit `.env` for better performance:

```bash
# Reduce arXiv timeout
ARXIV_SEARCH_TIMEOUT=20

# Set reasonable query timeout
QUERY_TIMEOUT=120
```

---

## 📊 Performance Breakdown

Understanding where time is spent during query processing:

| Component | Time (CPU) | Time (GPU) | Can Disable? |
|-----------|-----------|-----------|--------------|
| Vector Search (FAISS) | 0.02s | 0.02s | ❌ No (core) |
| Text Synthesis | <1s | <1s | ❌ No (fallback) |
| **Ollama LLM** | **60-90s** | **5-10s** | ✅ Yes (`DISABLE_LLM_SYNTHESIS=true`) |
| **Web Scraping** | **10-20s** | **10-20s** | ✅ Yes (`ENABLE_WEB_FALLBACK=false`) |
| arXiv Search | 5-10s | 5-10s | ⚠️ Partial (`enable_realtime_arxiv=false`) |

### Total Expected Time

- **Fast Mode** (text-only): <2s
- **Quality Mode** (Ollama CPU): 60-90s
- **Quality + Web** (Ollama + Web): 70-110s
- **GPU Mode** (Ollama GPU): 5-15s

---

## 🚀 Speed Optimization Strategies

### Strategy 1: Fast Text-Only Mode (Recommended for Quick Results)

**Configuration:**
```bash
# .env
DISABLE_LLM_SYNTHESIS=true
ENABLE_WEB_FALLBACK=false
QUERY_TIMEOUT=60
```

**Result:** ~2s per query ⚡

**Trade-off:** Basic text synthesis instead of AI-generated answers

---

### Strategy 2: GPU Acceleration (Best Quality + Speed)

**Setup:**
1. Install Ollama with GPU support
2. Check GPU availability: `nvidia-smi`
3. Restart Ollama

**Configuration:**
```bash
# .env
DISABLE_LLM_SYNTHESIS=false
OLLAMA_MODEL=llama3.2
QUERY_TIMEOUT=30
```

**Result:** ~10s per query with AI quality ✨

**Requirements:** NVIDIA GPU with CUDA support

---

### Strategy 3: OpenAI API (Fastest AI)

**Configuration:**
```bash
# .env
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-3.5-turbo
DISABLE_LLM_SYNTHESIS=false
QUERY_TIMEOUT=30
```

**Result:** ~3-5s per query with best quality 🎯

**Trade-off:** Costs ~$0.002 per query

---

### Strategy 4: Hybrid Mode (Balance)

**Configuration:**
```bash
# .env
DISABLE_LLM_SYNTHESIS=false
ENABLE_WEB_FALLBACK=false  # Disable web, keep LLM
QUERY_TIMEOUT=120
```

**Result:** ~70s per query with AI answers but no web delay

---

## 🛠️ Advanced Troubleshooting

### Problem: Timeout even in fast mode

**Possible Causes:**
1. FAISS index corruption
2. Network issues (if using external APIs)
3. Low system resources

**Solutions:**

**A. Rebuild FAISS Index:**
```powershell
# In Streamlit UI sidebar
Click "🔄 Rebuild Index"
```

Or via Python:
```python
from vector.faiss_store import clear_index
clear_index()
# Then rebuild from data/docs/
```

**B. Check System Resources:**
```powershell
# Monitor CPU/Memory
Get-Process | Sort-Object CPU -Descending | Select-Object -First 5
```

**C. Check API Connectivity:**
```powershell
# Test Ollama
curl http://localhost:11434/api/tags

# Test FastAPI
curl http://localhost:8000/
```

---

### Problem: Inconsistent timeout (sometimes works, sometimes doesn't)

**Possible Causes:**
1. Web scraping failures
2. arXiv API rate limiting
3. LLM model not loaded

**Solutions:**

**A. Disable problematic features:**
```bash
# .env - Start minimal
ENABLE_WEB_FALLBACK=false
DISABLE_LLM_SYNTHESIS=true
```

Test queries, then re-enable one feature at a time.

**B. Increase retry tolerance:**
```bash
# .env
ARXIV_SEARCH_TIMEOUT=30  # Give arXiv more time
QUERY_TIMEOUT=180        # Increase overall timeout
```

---

### Problem: First query slow, subsequent queries fast

**Cause:** Model loading time

**Solution:** This is normal behavior
- First query: 4-5s (loads embedding model)
- Subsequent queries: 0.02s

To pre-load:
```python
# Run once at startup
from vector.embed import get_model
get_model()  # Pre-loads model
```

---

## 📈 Monitoring Query Performance

### Add Performance Logging

Check logs for timing information:

```bash
# View app_ui.log
tail -f app_ui.log

# Look for:
# "Query successful. Retrieved X sources in Y.YYs"
```

### Check Individual Components

**Test Vector Search:**
```python
from vector.embed import encode
from vector.faiss_store import search
import time

start = time.time()
qv = encode(["test query"])[0]
results = search(qv, topk=6)
print(f"Search took: {time.time() - start:.2f}s")
```

**Test LLM Synthesis:**
```python
from agents.synth_agent import synthesize_answer
import time

chunks = [{"text": "Test", "source": "test.md"}]
start = time.time()
answer = synthesize_answer("test query", chunks)
print(f"Synthesis took: {time.time() - start:.2f}s")
```

---

## 🎯 Recommended Configurations

### For Development (Speed Priority)
```bash
DISABLE_LLM_SYNTHESIS=true
ENABLE_WEB_FALLBACK=false
QUERY_TIMEOUT=60
```

### For Production (Quality Priority)
```bash
DISABLE_LLM_SYNTHESIS=false  # Use LLM
ENABLE_WEB_FALLBACK=true     # Enable web fallback
QUERY_TIMEOUT=180            # Allow time for quality
OPENAI_API_KEY=sk-...        # Use OpenAI if available
```

### For Demo (Balance)
```bash
DISABLE_LLM_SYNTHESIS=false
ENABLE_WEB_FALLBACK=false    # LLM yes, web no
QUERY_TIMEOUT=120
OLLAMA_MODEL=llama3.2        # Fast local model
```

---

## 🆘 Still Having Issues?

1. **Check the logs:**
   - `app_ui.log` - UI logs
   - FastAPI terminal - API logs

2. **Run diagnostic:**
   ```powershell
   python verify_system.py
   ```

3. **Test individual components:**
   ```powershell
   python test_performance.py
   ```

4. **Reset to defaults:**
   ```powershell
   # Backup current .env
   Copy-Item .env .env.backup
   
   # Use fast mode
   (Get-Content .env) -replace 'DISABLE_LLM_SYNTHESIS=false', 'DISABLE_LLM_SYNTHESIS=true' | Set-Content .env
   ```

5. **Check GitHub Issues:**
   - Search for similar timeout issues
   - Open a new issue with logs and configuration

---

## 💡 Performance Tips

1. **Use SSD for FAISS index** - Faster disk I/O
2. **Increase RAM** - Better for large indexes
3. **Close other applications** - Free up CPU/memory
4. **Use wired connection** - Better for web scraping
5. **Cache embedding model** - Faster startup
6. **Limit top_k sources** - Faster filtering (use 3-6 instead of 12)
7. **Clean temporary content** - Faster searches
   ```python
   from vector.faiss_store import cleanup_temporary_content
   cleanup_temporary_content(max_age_days=1)
   ```

---

## 📚 Related Documentation

- [TESTING_GUIDE.md](TESTING_GUIDE.md) - Performance tests
- [OLLAMA_GUIDE.md](OLLAMA_GUIDE.md) - LLM optimization
- [README.md](README.md) - General setup
- [.env](.env) - Configuration reference

---

**Last Updated:** November 24, 2025  
**Version:** 1.1.0
