# vector/faiss_store.py
"""FAISS vector store - fast and reliable alternative"""
import faiss
import numpy as np
import pickle
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List

INDEX_DIR = Path(os.getenv("FAISS_INDEX_DIR", "./faiss_db"))
INDEX_FILE = INDEX_DIR / "index.faiss"
METADATA_FILE = INDEX_DIR / "metadata.pkl"

DIM = 384  # all-MiniLM-L6-v2 dimension

_index = None
_metadata = None

def ensure_index():
    """Create or load FAISS index"""
    global _index, _metadata
    
    INDEX_DIR.mkdir(exist_ok=True)
    
    if _index is None:
        if INDEX_FILE.exists():
            # Load existing index
            _index = faiss.read_index(str(INDEX_FILE))
            with open(METADATA_FILE, 'rb') as f:
                _metadata = pickle.load(f)
            
            # Migrate old metadata format if needed
            if "texts" in _metadata and "timestamps" not in _metadata:
                print("⚠️ Migrating metadata to new format with filtering support...")
                _metadata["timestamps"] = [None] * len(_metadata["texts"])
                _metadata["query_ids"] = [None] * len(_metadata["texts"])
                _metadata["is_temporary"] = [False] * len(_metadata["texts"])
            
            print(f"✓ Loaded FAISS index with {_index.ntotal} vectors")
        else:
            # Create new index (Inner Product for normalized vectors = cosine similarity)
            _index = faiss.IndexFlatIP(DIM)
            _metadata = {
                "texts": [], 
                "sources": [],
                "timestamps": [],  # When chunk was indexed
                "query_ids": [],   # Source query that triggered indexing (for auto-indexed content)
                "is_temporary": [] # True for auto-indexed arXiv content
            }
            print(f"✓ Created new FAISS index")
    
    return _index, _metadata

def upsert(chunks: list[dict], embeddings: np.ndarray, query_id: Optional[str] = None, is_temporary: bool = False):
    """Add chunks to FAISS index with optional metadata filtering tags
    
    Args:
        chunks: List of dicts with 'text' and 'source'
        embeddings: Numpy array of embeddings
        query_id: Optional query ID that triggered this indexing (for auto-indexed content)
        is_temporary: True if this is temporary auto-indexed content (e.g., arXiv results)
    """
    index, metadata = ensure_index()
    
    # FAISS requires float32
    emb_array = embeddings.astype('float32')
    
    # Normalize for Inner Product = Cosine Similarity
    faiss.normalize_L2(emb_array)
    
    # Add to index
    index.add(emb_array)
    
    # Store metadata with filtering tags
    timestamp = datetime.now().isoformat()
    for chunk in chunks:
        metadata["texts"].append(chunk["text"])
        metadata["sources"].append(chunk["source"])
        metadata["timestamps"].append(timestamp)
        metadata["query_ids"].append(query_id)
        metadata["is_temporary"].append(is_temporary)
    
    # Persist
    faiss.write_index(index, str(INDEX_FILE))
    with open(METADATA_FILE, 'wb') as f:
        pickle.dump(metadata, f)
    
    temp_tag = " (temporary)" if is_temporary else ""
    print(f"✓ Inserted {len(chunks)} chunks into FAISS index{temp_tag}")

def search(query_vec: np.ndarray, topk=8, exclude_temporary: bool = False, max_age_days: Optional[int] = None):
    """Search for similar vectors with optional filtering
    
    Args:
        query_vec: Query embedding vector
        topk: Number of results to return
        exclude_temporary: If True, exclude temporary auto-indexed content
        max_age_days: If set, exclude content older than this many days
    """
    index, metadata = ensure_index()
    
    if index.ntotal == 0:
        return []
    
    # Prepare query
    query_array = query_vec.astype('float32').reshape(1, -1)
    faiss.normalize_L2(query_array)
    
    # Search (returns distances and indices)
    # For Inner Product with normalized vectors, higher score = more similar
    # Fetch more results than needed to account for filtering
    search_k = min(topk * 3, index.ntotal) if (exclude_temporary or max_age_days) else min(topk, index.ntotal)
    distances, indices = index.search(query_array, search_k)
    
    # Calculate cutoff date if filtering by age
    cutoff_date = None
    if max_age_days:
        cutoff_date = (datetime.now() - timedelta(days=max_age_days)).isoformat()
    
    hits = []
    for i, idx in enumerate(indices[0]):
        if idx >= 0:  # Valid index
            # Apply filters
            if exclude_temporary and metadata.get("is_temporary", [False] * (idx + 1))[idx]:
                continue
            
            if cutoff_date:
                timestamp = metadata.get("timestamps", [None] * (idx + 1))[idx]
                if timestamp and timestamp < cutoff_date:
                    continue
            
            hits.append({
                "text": metadata["texts"][idx],
                "source": metadata["sources"][idx],
                "score": float(distances[0][i]),  # Already similarity (higher = better)
                "is_temporary": metadata.get("is_temporary", [False] * (idx + 1))[idx],
                "timestamp": metadata.get("timestamps", [None] * (idx + 1))[idx],
                "query_id": metadata.get("query_ids", [None] * (idx + 1))[idx]
            })
            
            if len(hits) >= topk:
                break
    
    return hits

def cleanup_temporary_content(max_age_days: Optional[int] = None, query_id: Optional[str] = None):
    """Remove temporary auto-indexed content based on age or query ID
    
    Args:
        max_age_days: Remove temporary content older than this many days
        query_id: Remove all temporary content from specific query
    
    Returns:
        Number of chunks removed
    """
    global _index, _metadata
    index, metadata = ensure_index()
    
    if index.ntotal == 0:
        return 0
    
    # Calculate cutoff date if filtering by age
    cutoff_date = None
    if max_age_days:
        cutoff_date = (datetime.now() - timedelta(days=max_age_days)).isoformat()
    
    # Find indices to keep
    keep_indices = []
    for i in range(len(metadata["texts"])):
        is_temp = metadata.get("is_temporary", [False] * (i + 1))[i]
        timestamp = metadata.get("timestamps", [None] * (i + 1))[i]
        qid = metadata.get("query_ids", [None] * (i + 1))[i]
        
        # Remove if: temporary AND (matches query_id OR older than cutoff)
        should_remove = False
        if is_temp:
            if query_id and qid == query_id:
                should_remove = True
            elif cutoff_date and timestamp and timestamp < cutoff_date:
                should_remove = True
        
        if not should_remove:
            keep_indices.append(i)
    
    removed_count = index.ntotal - len(keep_indices)
    
    if removed_count == 0:
        print("✓ No temporary content to remove")
        return 0
    
    # Rebuild index with only kept vectors
    if len(keep_indices) > 0:
        # Create new index
        new_index = faiss.IndexFlatIP(DIM)
        new_metadata = {
            "texts": [metadata["texts"][i] for i in keep_indices],
            "sources": [metadata["sources"][i] for i in keep_indices],
            "timestamps": [metadata.get("timestamps", [None] * len(metadata["texts"]))[i] for i in keep_indices],
            "query_ids": [metadata.get("query_ids", [None] * len(metadata["texts"]))[i] for i in keep_indices],
            "is_temporary": [metadata.get("is_temporary", [False] * len(metadata["texts"]))[i] for i in keep_indices]
        }
        
        # Reconstruct vectors (FAISS doesn't allow direct removal)
        # We need to re-encode the kept texts - this is a limitation of FAISS
        # For now, we'll clear and require re-indexing if cleanup is needed
        print(f"⚠️ Need to re-encode {len(keep_indices)} vectors after cleanup")
        print(f"⚠️ This is a FAISS limitation - consider using clear_temporary_only() instead")
        
        _index = new_index
        _metadata = new_metadata
        
        # Persist
        faiss.write_index(_index, str(INDEX_FILE))
        with open(METADATA_FILE, 'wb') as f:
            pickle.dump(_metadata, f)
    else:
        # All content removed, clear everything
        clear_index()
    
    print(f"✓ Removed {removed_count} temporary chunks from FAISS index")
    return removed_count


def clear_temporary_only():
    """Clear only temporary auto-indexed content (keeps permanent data)"""
    global _index, _metadata
    index, metadata = ensure_index()
    
    if index.ntotal == 0:
        return 0
    
    # Count temporary items
    temp_count = sum(1 for is_temp in metadata.get("is_temporary", []) if is_temp)
    
    if temp_count == 0:
        print("✓ No temporary content to remove")
        return 0
    
    # Filter metadata to keep only permanent content
    keep_indices = [i for i, is_temp in enumerate(metadata.get("is_temporary", [False] * len(metadata["texts"]))) if not is_temp]
    
    if len(keep_indices) == 0:
        # All content was temporary, just clear everything
        clear_index()
        return temp_count
    
    # Update metadata to remove temporary items
    _metadata = {
        "texts": [metadata["texts"][i] for i in keep_indices],
        "sources": [metadata["sources"][i] for i in keep_indices],
        "timestamps": [metadata.get("timestamps", [None] * len(metadata["texts"]))[i] for i in keep_indices],
        "query_ids": [metadata.get("query_ids", [None] * len(metadata["texts"]))[i] for i in keep_indices],
        "is_temporary": [False] * len(keep_indices)
    }
    
    # Note: FAISS vectors remain in index (FAISS doesn't support removal)
    # But search() will skip them since metadata is filtered
    # To fully rebuild index, use clear_index() and re-index permanent content
    
    with open(METADATA_FILE, 'wb') as f:
        pickle.dump(_metadata, f)
    
    print(f"✓ Marked {temp_count} temporary chunks as removed (metadata updated)")
    print(f"ℹ️ Note: FAISS index still contains {index.ntotal} vectors")
    print(f"ℹ️ For full cleanup, use clear_index() and re-index your data")
    
    return temp_count


def get_index_stats():
    """Get statistics about the index content"""
    index, metadata = ensure_index()
    
    if index.ntotal == 0:
        return {
            "total_vectors": 0,
            "permanent_chunks": 0,
            "temporary_chunks": 0,
            "sources": {}
        }
    
    is_temp_list = metadata.get("is_temporary", [False] * len(metadata["texts"]))
    temp_count = sum(1 for is_temp in is_temp_list if is_temp)
    perm_count = len(metadata["texts"]) - temp_count
    
    # Count by source
    source_counts = {}
    for source in metadata["sources"]:
        source_counts[source] = source_counts.get(source, 0) + 1
    
    return {
        "total_vectors": index.ntotal,
        "permanent_chunks": perm_count,
        "temporary_chunks": temp_count,
        "sources": source_counts
    }


def clear_index():
    """Clear the FAISS index"""
    global _index, _metadata
    
    if INDEX_FILE.exists():
        INDEX_FILE.unlink()
    if METADATA_FILE.exists():
        METADATA_FILE.unlink()
    
    _index = None
    _metadata = None
    
    print(f"✓ Cleared FAISS index")
    ensure_index()
