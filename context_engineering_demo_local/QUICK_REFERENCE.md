# 🚀 Quick Reference - Context Engineering Assistant

## 🎯 Latest Feature: Metadata Filtering (v1.1.0)

**Problem Solved:** Search results are now clean and consistent across queries!

**What's New:**
- ✅ Temporary arXiv content tagged with timestamps
- ✅ Searches exclude temporary content by default
- ✅ Automatic cleanup of stale content (7 days TTL)
- ✅ Index statistics showing permanent vs. temporary chunks

**Quick Commands:**
```powershell
# View index stats
python manage_index.py stats

# Clean stale temporary content
python manage_index.py cleanup 7

# Remove all temporary content
python manage_index.py clear-temp
```

**Configuration:**
```bash
# In .env file
ENABLE_ARXIV_AUTO_INDEX=true  # Enable auto-indexing
ARXIV_AUTO_INDEX_TTL=7        # Keep for 7 days
```

📖 **Full Documentation:** [METADATA_FILTERING_GUIDE.md](METADATA_FILTERING_GUIDE.md)

---

## Single Command Startup

```powershell
cd context_engineering_demo_local
.\start_all.ps1
```

**That's it!** This single command will:
- ✅ Check Python installation
- ✅ Automatically install missing dependencies
- ✅ Start FastAPI backend (port 8000)
- ✅ Start Streamlit UI (port 8501)
- ✅ Open browser to http://localhost:8501

---

## What Gets Installed Automatically

The `start_all.ps1` script checks and installs these packages if missing:
- `faiss-cpu` - Vector search engine
- `sentence-transformers` - Embedding models
- `fastapi` - REST API framework
- `uvicorn` - ASGI server
- `streamlit` - Web UI framework
- `httpx` - HTTP client
- `python-dotenv` - Environment variables
- `langchain-ollama` - Ollama LLM integration
- `langchain-openai` - OpenAI LLM integration (optional)
- `langchain-core` - LangChain core

---

## 🤖 LLM Options (Optional)

The system works with **3 LLM modes** with automatic fallback:

### Option 1: Ollama (Recommended - Free & Local)
```powershell
# Quick setup
.\setup_ollama.ps1

# Or manual
ollama serve                # Start service
ollama pull llama3.2        # Download model
```

### Option 2: OpenAI (Cloud - Requires API Key)
```bash
# Edit .env file
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-3.5-turbo
```

### Option 3: Text Synthesis (Default Fallback)
No setup needed - works automatically if no LLM is available.

**Fallback Order:** OpenAI → Ollama → Text Synthesis

---

## How to Stop Services

### Option 1: Close the Windows
Simply close the two PowerShell windows that opened (FastAPI and Streamlit)

### Option 2: Kill All Python Processes
```powershell
Stop-Process -Name python -Force
```

### Option 3: Kill Specific Ports
```powershell
# Kill FastAPI (port 8000)
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process -Force

# Kill Streamlit (port 8501)
Get-Process -Id (Get-NetTCPConnection -LocalPort 8501).OwningProcess | Stop-Process -Force
```

---

## Endpoints

| Service | URL | Purpose |
|---------|-----|---------|
| **Streamlit UI** | http://localhost:8501 | Main interface |
| **FastAPI Docs** | http://localhost:8000/docs | API documentation |
| **Health Check** | http://localhost:8000/ | API status |

---

## Example Queries

Try these in the Streamlit UI:

1. **Machine Learning**
   > "What are the main types of machine learning?"

2. **Python Programming**
   > "Explain Python decorators with examples"

3. **Data Science**
   > "What is the difference between supervised and unsupervised learning?"

4. **Real-time Research** (uses arXiv)
   > "Latest advances in transformer models"

---

## Troubleshooting

### Port Already in Use
```powershell
# Check what's using port 8000 or 8501
Get-NetTCPConnection -LocalPort 8000
Get-NetTCPConnection -LocalPort 8501

# Kill the process
Stop-Process -Id <PID> -Force
```

### Dependencies Not Installing
```powershell
# Manual installation
py -m pip install -r requirements.txt
```

### API Not Responding
```powershell
# Check if API is running
Test-NetConnection -ComputerName localhost -Port 8000

# Restart just the API
py -m uvicorn app.app:app --reload --port 8000
```

### Streamlit Not Loading
```powershell
# Check if Streamlit is running
Test-NetConnection -ComputerName localhost -Port 8501

# Restart just Streamlit
py -m streamlit run app_ui.py --server.port 8501
```

### Query Timeout (Read timeout=30 or 120)

**Cause:** Ollama LLM synthesis can be slow, especially on first run

**Solutions:**
```powershell
# Option 1: Wait longer - first query with Ollama is slowest
# Subsequent queries are much faster due to caching

# Option 2: Check Ollama is responding
Invoke-WebRequest http://localhost:11434/api/tags

# Option 3: Use faster Ollama model
# Edit .env: OLLAMA_MODEL=llama3.2  # Smaller/faster than gemma3:4b

# Option 4: Disable real-time arXiv
# Uncheck "Enable real-time arXiv" in UI sidebar

# Option 5: Use text fallback instead of LLM
# Stop Ollama service temporarily
Stop-Process -Name ollama -Force
```

**Normal behavior:**
- First query: 30-60 seconds (model loading)
- Subsequent queries: 5-15 seconds (faster)
- With real-time arXiv: +10-20 seconds

---

## File Structure

```
context_engineering_demo_local/
├── start_all.ps1          ⭐ MAIN STARTUP SCRIPT
├── app_ui.py              📱 Streamlit interface
├── orchestrate.py         🎯 Query orchestration
├── requirements.txt       📦 Dependencies
├── .env                   ⚙️ Configuration
├── faiss_db/              💾 Vector index (auto-created)
├── data/docs/             📚 Your documents
├── app/
│   └── app.py            🔌 FastAPI backend
└── vector/
    └── faiss_store.py    🔍 Vector search
```

---

## Configuration (.env)

Default configuration works out of the box:
```bash
FAISS_INDEX_DIR=./faiss_db
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

Optional (for advanced features):
```bash
OPENAI_API_KEY=sk-...        # For AI agents
FIRECRAWL_API_KEY=fc-...     # For web scraping
```

---

## Adding Documents

1. Place your `.md` files in `data/docs/`
2. Restart the system or rebuild the index
3. Documents are automatically indexed on startup

---

## Need Help?

- 📖 Full documentation: [README.md](README.md)
- 🚀 Startup guide: [docs/STARTUP_COMPLETE.md](docs/STARTUP_COMPLETE.md)
- 🔑 API keys: [docs/API_KEYS_GUIDE.md](docs/API_KEYS_GUIDE.md)
- 📊 Migration info: [MIGRATION_SUMMARY.md](MIGRATION_SUMMARY.md)

---

**Version:** FAISS Edition (No Docker Required)  
**Last Updated:** November 23, 2025
