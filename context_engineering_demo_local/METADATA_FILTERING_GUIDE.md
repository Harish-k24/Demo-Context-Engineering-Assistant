# 📋 Metadata Filtering Guide

## Overview

The Context Engineering Assistant now includes **metadata filtering** to manage auto-indexed arXiv content intelligently. This feature solves the "polluted index" problem where temporary search results were mixing with permanent data.

## The Problem It Solves

### Before Metadata Filtering
When you searched for "what is python":
1. **First query**: No good results → triggers arXiv search → auto-indexes papers → you get results
2. **Second query**: Retrieves mixed content (original docs + arXiv papers from first query) → **confusing results**

Your index grew uncontrollably with every query that triggered arXiv fallback.

### After Metadata Filtering
Now the system:
1. **Tags** all auto-indexed content as "temporary" with timestamps and query IDs
2. **Filters** temporary content from searches by default (clean, permanent results)
3. **Cleans up** stale temporary content automatically (configurable TTL)
4. **Separates** permanent indexed data from temporary query results

## How It Works

### Metadata Structure
Each chunk in the FAISS index now has:
```python
{
    "text": "chunk content",
    "source": "arxiv:auto",
    "timestamp": "2025-11-23T10:30:00",     # When indexed
    "query_id": "a3f9b2c1",                 # MD5 hash of source query
    "is_temporary": True                     # True for auto-indexed content
}
```

### Search Filtering
```python
# Default: Exclude temporary content (clean results)
hits = search(query_vec, topk=12, exclude_temporary=True)

# Include temporary content (all results)
hits = search(query_vec, topk=12, exclude_temporary=False)

# Filter by age (exclude content older than 14 days)
hits = search(query_vec, topk=12, max_age_days=14)
```

### Automatic Cleanup
The system automatically cleans up stale temporary content before each query:
- **Default TTL**: 7 days (configurable via `ARXIV_AUTO_INDEX_TTL`)
- **Happens automatically**: No manual intervention needed
- **Preserves permanent data**: Only removes temporary auto-indexed content

## Configuration

### Environment Variables (.env)

```bash
# Enable/disable auto-indexing of real-time arXiv results
ENABLE_ARXIV_AUTO_INDEX=true

# Time-to-live for temporary content (days)
# After this period, temporary content is automatically removed
ARXIV_AUTO_INDEX_TTL=7
```

### Recommended Settings

| Use Case | ENABLE_ARXIV_AUTO_INDEX | ARXIV_AUTO_INDEX_TTL |
|----------|-------------------------|----------------------|
| **Production** | `true` | `7` |
| **Development** | `true` | `1` |
| **Demo** | `false` | N/A |
| **Research** | `true` | `30` |

## Usage

### 1. Automatic Mode (Recommended)
Just use the system normally:
```python
from orchestrate import run_query

# System automatically:
# 1. Cleans up stale temporary content
# 2. Searches permanent data only
# 3. Falls back to arXiv if needed
# 4. Tags new arXiv content as temporary
result = run_query("what is machine learning")
```

### 2. Manual Cleanup (CLI)

View index statistics:
```powershell
python manage_index.py stats
```

Output:
```
📊 FAISS Index Statistics
═══════════════════════════════════════════════════════════
Total vectors:      85
Permanent chunks:   68
Temporary chunks:   17

Sources breakdown:
  arxiv:auto           17 chunks
  docs                 45 chunks
  web                  23 chunks
═══════════════════════════════════════════════════════════
```

Clean up old temporary content:
```powershell
# Remove temporary content older than 7 days
python manage_index.py cleanup 7

# Remove temporary content older than 14 days
python manage_index.py cleanup 14
```

Remove ALL temporary content:
```powershell
python manage_index.py clear-temp
```

### 3. UI-Based Cleanup

In the Streamlit UI sidebar:
1. Click **"📊 Index Statistics"** to view current state
2. Click **"🧹 Clean Temporary Content"** to remove stale content

### 4. Programmatic Access

```python
from vector.faiss_store import (
    get_index_stats,
    cleanup_temporary_content,
    clear_temporary_only
)

# Get statistics
stats = get_index_stats()
print(f"Permanent: {stats['permanent_chunks']}")
print(f"Temporary: {stats['temporary_chunks']}")

# Clean up content older than 3 days
removed = cleanup_temporary_content(max_age_days=3)

# Remove all temporary content
removed = clear_temporary_only()
```

## Search Behavior

### Default Search (Excludes Temporary)
```python
from orchestrate import run_query

# By default, searches ONLY permanent data
# Temporary auto-indexed content is filtered out
result = run_query("what is python")
```

**Benefits:**
- ✅ Clean, predictable results
- ✅ No pollution from previous queries
- ✅ Fast search (fewer vectors to check)

### Include Temporary Content
```python
# Include temporary content in search
result = run_query("what is python", include_temporary=True)
```

**Use cases:**
- You want to see arXiv papers from recent queries
- Exploring what was auto-indexed
- Debugging search behavior

## Real-Time arXiv Flow

### With Metadata Filtering

```
User Query: "what is quantum computing"
    ↓
1. Cleanup stale temporary content (older than 7 days)
    ↓
2. Search FAISS (exclude_temporary=True)
    → Searches only permanent indexed data
    → Clean, consistent results
    ↓
3. Quality check: avg_score > 0.85, max_score > 0.90
    ↓
4. If poor quality → Real-time arXiv search
    ↓
5. Auto-index arXiv results as TEMPORARY
    - timestamp: "2025-11-23T10:30:00"
    - query_id: "f4e3a2b1" (MD5 of query)
    - is_temporary: True
    ↓
6. Return combined results (permanent + real-time)
    ↓
7. Next query → temporary content filtered out
    → Clean results again!
```

### Lifecycle of Auto-Indexed Content

```
Day 0: Query triggers arXiv → Content auto-indexed
       [is_temporary=True, timestamp=2025-11-23]

Day 1-6: Content exists in index but HIDDEN from searches
         (exclude_temporary=True by default)

Day 7: Auto-cleanup triggered
       → Content removed (TTL expired)

Future queries: Index is clean again
```

## Index Migration

When you first upgrade to metadata filtering, your existing index will be automatically migrated:

```
⚠️ Migrating metadata to new format with filtering support...
✓ Loaded FAISS index with 68 vectors
```

**What happens:**
- Existing chunks get default metadata: `is_temporary=False`
- All existing content is marked as "permanent"
- New auto-indexed content uses full metadata

**No data loss** - your existing index is preserved!

## Troubleshooting

### Issue: Temporary content not being cleaned up

**Solution:**
```powershell
# Check current stats
python manage_index.py stats

# Manually trigger cleanup
python manage_index.py cleanup 7

# Or in UI: Click "🧹 Clean Temporary Content"
```

### Issue: Search returns no results

**Possible cause:** All content was temporary and got cleaned up

**Solution:**
```powershell
# Check index stats
python manage_index.py stats

# If permanent_chunks = 0, rebuild index
# In UI: Click "🔄 Rebuild Index"
```

### Issue: Want to disable auto-indexing

**Solution:** Set in `.env`:
```bash
ENABLE_ARXIV_AUTO_INDEX=false
```

Now arXiv results will be shown but NOT stored in the index.

### Issue: Want to keep temporary content longer

**Solution:** Increase TTL in `.env`:
```bash
# Keep for 30 days instead of 7
ARXIV_AUTO_INDEX_TTL=30
```

## Best Practices

### 1. Regular Cleanup
While automatic cleanup happens on each query, periodic manual cleanup is recommended:
```powershell
# Weekly maintenance
python manage_index.py cleanup 7
python manage_index.py stats
```

### 2. Monitor Index Growth
Check stats regularly to ensure healthy index:
```powershell
python manage_index.py stats
```

**Healthy ratio:** Permanent chunks should be 80%+ of total

### 3. Adjust TTL Based on Usage

| Usage Pattern | Recommended TTL |
|---------------|----------------|
| **High query volume** | 3-7 days |
| **Low query volume** | 14-30 days |
| **Demo/testing** | 1 day |
| **Production** | 7 days |

### 4. Use Include Temporary Sparingly
Only include temporary content when:
- Debugging search issues
- Exploring recent arXiv results
- Comparing permanent vs. temporary results

**Default should always be:** `exclude_temporary=True`

## API Reference

### Functions

#### `get_index_stats()`
Returns statistics about index content.

**Returns:**
```python
{
    "total_vectors": 85,
    "permanent_chunks": 68,
    "temporary_chunks": 17,
    "sources": {
        "docs": 45,
        "web": 23,
        "arxiv:auto": 17
    }
}
```

#### `cleanup_temporary_content(max_age_days=None, query_id=None)`
Remove temporary content based on age or query ID.

**Parameters:**
- `max_age_days` (int): Remove content older than N days
- `query_id` (str): Remove content from specific query

**Returns:** Number of chunks removed

**Example:**
```python
# Remove content older than 14 days
removed = cleanup_temporary_content(max_age_days=14)

# Remove all content from specific query
removed = cleanup_temporary_content(query_id="a3f9b2c1")
```

#### `clear_temporary_only()`
Clear ALL temporary content (keeps permanent data).

**Returns:** Number of chunks removed

**Example:**
```python
removed = clear_temporary_only()
```

#### `search(query_vec, topk=8, exclude_temporary=False, max_age_days=None)`
Search for similar vectors with filtering.

**Parameters:**
- `query_vec` (np.ndarray): Query embedding
- `topk` (int): Number of results
- `exclude_temporary` (bool): Filter out temporary content
- `max_age_days` (int): Exclude content older than N days

**Returns:** List of hits with scores and metadata

## Migration from Old System

If upgrading from a version without metadata filtering:

### Step 1: Backup Your Index
```powershell
# Backup FAISS index
Copy-Item -Path ".\faiss_db" -Destination ".\faiss_db.backup" -Recurse
```

### Step 2: Run System
```powershell
.\start_all.ps1
```

**Automatic migration happens on first run:**
```
⚠️ Migrating metadata to new format with filtering support...
✓ Loaded FAISS index with 68 vectors
```

### Step 3: Verify Migration
```powershell
python manage_index.py stats
```

Expected output:
```
Permanent chunks:   68  (all existing content)
Temporary chunks:   0   (none yet)
```

### Step 4: Configure Settings
Update `.env`:
```bash
ENABLE_ARXIV_AUTO_INDEX=true
ARXIV_AUTO_INDEX_TTL=7
```

## Summary

**Metadata filtering gives you:**
- ✅ **Clean searches** - No pollution from previous queries
- ✅ **Automatic cleanup** - Stale content removed automatically
- ✅ **Fine-grained control** - Filter by age, query, or temporary status
- ✅ **Better performance** - Smaller index, faster searches
- ✅ **Predictable behavior** - Consistent results across queries

**Key takeaway:** The system now intelligently manages temporary auto-indexed content, giving you clean, consistent results while still benefiting from real-time arXiv fallback when needed.
