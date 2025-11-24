# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2025-11-23

### 🎯 Major Feature: Metadata Filtering

#### Added
- **Metadata Filtering System** for FAISS vector store
  - Tags all auto-indexed arXiv content as "temporary" with timestamps
  - Separates permanent indexed data from temporary query results
  - Prevents index pollution from real-time arXiv searches
  - Configurable TTL for automatic cleanup of stale content
  
- **Enhanced Metadata Structure**
  - `timestamp`: ISO timestamp when content was indexed
  - `query_id`: MD5 hash of source query (for tracking auto-indexed content)
  - `is_temporary`: Boolean flag for temporary vs. permanent content
  - Automatic migration of existing indexes to new format
  
- **Filtered Search Capabilities**
  - `exclude_temporary` parameter to filter out auto-indexed content
  - `max_age_days` parameter to exclude old content
  - Default behavior: searches only permanent data for clean results
  
- **Automatic Cleanup System**
  - Runs before each query to remove stale temporary content
  - Configurable TTL via `ARXIV_AUTO_INDEX_TTL` (default: 7 days)
  - Preserves permanent indexed data while cleaning temporary content
  
- **Index Management Tools**
  - `manage_index.py` CLI utility for stats and cleanup
  - Commands: `stats`, `cleanup`, `clear-temp`, `clear-all`
  - UI controls in Streamlit sidebar for cleanup and statistics
  
- **New API Functions**
  - `get_index_stats()`: View permanent vs. temporary content breakdown
  - `cleanup_temporary_content()`: Remove content by age or query ID
  - `clear_temporary_only()`: Remove all temporary content
  
- **Configuration Options**
  - `ENABLE_ARXIV_AUTO_INDEX`: Toggle auto-indexing (default: true)
  - `ARXIV_AUTO_INDEX_TTL`: Days to keep temporary content (default: 7)

#### Changed
- **Search Behavior**
  - Now excludes temporary content by default for consistent results
  - Repeat queries return clean results from permanent index
  - Optional `include_temporary` parameter for debugging
  
- **Auto-Indexing**
  - arXiv results tagged with `source="arxiv:auto"` instead of `"arxiv"`
  - Query ID generated from MD5 hash of original query
  - Timestamp and temporary flag added to all auto-indexed content
  
- **Orchestration**
  - `run_query()` now cleans up stale content before searching
  - Shows index statistics (permanent vs. temporary) in console
  - Better separation of concerns between permanent and temporary data

#### Fixed
- **Search Consistency Issue**
  - Second searches no longer return confusing mixed results
  - Index no longer polluted by previous real-time arXiv queries
  - Clean, predictable behavior across multiple queries

#### Documentation
- Added comprehensive `METADATA_FILTERING_GUIDE.md`
- Updated `.env` with detailed filtering configuration
- Enhanced inline documentation in `faiss_store.py`

### 📝 Notes
- **Migration**: Existing indexes auto-migrate on first run
- **Backward Compatible**: Old indexes work with default `is_temporary=False`
- **Performance**: Filtering improves search speed by reducing vector count

---

## [1.0.0] - 2025-11-09

###  Initial Release

First production-ready release of Context Engineering Assistant!

###  Added

#### Core Features
- **Vector Search System** using Milvus 2.4.0
- **Multi-Source Retrieval** from documents, web, and arXiv
- **AI Agent Orchestration** with CrewAI (optional)
- **Memory System** with Zep integration or JSONL fallback
- **REST API** built with FastAPI 0.121.0
- **Web UI** with cyberpunk-themed Streamlit interface

#### Data Sources
- Local markdown document ingestion
- arXiv academic paper search (free, no API key)
- Web scraping via Firecrawl API (optional)
- Conversation memory storage

#### User Interfaces
- Streamlit web application with 4 tabs:
  - Chat - Query interface
  - Sources - Document browser
  -  Memory - Conversation history
  - Stats - System dashboard
- FastAPI REST API with Swagger docs
- CLI interface via `pipeline.py`

#### AI Agents
- **Filter Agent** - Context filtering for relevant information
- **Synthesis Agent** - Answer generation with citations
- **Fallback System** - Works without API keys using text synthesis

#### Infrastructure
- Docker Compose setup for Milvus
- Environment-based configuration via `.env`
- Automated startup scripts (`start_all.ps1`, `launch.ps1`)
- Comprehensive logging system

#### Documentation
- 📖 Complete documentation in `docs/` folder (15+ guides)
- 🔑 API keys configuration guide
- 🚀 Quick start guide
- 🤖 Agent architecture guide
- 🎨 UI/UX documentation
- 🔧 Troubleshooting guide

#### Development Tools
- Configuration validator (`test_api_keys.py`)
- API testing scripts
- PowerShell automation
- Git workflow setup

### 🔧 Configuration

#### Environment Variables
- Milvus connection settings
- Embedding model configuration
- Optional API keys (OpenAI, Firecrawl, Zep)
- Application settings
- Logging configuration

#### Supported Models
- SentenceTransformers: all-MiniLM-L6-v2 (384-dim embeddings)
- OpenAI: GPT-3.5-turbo, GPT-4 (optional, via CrewAI)

### 📦 Dependencies

#### Core
- `pymilvus==2.4.0` - Vector database client
- `sentence-transformers` - Embedding generation
- `fastapi==0.121.0` - API framework
- `streamlit==1.51.0` - Web UI
- `httpx` - Async HTTP client
- `pydantic` - Data validation

#### Optional
- `crewai` - AI agent orchestration
- `python-dotenv` - Environment management

### 🐳 Docker

- Milvus standalone setup
- MinIO object storage
- etcd service discovery
- Health checks for all services

### 📊 Performance

- Query time: ~100-300ms
- Index time: ~2-5s for 8 documents
- Memory usage: ~500MB with Milvus
- Embedding dimension: 384

### 🔒 Security

- API keys protected via `.gitignore`
- Environment variable isolation
- HTTPS-ready API endpoints
- Input validation and sanitization

### 🧪 Testing

- Configuration validation script
- Basic functionality tests
- API endpoint tests
- Manual testing procedures

### 📝 Documentation Files

1. `README.md` - Project overview and quick start
2. `docs/README.md` - Documentation index
3. `docs/API_KEYS_GUIDE.md` - API configuration
4. `docs/AGENTS.md` - Agent system details
5. `docs/STARTUP_COMPLETE.md` - Quick start
6. `docs/STREAMLIT_GUIDE.md` - UI documentation
7. `docs/MILVUS_FIX.md` - Troubleshooting
8. `API_KEYS_STATUS.md` - Current configuration
9. `CONTRIBUTING.md` - Contribution guidelines
10. `LICENSE` - MIT License
11. `CHANGELOG.md` - This file

### 🎨 UI Features

- Cyberpunk sci-fi theme with neon colors
- Real-time status indicators
- Document upload functionality
- Memory management interface
- System health dashboard
- Responsive design

### 🚀 Deployment

- Single-command startup via PowerShell
- Docker-based infrastructure
- Environment-based configuration
- Production-ready architecture

### 📈 Metrics & Monitoring

- API connection status
- Document count tracking
- Conversation statistics
- Milvus health monitoring
- Request/response logging

---

## [Unreleased]

### 🔮 Planned Features

- User authentication system
- Rate limiting
- Advanced caching layer
- Multi-language support
- Enhanced visualizations
- Mobile-responsive UI improvements
- Export functionality (PDF, Markdown)
- Advanced query filters
- Batch document processing
- API key management UI

### 🐛 Known Issues

- None reported yet

---

## Version History

- **v1.0.0** - 2025-11-09 - Initial production release

---

## Migration Guides

### Future Versions

Migration guides will be added here when breaking changes are introduced.

---

## Contributors

- **Harish Kumar** - Initial work and maintenance

---

## Links

- [Repository](https://github.com/your-repo)
- [Documentation](./docs/)
- [Issue Tracker](https://github.com/your-repo/issues)
- [Releases](https://github.com/your-repo/releases)

---

**Note:** This project follows [Semantic Versioning](https://semver.org/). For the versions available, see the [tags on this repository](https://github.com/your-repo/tags).
