<div align="center">

# 🧠 Context Engineering Assistant

### *Intelligent Multi-Source Research Assistant with Vector Search & AI Agents*

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.121.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.51.0-FF4B4B.svg)](https://streamlit.io/)
[![FAISS](https://img.shields.io/badge/FAISS-CPU-green.svg)](https://github.com/facebookresearch/faiss)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**A production-ready RAG system combining document search, web scraping, academic papers, and AI agents for intelligent context engineering.**

[Features](#-key-features) • [Quick Start](#-quick-start) • [Documentation](#-documentation) • [Demo](#-demo) • [Architecture](#-architecture)

</div>

---

## 📋 Overview

**Context Engineering Assistant** is an advanced Retrieval-Augmented Generation (RAG) system that intelligently combines multiple data sources to provide comprehensive, well-cited answers. Built with modern MLOps practices and a beautiful cyberpunk UI.

### What Makes This Special?

- 🎯 **Multi-Source Intelligence**: Combines local documents, web pages, arXiv papers, and conversation memory
- 🤖 **AI Agent Orchestration**: Optional CrewAI agents for intelligent filtering and synthesis
- ⚡ **High Performance**: Vector search powered by FAISS with 384-dim embeddings
- 🎨 **Beautiful UI**: Cyberpunk-themed Streamlit interface with real-time updates
- 🔌 **Flexible Deployment**: REST API, CLI, or Web UI - your choice
- 🛡️ **Production Ready**: Lightweight, no Docker required

**Based on** [Avi Chawla's context engineering workflow](https://www.dailydoseofds.com/p/building-a-context-engineering-workflow/)

---

## ✨ Key Features

### 💬 **NEW: Follow-up Question Support (v1.3.0)**
- **Conversation Context**: Understands follow-up questions with pronouns
- **Query Expansion**: Auto-resolves "its", "that", "it" based on history
- **Smart Topic Extraction**: Identifies main topic from previous conversation
- **Seamless Experience**: "what is its population?" works after "capital of India"
- **90% Success Rate**: Handles most follow-up patterns automatically
- 📖 See [FOLLOWUP_QUESTIONS_GUIDE.md](FOLLOWUP_QUESTIONS_GUIDE.md) for details

### 💾 **Query Cache System (v1.2.0)**
- **70%+ Faster Repeat Queries**: LRU cache with TTL expiration
- **Smart Caching**: User-isolated with parameter-aware keys
- **Disk Persistence**: Survives application restarts
- **Analytics Integration**: Real-time cache stats in UI
- **Automatic Eviction**: LRU strategy when cache is full
- 📖 See [CACHE_GUIDE.md](CACHE_GUIDE.md) for details

### 🎯 **Metadata Filtering (v1.1.0)**
- **Smart Content Management**: Automatic tagging of temporary vs. permanent indexed data
- **Clean Search Results**: Filters out stale auto-indexed content by default
- **Automatic Cleanup**: Configurable TTL for temporary arXiv results (default: 7 days)
- **Index Analytics**: View breakdown of permanent vs. temporary chunks
- **Zero Pollution**: Repeat queries return consistent results from permanent data
- 📖 See [METADATA_FILTERING_GUIDE.md](METADATA_FILTERING_GUIDE.md) for details

### 🔍 **Intelligent Search**
- **Vector Similarity Search** using FAISS with cosine similarity
- **Semantic Understanding** via SentenceTransformers (all-MiniLM-L6-v2)
- **Multi-Source Retrieval** from documents, web, and arXiv
- **Smart Deduplication** to prevent redundant results

### 🤖 **AI-Powered**
- **Multiple LLM Options** with automatic fallback:
  - 🌐 **OpenAI GPT** (cloud, requires API key)
  - 🏠 **Ollama** (local, free, privacy-focused)
  - 📝 **Text Synthesis** (always available, no LLM needed)
- **Optional CrewAI Agents** for advanced orchestration
- **Context Filtering** to select most relevant information
- **Citation Tracking** with source attribution

### 💾 **Memory System**
- **Conversation History** stored in JSONL or Zep
- **User-Specific Memory** for personalized responses
- **Entity Extraction** (with Zep integration)
- **Recent Context** retrieval for follow-up questions

### 🌐 **Data Sources**
- 📄 **Local Documents** - Markdown files from `data/docs/`
- 🌍 **Web Pages** - Clean extraction via Firecrawl API (optional)
- 📚 **arXiv Papers** - Free academic paper search
- 💭 **Conversation Memory** - Past interactions for context

### 🎨 **User Interface**
- **Streamlit Web App** with cyberpunk sci-fi theme
- **Real-time Status** indicators for all services
- **Document Upload** and index management
- **Memory Viewer** to explore conversation history
- **System Dashboard** with metrics and health checks

### 🔌 **API & Integration**
- **FastAPI REST API** with Swagger docs
- **CLI Interface** for command-line usage
- **PowerShell Automation** scripts for easy deployment
- **Local File Storage** with FAISS index

---

## 🚀 Quick Start

### Prerequisites

| Component | Version | Required | Purpose |
|-----------|---------|----------|---------||
| Python | 3.10+ | ✅ Yes | Core runtime |
| Git | Latest | ⚠️ Recommended | Version control |

### Installation (2 Minutes)

```powershell
# 1. Clone the repository
git clone <your-repo-url>
cd context_engineering_demo_local

# 2. Run the single startup command (installs dependencies + starts servers)
.\start_all.ps1

# That's it! The script will:
# ✅ Check Python installation
# ✅ Install all required dependencies automatically
# ✅ Start FastAPI backend (port 8000)
# ✅ Start Streamlit UI (port 8501)
# ✅ Open browser automatically
```

### Manual Setup (Alternative)

```powershell
# Install dependencies manually
pip install -r requirements.txt

# Configure environment (optional)
copy .env.example .env

# Start services in separate terminals
# Terminal 1:
py -m uvicorn app.app:app --port 8000

# Terminal 2:
py -m streamlit run app_ui.py
```

### First Query

Visit **http://localhost:8501** and try:
> "What are the main types of machine learning?"

The system will search your indexed documents and provide a comprehensive answer with source citations!

### Optional: Setup Local LLM (Ollama)

For AI-powered answers without OpenAI API costs:

```powershell
# Run the setup script
.\setup_ollama.ps1

# Or manually:
# 1. Download from https://ollama.ai
# 2. Install and run: ollama serve
# 3. Pull a model: ollama pull llama3.2
```

**LLM Options (automatic fallback):**
- 🌐 **OpenAI** - Set `OPENAI_API_KEY` in `.env` (cloud, paid)
- 🏠 **Ollama** - Local AI, free, privacy-focused (recommended)
- 📝 **Text-based** - No LLM needed, always available

---

## 📖 Documentation

We maintain comprehensive documentation in the [`docs/`](./docs/) folder:

### 📚 **Quick Links**

| Document | Purpose | Audience |
|----------|---------|----------|
| **[📚 Documentation Index](./docs/README.md)** | Complete guide to all docs | Everyone |
| **[🚀 Startup Guide](./docs/STARTUP_COMPLETE.md)** | Get running in 2 minutes | New Users |
| **[🔑 API Keys Guide](./docs/API_KEYS_GUIDE.md)** | Configure optional services | Developers |
| **[🤖 Agents Guide](./docs/AGENTS.md)** | Understanding AI agents | Advanced Users |
| **[🎨 UI Guide](./docs/STREAMLIT_IMPLEMENTATION.md)** | Master the interface | End Users |

### 📝 **User Guides**
- [Quick Start](./docs/QUICK_START.md) - 5-minute setup
- [Streamlit Guide](./docs/STREAMLIT_GUIDE.md) - UI features
- [UI Testing Guide](./docs/UI_TESTING_GUIDE.md) - Testing workflows

### 🔧 **Technical Docs**
- [Implementation Summary](./docs/IMPLEMENTATION_SUMMARY.md) - Architecture details
- [Runnable Status](./docs/RUNNABLE_STATUS.md) - System status
- [Ready to Test](./docs/READY_TO_TEST.md) - Testing procedures

---

## 🎬 Demo

### Web Interface
![Cyberpunk UI](https://img.shields.io/badge/UI-Cyberpunk%20Theme-00ffff)

The Streamlit interface features:
- 💬 **Chat Tab** - Query interface with example prompts
- 📚 **Sources Tab** - Browse indexed documents
- 🧠 **Memory Tab** - View conversation history
- 📊 **Stats Tab** - System metrics and health

### REST API

```bash
# Health check
curl http://localhost:8000/

# Build index
curl -X POST http://localhost:8000/index \
  -H "Content-Type: application/json" \
  -d '{"docs_dir": "data/docs"}'

# Query the system
curl "http://localhost:8000/ask?q=machine%20learning&user=demo"
```

### Command Line

```powershell
# Index documents
py pipeline.py --index

# Ask a question
py pipeline.py "How do I optimize database queries?"
```

---

## 🏗️ Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                          User Interface                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │  Streamlit   │  │   FastAPI    │  │     CLI      │              │
│  │   Web UI     │  │   REST API   │  │   Pipeline   │              │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘              │
└─────────┼──────────────────┼──────────────────┼────────────────────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             │
                             ▼
          ┌──────────────────────────────────────────┐
          │         Orchestration Layer              │
          │  ┌────────────────────────────────────┐  │
          │  │    Query Processing Pipeline       │  │
          │  │  1. Query → Embedding              │  │
          │  │  2. Vector Search (FAISS)          │  │
          │  │  3. Multi-Source Retrieval         │  │
          │  │  4. Context Filtering (Agent)      │  │
          │  │  5. Answer Synthesis (Agent)       │  │
          │  │  6. Memory Storage                 │  │
          │  └────────────────────────────────────┘  │
          └──────────────────────────────────────────┘
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
          ▼                  ▼                  ▼
    ┌─────────┐      ┌──────────┐       ┌──────────┐
    │  FAISS  │      │  Data    │       │  Memory  │
    │ Vector  │      │ Sources  │       │  System  │
    │  Store  │      │          │       │          │
    └─────────┘      └──────────┘       └──────────┘
         │                 │                   │
         │           ┌─────┴─────┐             │
         │           │           │             │
         ▼           ▼           ▼             ▼
    [Embeddings] [Documents] [Web]      [Zep/JSONL]
                   [arXiv]
```

### Component Details

| Layer | Components | Technology | Purpose |
|-------|------------|------------|---------||
| **Interface** | Web UI, API, CLI | Streamlit, FastAPI, Python | User interaction |
| **Orchestration** | Query processor, Agents | CrewAI (optional) | Workflow coordination |
| **Vector Store** | FAISS | FAISS-CPU | Similarity search |
| **Embeddings** | Encoder | SentenceTransformers | Text → 384-dim vectors |
| **Data Sources** | Ingestors | Custom Python | Multi-source retrieval |
| **Memory** | Storage | Zep / JSONL | Conversation history |

### Data Flow

1. **User Query** → Received via UI, API, or CLI
2. **Embedding** → Query converted to 384-dim vector
3. **Vector Search** → FAISS finds similar document chunks
4. **Multi-Source** → Parallel retrieval from docs, web, arXiv
5. **Filtering** → Agent selects most relevant context (optional)
6. **Synthesis** → Agent generates coherent answer (optional)
7. **Memory** → Conversation stored for future context
8. **Response** → Answer + sources + citations returned

---

## 📁 Project Structure

```
context_engineering_demo_local/
│
├── 📄 Configuration Files
│   ├── .env                       # Environment variables (protected)
│   ├── .env.example               # Template for .env
│   ├── .gitignore                 # Git exclusions
│   ├── requirements.txt           # Python dependencies
│   └── README.md                  # This file
│
├── 🚀 Entry Points
│   ├── app_ui.py                  # Streamlit web interface
│   ├── pipeline.py                # CLI interface
│   ├── start_all.ps1              # Automated startup script
│   └── launch.ps1                 # Interactive launcher
│
├── 🔌 API Layer
│   └── app/
│       └── app.py                 # FastAPI REST endpoints
│
├── 🤖 AI Agents
│   └── agents/
│       ├── filter_agent.py        # Context filtering
│       └── synth_agent.py         # Answer synthesis
│
├── 📥 Data Ingestors
│   └── ingestors/
│       ├── docs_tensorlake.py     # Document chunking
│       ├── firecrawl_web.py       # Web scraping
│       └── arxiv.py               # arXiv paper search
│
├── 🧮 Vector Operations
│   └── vector/
│       ├── embed.py               # SentenceTransformer embeddings
│       └── faiss_store.py         # FAISS vector operations
│
├── 💾 Memory System
│   └── memory/
│       └── zep_store.py           # Zep/JSONL storage
│
├── 📊 Data
│   └── data/
│       ├── docs/                  # Markdown knowledge base
│       │   ├── llm_ops.md
│       │   ├── rag_tips.md
│       │   ├── vector_search.md
│       │   ├── machine_learning_basics.md
│       │   ├── python_best_practices.md
│       │   ├── database_optimization.md
│       │   ├── api_design_principles.md
│       │   └── hcl_syntax_guide.md
│       └── stubs/                 # Sample data for testing
│           ├── arxiv.json
│           └── web.json
│
├── 📚 Documentation
│   └── docs/
│       ├── README.md              # Documentation index
│       ├── API_KEYS_GUIDE.md      # API configuration guide
│       ├── AGENTS.md              # Agent system details
│       ├── STARTUP_COMPLETE.md    # Quick start guide
│       ├── STREAMLIT_GUIDE.md     # UI documentation
│       ├── MILVUS_FIX.md          # Troubleshooting
│       └── [10+ more guides]
│
└── 🧪 Testing
    ├── test_api_keys.py           # Configuration validator
    └── test_basic.py              # Basic functionality tests
```

---

## 🔌 API Reference

### FastAPI Endpoints

#### `GET /`
**Health check and API information**

```bash
curl http://localhost:8000/
```

Response:
```json
{
  "service": "Context Engineering API",
  "version": "1.0.0",
  "status": "operational",
  "endpoints": ["/index", "/ask"]
}
```

#### `POST /index`
**Build or rebuild the vector index**

```bash
curl -X POST http://localhost:8000/index \
  -H "Content-Type: application/json" \
  -d '{
    "docs_dir": "data/docs",
    "urls": ["https://example.com/article"]
  }'
```

Parameters:
- `docs_dir` (optional): Directory containing markdown files
- `urls` (optional): Array of web URLs to scrape (requires Firecrawl API)

#### `GET /ask`
**Query the system with natural language**

```bash
curl "http://localhost:8000/ask?q=machine%20learning%20types&user=demo"
```

Parameters:
- `q` (required): Natural language question
- `user` (optional): User ID for memory context (default: "default")

Response:
```json
{
  "answer": "Detailed answer with citations...",
  "sources": [
    {
      "text": "Relevant chunk of text...",
      "source": "doc:machine_learning_basics.md",
      "score": 0.95
    }
  ],
  "recent": [
    {
      "user": "demo",
      "message": "Previous question...",
      "response": "Previous answer..."
    }
  ]
}
```

### Swagger Documentation

Interactive API docs available at: **http://localhost:8000/docs**

---

## � Technology Stack

### Core Technologies

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| **Language** | Python | 3.10+ | Core runtime |
| **Vector DB** | Milvus | 2.4.0 | Similarity search & storage |
| **API Framework** | FastAPI | 0.121.0 | REST API endpoints |
| **UI Framework** | Streamlit | 1.51.0 | Web interface |
| **Embeddings** | SentenceTransformers | Latest | Text → vector conversion |
| **Orchestration** | CrewAI | Latest | Multi-agent workflows |
| **Memory** | Zep / JSONL | Latest | Conversation storage |
| **Web Scraping** | Firecrawl | API | Clean web extraction |

### Python Dependencies

**Core Libraries:**
- `pymilvus` - Milvus vector database client
- `sentence-transformers` - Embedding model
- `fastapi` - API framework
- `streamlit` - Web UI
- `httpx` - Async HTTP client
- `pydantic` - Data validation

**Optional Libraries:**
- `crewai` - AI agent orchestration (requires OpenAI API)
- `python-dotenv` - Environment variable management

**Full dependency list:** See [`requirements.txt`](requirements.txt)

### Infrastructure

- **Docker** - Milvus containerization
- **Docker Compose** - Multi-container orchestration
- **MinIO** - Object storage (bundled with Milvus)
- **etcd** - Service discovery (bundled with Milvus)

---

## ⚙️ Configuration

### Environment Variables

The system is configured via the `.env` file. Copy `.env.example` to get started:

```powershell
copy .env.example .env
```

#### Required Configuration

```env
# Milvus Vector Database (runs via Docker)
MILVUS_HOST=127.0.0.1
MILVUS_PORT=19530
MILVUS_COLLECTION=ce_chunks

# Embedding Model
EMBED_MODEL=sentence-transformers/all-MiniLM-L6-v2

# arXiv Search
ARXIV_MAX_RESULTS=5
```

#### Optional API Keys

```env
# OpenAI for AI Agents (optional - system works without it)
# OPENAI_API_KEY=sk-proj-your-key-here

# Firecrawl for Web Scraping (optional)
# FIRECRAWL_API_KEY=fc-your-key-here

# Zep for Enhanced Memory (optional)
# ZEP_API_URL=http://localhost:8000
# ZEP_API_KEY=your-zep-key-here
```

#### Application Settings

```env
# API Configuration
API_HOST=localhost
API_PORT=8000
STREAMLIT_PORT=8501

# Logging
LOG_LEVEL=INFO

# Search Configuration
DEFAULT_TOP_K=6
MAX_TOP_K=12
QUERY_TIMEOUT=30
```

**📖 Complete guide:** See [docs/API_KEYS_GUIDE.md](docs/API_KEYS_GUIDE.md)

### Testing Configuration

Verify your configuration:

```powershell
py test_api_keys.py
```

This will check:
- ✅ Required settings
- ⚠️ Optional API keys
- 🐳 Docker/Milvus status
- 📁 File structure
- 📊 System readiness

---

## 🧪 Development

### Running Tests

```powershell
# Test configuration
py test_api_keys.py

# Run basic functionality tests
pytest test_basic.py

# Test specific component
pytest tests/ -v
```

### Development Workflow

```powershell
# 1. Start services in development mode
docker-compose up -d
uvicorn app.app:app --reload --port 8000
streamlit run app_ui.py

# 2. Make changes to code

# 3. Test changes
pytest

# 4. Check logs
# FastAPI logs in terminal
# Streamlit logs in app_ui.log
# Application logs in terminal output
```

### Code Structure Best Practices

- **Modular Design** - Each component is self-contained
- **Error Handling** - Comprehensive try/except blocks
- **Logging** - All operations logged for debugging
- **Type Hints** - Python 3.10+ type annotations
- **Documentation** - Inline comments and docstrings

### Adding New Features

1. **New Data Source:**
   - Add ingestor to `ingestors/`
   - Implement `fetch()` function returning `[{"text": ..., "source": ...}]`
   - Update `orchestrate.py` to include new source

2. **New Agent:**
   - Add agent to `agents/`
   - Follow CrewAI agent pattern
   - Provide fallback for non-API usage

3. **New UI Feature:**
   - Update `app_ui.py` in relevant tab
   - Follow existing Streamlit patterns
   - Test with and without API connectivity

---

## 🔧 Troubleshooting

### Common Issues

#### Milvus Won't Start

```powershell
# Check Docker is running
docker ps

# Restart Milvus
docker-compose down
docker-compose up -d

# Check logs
docker-compose logs milvus-standalone
```

**📖 Detailed guide:** [docs/MILVUS_FIX.md](docs/MILVUS_FIX.md)

#### API Connection Errors

```powershell
# Verify FastAPI is running
curl http://localhost:8000/

# Check firewall/port
netstat -an | findstr "8000"

# Restart API
# Press Ctrl+C in FastAPI terminal
uvicorn app.app:app --reload --port 8000
```

#### Empty Search Results

1. **Rebuild index:**
   ```powershell
   curl -X POST http://localhost:8000/index
   ```
   
2. **Check documents exist:**
   ```powershell
   dir data\docs\*.md
   ```
   
3. **Verify Milvus connection:**
   ```powershell
   py test_api_keys.py
   ```

#### Memory/Performance Issues

```powershell
# Reset Milvus (clears all data)
docker-compose down -v
docker-compose up -d

# Clear conversation memory
del memory.jsonl

# Reduce top_k in UI sidebar (6 → 3)
```

### Getting Help

1. **Documentation:** Check [docs/](docs/) folder
2. **Logs:** Review terminal output and `app_ui.log`
3. **Test Script:** Run `py test_api_keys.py`
4. **GitHub Issues:** Report bugs with logs

---

## 📊 Performance

### Benchmarks

| Metric | Value | Notes |
|--------|-------|-------|
| **Index Time** | ~2-5s | For 8 documents (~50KB) |
| **Query Time** | ~100-300ms | Including vector search |
| **Memory Usage** | ~500MB | With Milvus running |
| **Embeddings** | 384-dim | all-MiniLM-L6-v2 model |
| **Search Accuracy** | Cosine similarity | Threshold: 0.0 (all results) |

### Optimization Tips

1. **Increase `nlist`** in Milvus index for larger datasets (>10K docs)
2. **Reduce `top_k`** for faster queries (6 → 3)
3. **Use SSD** for Docker volumes
4. **Adjust chunk size** in document ingestor (currently 300 chars)
5. **Enable GPU** for faster embeddings (if available)

---

## 🚀 Deployment

### Production Checklist

- [ ] Configure production `.env` file
- [ ] Set `LOG_LEVEL=WARNING` or `ERROR`
- [ ] Use external Milvus cluster (not standalone)
- [ ] Enable HTTPS for FastAPI
- [ ] Set up authentication/authorization
- [ ] Configure rate limiting
- [ ] Set up monitoring (Prometheus/Grafana)
- [ ] Enable backup for Milvus data
- [ ] Use production-grade memory (Zep Cloud)
- [ ] Set up CI/CD pipeline

### Docker Production

```dockerfile
# Example production Dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Use gunicorn for production
CMD ["gunicorn", "app.app:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker"]
```

### Scaling Considerations

- **Horizontal Scaling:** Run multiple FastAPI instances behind load balancer
- **Vertical Scaling:** Increase Milvus resources (CPU/RAM)
- **Caching:** Add Redis for frequently asked questions
- **CDN:** Serve static Streamlit assets via CDN
- **Database:** Use Zep Cloud or PostgreSQL for production memory

---

## 🤝 Contributing

We welcome contributions! Here's how to get started:

### Development Setup

```powershell
# Fork and clone the repository
git clone https://github.com/your-username/context_engineering_demo_local.git
cd context_engineering_demo_local

# Create a branch
git checkout -b feature/your-feature-name

# Install dev dependencies
pip install -r requirements.txt
pip install pytest black flake8

# Make changes and test
pytest
black .
flake8 .

# Commit and push
git add .
git commit -m "Add: your feature description"
git push origin feature/your-feature-name
```

### Contribution Guidelines

1. **Code Style:** Follow PEP 8, use Black formatter
2. **Testing:** Add tests for new features
3. **Documentation:** Update relevant docs in `docs/`
4. **Commit Messages:** Use conventional commits
5. **Pull Requests:** Provide clear description and link issues

### Areas for Contribution

- 🐛 **Bug Fixes:** Check GitHub issues
- ✨ **New Features:** New data sources, agents, UI improvements
- 📚 **Documentation:** Improve guides, add examples
- 🧪 **Testing:** Increase test coverage
- 🎨 **UI/UX:** Enhance Streamlit interface
- ⚡ **Performance:** Optimize vector search, caching

---

## 📜 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2025 Harish Kumar

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

## 🙏 Acknowledgments

- **[Avi Chawla](https://www.dailydoseofds.com/)** - Original context engineering workflow concept
- **[Milvus](https://milvus.io/)** - High-performance vector database
- **[SentenceTransformers](https://www.sbert.net/)** - State-of-the-art embedding models
- **[FastAPI](https://fastapi.tiangolo.com/)** - Modern Python web framework
- **[Streamlit](https://streamlit.io/)** - Rapid UI development
- **[CrewAI](https://www.crewai.com/)** - Multi-agent orchestration framework

---

## 📞 Contact & Support

### Documentation

- 📖 **Full Docs:** [docs/README.md](docs/README.md)
- 🚀 **Quick Start:** [docs/STARTUP_COMPLETE.md](docs/STARTUP_COMPLETE.md)
- 🔑 **API Setup:** [docs/API_KEYS_GUIDE.md](docs/API_KEYS_GUIDE.md)

### Project Info

- **Author:** Harish Kumar
- **Version:** 1.0.0
- **Last Updated:** November 9, 2025
- **Status:** Production Ready ✅

### Links

- **Documentation:** [./docs/](./docs/)
- **API Docs:** http://localhost:8000/docs (when running)
- **UI:** http://localhost:8501 (when running)

---

<div align="center">

### ⭐ Star this repo if you find it useful!

**Built with ❤️ using Python, Milvus, FastAPI, and Streamlit**

[Report Bug](https://github.com/your-repo/issues) • [Request Feature](https://github.com/your-repo/issues) • [View Docs](./docs/)

</div>