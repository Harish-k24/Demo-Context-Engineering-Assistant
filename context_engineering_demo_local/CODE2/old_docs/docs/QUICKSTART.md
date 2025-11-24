# Quick Start Guide

## [START] Getting Started in 3 Minutes

### 1. Start Milvus Vector Database

```powershell
docker compose up -d
```

Wait ~30 seconds for Milvus to initialize. Verify with:
```powershell
docker compose ps
```

### 2. Build the Vector Index

```powershell
# Index all markdown files in data/docs/
py pipeline.py --index
```

### 3. Query the System

```powershell
# Ask a question
py pipeline.py "what are best practices for RAG?"
```

## [WEB] Using the FastAPI Interface

### Start the API Server

```powershell
uvicorn app.app:app --reload --port 8000
```

### Build Index via API

```powershell
curl -X POST "http://localhost:8000/index"
```

Or with URLs:
```powershell
curl -X POST "http://localhost:8000/index" -H "Content-Type: application/json" -d '{"docs_dir":"data/docs","urls":["https://example.com"]}'
```

### Query via API

```powershell
curl "http://localhost:8000/ask?q=context%20engineering%20tips"
```

## [TOOL] Configuration

Edit `.env` to configure:
- Milvus connection
- Firecrawl API key (for web scraping)
- Zep API credentials (for enhanced memory)
- arXiv result limits
- Embedding model

## [STATS] What's Happening

1. **Document Ingestion**: Markdown files → chunked → embedded with SentenceTransformers
2. **Vector Storage**: Chunks stored in Milvus with COSINE similarity
3. **Query Processing**: 
   - Query → embedded → search Milvus
   - Retrieve top 12 chunks
   - Filter to top 6 relevant
   - Synthesize answer
   - Store in memory (Zep or JSONL)
4. **Multi-Source**: Combines docs, web (Firecrawl), arXiv, and memory

## 🛑 Stop Services

```powershell
# Stop Milvus
docker compose down

# Stop FastAPI (Ctrl+C in terminal)
```

## 🧹 Reset Everything

```powershell
# Remove all Docker volumes (clears vector DB)
docker compose down -v

# Delete memory file
Remove-Item memory.jsonl -ErrorAction SilentlyContinue
```

## [WRITE] Example Queries

- "How to design context for RAG systems?"
- "What are vector database best practices?"
- "Explain context engineering workflow"
- "arXiv papers on retrieval systems"

## 🐛 Troubleshooting

**Milvus won't start:**
- Ensure Docker Desktop is running
- Check ports 19530, 9091 are available
- Run `docker compose logs` for errors

**Import errors:**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

**No results from queries:**
- Build index first: `py pipeline.py --index`
- Check that `data/docs/` contains .md files

**Firecrawl/Zep not working:**
- These are optional
- System falls back to local docs + arXiv + JSONL memory
