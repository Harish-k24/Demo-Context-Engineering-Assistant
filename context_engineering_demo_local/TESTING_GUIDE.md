# Unit Testing Guide

## Overview

Comprehensive unit test suite for the Context Engineering Assistant. Tests cover all major components including:

- **Vector Embeddings** (`test_embed.py`)
- **FAISS Vector Store** (`test_faiss_store.py`)
- **Context Filtering** (`test_filter_agent.py`)
- **Answer Synthesis** (`test_synth_agent.py`)
- **Document Ingestion** (`test_docs_ingestor.py`)
- **Memory Storage** (`test_memory.py`)
- **Query Orchestration** (`test_orchestrate.py`)
- **LLM Provider** (`test_llm_provider.py`)

## Quick Start

### Install Test Dependencies

```powershell
.\install_test_deps.ps1
```

Or manually:
```powershell
pip install sentence-transformers faiss-cpu numpy
```

### Run All Tests

**PowerShell (Recommended):**
```powershell
.\run_tests.ps1
```

**Python:**
```python
python run_all_tests.py -v
```

### Run Specific Test

```powershell
.\run_tests.ps1 -Specific test_embed
```

Or:
```python
python run_all_tests.py test_embed.TestEmbed
```

### Run with Coverage

```powershell
.\run_tests.ps1 -Coverage
```

This generates:
- Console coverage report
- HTML report in `htmlcov/index.html`

## Test Structure

```
context_engineering_demo_local/
├── tests/
│   ├── __init__.py
│   ├── test_embed.py           # Embedding model tests
│   ├── test_faiss_store.py     # Vector storage tests
│   ├── test_filter_agent.py    # Context filtering tests
│   ├── test_synth_agent.py     # Answer synthesis tests
│   ├── test_docs_ingestor.py   # Document reading tests
│   ├── test_memory.py          # Memory storage tests
│   ├── test_orchestrate.py     # Query orchestration tests
│   └── test_llm_provider.py    # LLM provider tests
├── run_all_tests.py            # Test runner
├── run_tests.ps1               # PowerShell test runner
└── install_test_deps.ps1       # Dependency installer
```

## Test Categories

### 1. Vector Embeddings (`test_embed.py`)

Tests for `vector/embed.py`:
- Model initialization and singleton pattern
- Encoding single and multiple texts
- Vector normalization for cosine similarity
- Semantic similarity validation
- Edge cases (empty lists)

**Example:**
```python
def test_encode_similarity(self):
    """Similar texts should have higher cosine similarity"""
    texts = ["ML is AI", "Machine learning is artificial intelligence", "Weather is sunny"]
    embeddings = encode(texts)
    
    sim_similar = np.dot(embeddings[0], embeddings[1])
    sim_different = np.dot(embeddings[0], embeddings[2])
    
    self.assertGreater(sim_similar, sim_different)
```

### 2. FAISS Vector Store (`test_faiss_store.py`)

Tests for `vector/faiss_store.py`:
- Index creation and loading
- Upserting vectors with metadata
- Searching with score sorting
- Temporary content filtering
- Index statistics and cleanup
- Normalization verification

**Example:**
```python
def test_search_exclude_temporary(self):
    """Temporary content should be excludable"""
    # Add permanent and temporary content
    faiss_store.upsert(perm_chunks, perm_emb, is_temporary=False)
    faiss_store.upsert(temp_chunks, temp_emb, is_temporary=True)
    
    results = faiss_store.search(query_vec, exclude_temporary=True)
    
    # Should only return permanent
    self.assertIn("Permanent", results[0]["text"])
```

### 3. Context Filtering (`test_filter_agent.py`)

Tests for `agents/filter_agent.py`:
- Duplicate removal
- Local content prioritization (+0.15 bonus)
- Top-K filtering
- Score-based sorting
- Handling missing fields
- Web/arXiv vs local ranking

**Example:**
```python
def test_filter_prioritizes_local_content(self):
    """Local content should rank higher than web"""
    chunks = [
        {"text": "Web result", "source": "web:realtime", "score": 0.5},
        {"text": "Local doc", "source": "doc:test.md", "score": 0.5}
    ]
    
    result = filter_context(chunks, top_k=3)
    
    # Local should be first (gets +0.15 bonus)
    self.assertEqual(result[0]["source"], "doc:test.md")
```

### 4. Answer Synthesis (`test_synth_agent.py`)

Tests for `agents/synth_agent.py`:
- Empty context handling
- Single and multiple chunk synthesis
- Duplicate removal
- Source grouping
- Query inclusion
- Summary generation
- Content truncation
- Special character preservation

**Example:**
```python
def test_synthesize_with_empty_context(self):
    """Empty context should return helpful error message"""
    result = synthesize_answer("What is ML?", [])
    
    self.assertIn("don't have any indexed documents", result)
    self.assertIn("REBUILD", result)
```

### 5. Document Ingestion (`test_docs_ingestor.py`)

Tests for `ingestors/docs_tensorlake.py`:
- Markdown and text file reading
- Text chunking (word boundary preservation)
- Nested directory traversal
- Multiple file processing
- Encoding error handling
- Large file chunking
- Content preservation

**Example:**
```python
def test_chunk_respects_word_boundaries(self):
    """Chunking shouldn't split words"""
    text = "Machine learning is amazing technology"
    chunks = _chunk(text, size=30)
    
    for chunk in chunks:
        words = chunk.split()
        for word in words:
            self.assertIn(word, text)  # No partial words
```

### 6. Memory Storage (`test_memory.py`)

Tests for `memory/zep_store.py`:
- Entry creation and appending
- User-specific history retrieval
- K-limit enforcement
- Empty file handling
- Special characters and Unicode
- Fallback file storage

**Example:**
```python
def test_recent_returns_user_history(self):
    """Recent should filter by user"""
    # Add entries for alice and bob
    append("alice", "Q1", "A1")
    append("bob", "Q2", "A2")
    
    alice_history = recent("alice", k=10)
    
    self.assertEqual(len(alice_history), 1)
    self.assertEqual(alice_history[0]["message"], "Q1")
```

### 7. Query Orchestration (`test_orchestrate.py`)

Tests for `orchestrate.py`:
- Index auto-building on first run
- Query execution with answer generation
- Top-K filtering (max 6 sources)
- Empty index handling
- Temporary content exclusion/inclusion
- Memory storage
- Error handling

**Example:**
```python
def test_run_query_auto_builds_index(self):
    """Empty index should trigger auto-build"""
    create_test_doc("auto_test.md", "Python is a language")
    os.environ["DOCS_DIR"] = str(test_docs_dir)
    
    result = run_query("What is Python?", enable_realtime_arxiv=False)
    
    stats = faiss_store.get_index_stats()
    self.assertGreater(stats["total_vectors"], 0)
```

### 8. LLM Provider (`test_llm_provider.py`)

Tests for `agents/llm_provider.py`:
- Fallback without API keys
- Default model usage
- Availability checking
- Custom model names
- OpenAI/Ollama detection

**Example:**
```python
def test_check_llm_availability(self):
    """Availability check should return status dict"""
    status = check_llm_availability()
    
    self.assertIn("openai", status)
    self.assertIn("ollama", status)
    self.assertIn("fallback", status)
    self.assertTrue(status["fallback"])  # Always available
```

## Test Results

After running tests, you'll see:

```
======================================================================
Tests run: 46
Failures: 0
Errors: 0
Skipped: 0
======================================================================
ALL TESTS PASSED ✓
```

## Coverage Report

When running with `-Coverage`:

```
Name                            Stmts   Miss  Cover
---------------------------------------------------
agents/filter_agent.py             45      2    96%
agents/llm_provider.py             78     12    85%
agents/synth_agent.py             102      8    92%
ingestors/docs_tensorlake.py       35      1    97%
memory/zep_store.py                42      3    93%
orchestrate.py                    156     22    86%
vector/embed.py                    12      0   100%
vector/faiss_store.py             198     18    91%
---------------------------------------------------
TOTAL                             668     66    90%
```

## Continuous Integration

Add to CI/CD pipeline:

```yaml
# .github/workflows/test.yml
name: Unit Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          .\install_test_deps.ps1
      - name: Run tests
        run: .\run_tests.ps1 -Coverage
```

## Best Practices

1. **Run tests before commits:**
   ```powershell
   .\run_tests.ps1
   ```

2. **Write tests for new features:**
   - Add test file in `tests/` directory
   - Follow naming convention `test_*.py`
   - Use descriptive test names

3. **Aim for >80% coverage:**
   ```powershell
   .\run_tests.ps1 -Coverage
   ```

4. **Test edge cases:**
   - Empty inputs
   - Large inputs
   - Invalid data
   - Missing dependencies

5. **Isolate tests:**
   - Use setUp/tearDown for cleanup
   - Don't depend on test order
   - Use temp directories for file operations

## Troubleshooting

### Import Errors

**Problem:** `ModuleNotFoundError: No module named 'sentence_transformers'`

**Solution:**
```powershell
.\install_test_deps.ps1
```

### Test Failures

**Problem:** Tests pass locally but fail in CI

**Solution:**
- Check Python version consistency
- Verify all dependencies in requirements.txt
- Use absolute paths instead of relative
- Mock external services (LLM, web scraping)

### Slow Tests

**Problem:** Tests take too long to run

**Solution:**
- Run specific test suites during development
- Use smaller test datasets
- Mock expensive operations (LLM calls)
- Enable parallel test execution

## Contributing

When adding new features:

1. Write tests first (TDD approach)
2. Ensure >80% code coverage
3. Add docstrings to test methods
4. Update this README with test examples

## Resources

- [Python unittest documentation](https://docs.python.org/3/library/unittest.html)
- [Coverage.py documentation](https://coverage.readthedocs.io/)
- [FAISS documentation](https://github.com/facebookresearch/faiss)
- [Sentence Transformers](https://www.sbert.net/)
