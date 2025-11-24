"""
Test Query Cache Integration
Tests the caching system in orchestrate.py
"""

import time
from cache import QueryCache

def test_cache_basic():
    """Test basic cache operations"""
    print("=" * 60)
    print("TEST 1: Basic Cache Operations")
    print("=" * 60)
    
    cache = QueryCache(max_size=5, ttl_seconds=10)
    
    # Test cache miss
    result = cache.get("What is ML?")
    assert result is None, "Expected cache miss"
    print("✅ Cache miss works")
    
    # Test cache set and hit
    cache.set("What is ML?", {"answer": "Machine Learning is..."})
    result = cache.get("What is ML?")
    assert result is not None, "Expected cache hit"
    print("✅ Cache hit works")
    
    # Test different user
    result = cache.get("What is ML?", user="alice")
    assert result is None, "Expected cache miss for different user"
    print("✅ User isolation works")
    
    print("\n✅ Basic operations passed!\n")


def test_cache_ttl():
    """Test cache expiration"""
    print("=" * 60)
    print("TEST 2: Cache TTL Expiration")
    print("=" * 60)
    
    cache = QueryCache(max_size=5, ttl_seconds=2)
    
    # Set a value
    cache.set("test query", {"answer": "test answer"})
    
    # Should be cached
    result = cache.get("test query")
    assert result is not None, "Expected cache hit"
    print("✅ Cache hit immediately after set")
    
    # Wait for expiration
    print("⏳ Waiting 3 seconds for TTL expiration...")
    time.sleep(3)
    
    # Should be expired
    result = cache.get("test query")
    assert result is None, "Expected cache miss after TTL"
    print("✅ Cache expiration works")
    
    print("\n✅ TTL expiration passed!\n")


def test_cache_lru_eviction():
    """Test LRU eviction when cache is full"""
    print("=" * 60)
    print("TEST 3: LRU Eviction")
    print("=" * 60)
    
    cache = QueryCache(max_size=3, ttl_seconds=60)
    
    # Fill cache
    cache.set("query1", {"answer": "answer1"})
    cache.set("query2", {"answer": "answer2"})
    cache.set("query3", {"answer": "answer3"})
    
    print(f"📊 Cache size: {len(cache.cache)}/3")
    assert len(cache.cache) == 3, "Cache should be full"
    
    # Access query1 to make it more recent
    cache.get("query1")
    cache.get("query1")
    
    # Add one more - should evict query2 (least accessed)
    cache.set("query4", {"answer": "answer4"})
    
    print(f"📊 Cache size after eviction: {len(cache.cache)}/3")
    assert len(cache.cache) == 3, "Cache should still be at max size"
    
    # query1 should still be there (accessed twice)
    assert cache.get("query1") is not None, "query1 should not be evicted"
    print("✅ Most accessed query retained")
    
    # query2 should be evicted (never accessed)
    assert cache.get("query2") is None, "query2 should be evicted"
    print("✅ Least accessed query evicted")
    
    print("\n✅ LRU eviction passed!\n")


def test_cache_with_params():
    """Test cache with different parameters"""
    print("=" * 60)
    print("TEST 4: Cache with Parameters")
    print("=" * 60)
    
    cache = QueryCache(max_size=10, ttl_seconds=60)
    
    # Same query, different parameters
    cache.set("ML query", {"answer": "answer1"}, top_k=5)
    cache.set("ML query", {"answer": "answer2"}, top_k=10)
    
    # Should get different results based on params
    result1 = cache.get("ML query", top_k=5)
    result2 = cache.get("ML query", top_k=10)
    
    assert result1 == {"answer": "answer1"}, "Wrong result for top_k=5"
    assert result2 == {"answer": "answer2"}, "Wrong result for top_k=10"
    
    print("✅ Parameter-based cache keys work")
    print("\n✅ Parameter caching passed!\n")


def test_cache_stats():
    """Test cache statistics"""
    print("=" * 60)
    print("TEST 5: Cache Statistics")
    print("=" * 60)
    
    cache = QueryCache(max_size=5, ttl_seconds=60)
    
    # Add entries and access them
    cache.set("q1", {"a": "1"})
    cache.set("q2", {"a": "2"})
    
    cache.get("q1")  # Access 1
    cache.get("q1")  # Access 2
    cache.get("q2")  # Access 1
    
    stats = cache.get_stats()
    
    print(f"📊 Stats: {stats}")
    
    assert stats['size'] == 2, "Wrong cache size"
    assert stats['max_size'] == 5, "Wrong max size"
    assert stats['total_accesses'] == 3, "Wrong total accesses"
    assert stats['avg_accesses'] == 1.5, "Wrong average accesses"
    
    print("✅ Statistics calculation correct")
    print("\n✅ Statistics passed!\n")


def test_integration_simulation():
    """Simulate real usage in orchestrate.py"""
    print("=" * 60)
    print("TEST 6: Integration Simulation")
    print("=" * 60)
    
    from cache import get_query_cache
    
    # Get global cache instance
    cache = get_query_cache(max_size=100, ttl_seconds=3600, persist=False)
    
    # Simulate first query (cache miss)
    query1 = "What is machine learning?"
    user1 = "harish"
    
    result = cache.get(query1, user=user1)
    assert result is None, "First query should be cache miss"
    print("✅ First query: Cache MISS")
    
    # Store result
    mock_result = {
        "answer": "Machine learning is a subset of AI...",
        "sources": [{"text": "...", "score": 0.95}],
        "recent": []
    }
    cache.set(query1, mock_result, user=user1)
    print("💾 Result cached")
    
    # Simulate same query again (cache hit)
    result = cache.get(query1, user=user1)
    assert result is not None, "Second query should be cache hit"
    assert result["answer"] == mock_result["answer"], "Wrong cached result"
    print("✅ Second query: Cache HIT")
    
    # Simulate different user (cache miss)
    result = cache.get(query1, user="alice")
    assert result is None, "Different user should be cache miss"
    print("✅ Different user: Cache MISS")
    
    # Check stats
    stats = cache.get_stats()
    print(f"\n📊 Cache Stats:")
    print(f"   Size: {stats['size']}/{stats['max_size']}")
    print(f"   Total Accesses: {stats['total_accesses']}")
    
    print("\n✅ Integration simulation passed!\n")


if __name__ == "__main__":
    print("\n🧪 QUERY CACHE TEST SUITE")
    print("=" * 60)
    print()
    
    try:
        test_cache_basic()
        test_cache_ttl()
        test_cache_lru_eviction()
        test_cache_with_params()
        test_cache_stats()
        test_integration_simulation()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        print()
        print("🎉 Query cache is working correctly and ready for production!")
        print()
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
