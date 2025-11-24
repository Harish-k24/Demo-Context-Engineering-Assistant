"""
Query Result Caching
LRU cache for query results to improve performance
"""

import hashlib
import json
import time
from typing import Any, Dict, Optional, Tuple
from functools import wraps
from pathlib import Path
import pickle


class QueryCache:
    """
    Simple LRU cache for query results
    Caches query embeddings and search results
    """
    
    def __init__(
        self,
        max_size: int = 100,
        ttl_seconds: int = 3600,
        persist_path: Optional[str] = None
    ):
        """
        Initialize query cache
        
        Args:
            max_size: Maximum number of cached queries
            ttl_seconds: Time-to-live for cache entries (default: 1 hour)
            persist_path: Optional path to persist cache to disk
        """
        self.max_size = max_size
        self.ttl = ttl_seconds
        self.persist_path = persist_path
        
        # Cache storage: {query_hash: (result, timestamp, access_count)}
        self.cache: Dict[str, Tuple[Any, float, int]] = {}
        
        # Load persisted cache if available
        if persist_path and Path(persist_path).exists():
            self._load_from_disk()
    
    def _hash_query(self, query: str, user: str = "default", **params) -> str:
        """Generate hash for query + parameters"""
        cache_key = json.dumps({
            "query": query.lower().strip(),
            "user": user,
            **params
        }, sort_keys=True)
        return hashlib.md5(cache_key.encode()).hexdigest()
    
    def get(self, query: str, user: str = "default", **params) -> Optional[Any]:
        """
        Get cached result if available and not expired
        
        Args:
            query: User query
            user: User ID
            **params: Additional query parameters
        
        Returns:
            Cached result or None
        """
        query_hash = self._hash_query(query, user, **params)
        
        if query_hash not in self.cache:
            return None
        
        result, timestamp, access_count = self.cache[query_hash]
        
        # Check if expired
        if time.time() - timestamp > self.ttl:
            del self.cache[query_hash]
            return None
        
        # Update access count
        self.cache[query_hash] = (result, timestamp, access_count + 1)
        
        return result
    
    def set(self, query: str, result: Any, user: str = "default", **params):
        """
        Store result in cache
        
        Args:
            query: User query
            result: Query result to cache
            user: User ID
            **params: Additional query parameters
        """
        query_hash = self._hash_query(query, user, **params)
        
        # Evict oldest if cache is full
        if len(self.cache) >= self.max_size:
            self._evict_lru()
        
        self.cache[query_hash] = (result, time.time(), 0)
        
        # Persist to disk if configured
        if self.persist_path:
            self._save_to_disk()
    
    def _evict_lru(self):
        """Remove least recently used entry"""
        if not self.cache:
            return
        
        # Find entry with oldest timestamp and lowest access count
        lru_key = min(
            self.cache.keys(),
            key=lambda k: (self.cache[k][2], self.cache[k][1])  # (access_count, timestamp)
        )
        del self.cache[lru_key]
    
    def clear(self):
        """Clear all cached entries"""
        self.cache.clear()
        if self.persist_path:
            Path(self.persist_path).unlink(missing_ok=True)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_accesses = sum(count for _, _, count in self.cache.values())
        
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "ttl_seconds": self.ttl,
            "total_accesses": total_accesses,
            "avg_accesses": total_accesses / len(self.cache) if self.cache else 0,
            "hit_rate": None  # Would need separate hit/miss tracking
        }
    
    def _save_to_disk(self):
        """Persist cache to disk"""
        if not self.persist_path:
            return
        
        try:
            with open(self.persist_path, 'wb') as f:
                pickle.dump(self.cache, f)
        except Exception as e:
            print(f"⚠️ Failed to save cache: {e}")
    
    def _load_from_disk(self):
        """Load cache from disk"""
        if not self.persist_path:
            return
        
        try:
            with open(self.persist_path, 'rb') as f:
                self.cache = pickle.load(f)
            
            # Remove expired entries
            current_time = time.time()
            expired = [
                k for k, (_, ts, _) in self.cache.items()
                if current_time - ts > self.ttl
            ]
            for k in expired:
                del self.cache[k]
                
        except Exception as e:
            print(f"⚠️ Failed to load cache: {e}")
            self.cache = {}


# Decorator for caching function results
def cached_query(cache: QueryCache):
    """
    Decorator to cache query function results
    
    Usage:
        cache = QueryCache()
        
        @cached_query(cache)
        def run_query(q: str, user: str):
            # expensive operation
            return result
    """
    def decorator(func):
        @wraps(func)
        def wrapper(q: str, user: str = "default", **kwargs):
            # Try cache first
            cached_result = cache.get(q, user, **kwargs)
            if cached_result is not None:
                print(f"✅ Cache hit for query: {q[:50]}...")
                return cached_result
            
            # Cache miss - execute function
            print(f"❌ Cache miss for query: {q[:50]}...")
            result = func(q, user, **kwargs)
            
            # Store in cache
            cache.set(q, result, user, **kwargs)
            
            return result
        return wrapper
    return decorator


# Global cache instance
_query_cache = None


def get_query_cache(
    max_size: int = 100,
    ttl_seconds: int = 3600,
    persist: bool = True
) -> QueryCache:
    """Get or create global query cache"""
    global _query_cache
    
    if _query_cache is None:
        persist_path = "./cache/query_cache.pkl" if persist else None
        if persist_path:
            Path("./cache").mkdir(exist_ok=True)
        
        _query_cache = QueryCache(max_size, ttl_seconds, persist_path)
    
    return _query_cache


# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print("  QUERY CACHE DEMONSTRATION")
    print("=" * 60)
    print()
    
    # Create cache
    cache = QueryCache(max_size=5, ttl_seconds=10)
    
    # Simulate queries
    queries = [
        "What is machine learning?",
        "How does Python work?",
        "What is machine learning?",  # Duplicate
        "Explain databases",
        "What is machine learning?",  # Duplicate
    ]
    
    for i, q in enumerate(queries, 1):
        print(f"\n{i}. Query: {q}")
        
        # Check cache
        result = cache.get(q)
        if result:
            print(f"   ✅ CACHE HIT - Result: {result}")
        else:
            print(f"   ❌ CACHE MISS - Computing...")
            result = f"Answer for: {q}"
            cache.set(q, result)
            print(f"   💾 Cached result")
    
    # Show stats
    print("\n" + "=" * 60)
    print("Cache Statistics:")
    stats = cache.get_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print("\n" + "=" * 60)
    print("Cache Contents:")
    for query_hash, (result, timestamp, count) in cache.cache.items():
        age = time.time() - timestamp
        print(f"  Hash: {query_hash[:8]}... | Accesses: {count} | Age: {age:.1f}s")
    
    print("\n✅ Cache demonstration complete!")
