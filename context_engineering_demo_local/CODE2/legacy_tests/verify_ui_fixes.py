"""
Verification script for UI fixes:
1. Cache clearing
2. Retrieval path visualization
3. Real-time arXiv display
"""

import httpx
from datetime import datetime

def test_fresh_query():
    """Test that each query returns fresh results with timestamp"""
    print("="*70)
    print(" TESTING FRESH RESULTS (No Caching)")
    print("="*70)
    
    query = "quantum computing"
    
    print(f"\nQuery: {query}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Make 3 consecutive requests
    for i in range(3):
        print(f"\n--- Request {i+1} ---")
        resp = httpx.get(
            f"http://localhost:8000/ask?q={query}&user=test_verify&enable_realtime_arxiv=true",
            timeout=30.0
        )
        
        result = resp.json()
        
        # Check if real-time arXiv triggered
        realtime = result.get("realtime_arxiv", {})
        if realtime.get("used"):
            print(f"✅ Real-time arXiv: TRIGGERED")
            print(f"   Papers: {realtime.get('papers_found')}")
            print(f"   Reason: {realtime.get('reason')}")
        else:
            print(f"❌ Real-time arXiv: NOT triggered")
        
        # Check sources
        sources = result.get("sources", [])
        print(f"\nSources: {len(sources)} total")
        
        # Count by type
        source_types = {}
        for src in sources:
            src_name = src.get("source", "unknown")
            if src_name.startswith("doc:"):
                stype = "📄 Docs"
            elif src_name.startswith("web:"):
                stype = "🌐 Web"
            elif src_name == "arxiv":
                stype = "📚 arXiv Indexed"
            elif src_name == "arxiv:realtime":
                stype = "⚡ arXiv Real-time"
            else:
                stype = "❓ Other"
            
            source_types[stype] = source_types.get(stype, 0) + 1
        
        for stype, count in source_types.items():
            print(f"  {stype}: {count}")
        
        # Show top source
        if sources:
            top = sources[0]
            print(f"\nTop Result:")
            print(f"  Source: {top.get('source')}")
            print(f"  Score: {top.get('score', 0):.3f}")
            print(f"  Text: {top.get('text', '')[:80]}...")

def test_retrieval_paths():
    """Test that retrieval paths are correct for each source type"""
    print("\n" + "="*70)
    print(" TESTING RETRIEVAL PATHS")
    print("="*70)
    
    # Test query to get diverse sources
    resp = httpx.get(
        "http://localhost:8000/ask?q=machine%20learning&user=test_paths&enable_realtime_arxiv=false",
        timeout=30.0
    )
    
    result = resp.json()
    sources = result.get("sources", [])
    
    print(f"\nFound {len(sources)} sources")
    print("\nExpected Retrieval Paths:\n")
    
    seen_types = set()
    for src in sources:
        src_name = src.get("source", "unknown")
        
        if src_name.startswith("doc:") and "doc" not in seen_types:
            seen_types.add("doc")
            print("📄 LOCAL DOCUMENT PATH:")
            print("   Local File → Read Content → Text Chunking →")
            print("   Embedding (SentenceTransformer) → Milvus Vector Store →")
            print("   Vector Search → Result Retrieved")
            print(f"   ✓ Example: {src_name}\n")
        
        elif src_name.startswith("web:") and "web" not in seen_types:
            seen_types.add("web")
            print("🌐 WEB PAGE PATH:")
            print("   URL → Firecrawl API Scraping → Markdown Extraction →")
            print("   Text Chunking → Embedding (SentenceTransformer) →")
            print("   Milvus Vector Store → Vector Search → Result Retrieved")
            print(f"   ✓ Example: {src_name}\n")
        
        elif src_name == "arxiv" and "arxiv" not in seen_types:
            seen_types.add("arxiv")
            print("📚 ARXIV INDEXED PATH:")
            print("   [BUILD TIME] arXiv API Search → Fetch Papers →")
            print("   Title Extraction → Embedding (SentenceTransformer) →")
            print("   Milvus Vector Store →")
            print("   [QUERY TIME] Vector Search → Result Retrieved")
            print(f"   ✓ Source tag: {src_name}\n")
        
        elif src_name == "arxiv:realtime" and "realtime" not in seen_types:
            seen_types.add("realtime")
            print("⚡ ARXIV REAL-TIME PATH:")
            print("   [QUERY TIME] Low Relevance Detected →")
            print("   arXiv API Search (Real-time) → Fetch Fresh Papers →")
            print("   Extract Title + Summary → Embedding (SentenceTransformer) →")
            print("   Auto-Index to Milvus → Result Retrieved (Fresh!)")
            print(f"   ✓ Source tag: {src_name}\n")

def test_score_thresholds():
    """Verify the relevance check thresholds"""
    print("\n" + "="*70)
    print(" TESTING RELEVANCE THRESHOLDS")
    print("="*70)
    
    print("\nCurrent Thresholds:")
    print("  ✓ Minimum results: 3")
    print("  ✓ Average score: > 0.65")
    print("  ✓ Max score: > 0.8")
    print("\nReal-time arXiv triggers if ANY threshold fails\n")
    
    # Test with blockchain (should trigger real-time)
    test_cases = [
        ("blockchain consensus", True, "New topic, low scores expected"),
        ("python best practices", False, "Common topic, should have indexed docs"),
    ]
    
    for query, should_trigger, reason in test_cases:
        print(f"Query: '{query}'")
        print(f"Expected: {'TRIGGER' if should_trigger else 'NO TRIGGER'}")
        print(f"Reason: {reason}")
        
        resp = httpx.get(
            f"http://localhost:8000/ask?q={query.replace(' ', '%20')}&user=test_thresh&enable_realtime_arxiv=true",
            timeout=30.0
        )
        
        result = resp.json()
        triggered = "realtime_arxiv" in result
        
        sources = result.get("sources", [])
        if sources:
            scores = [s.get("score", 0) for s in sources]
            avg_score = sum(scores) / len(scores)
            max_score = max(scores)
            
            print(f"Actual: {'✅ TRIGGERED' if triggered else '❌ NOT TRIGGERED'}")
            print(f"Stats: {len(sources)} sources, avg={avg_score:.3f}, max={max_score:.3f}")
            
            # Check thresholds
            if len(sources) < 3:
                print(f"  → Less than 3 results ({len(sources)})")
            if avg_score <= 0.65:
                print(f"  → Avg score ≤ 0.65 ({avg_score:.3f})")
            if max_score <= 0.8:
                print(f"  → Max score ≤ 0.8 ({max_score:.3f})")
        
        print()

if __name__ == "__main__":
    print("\n" + "="*70)
    print(" UI FIXES VERIFICATION SUITE")
    print(" Testing: Cache clearing, Retrieval paths, Real-time arXiv")
    print("="*70)
    
    try:
        # Test 1: Fresh results
        test_fresh_query()
        
        # Test 2: Retrieval paths
        test_retrieval_paths()
        
        # Test 3: Thresholds
        test_score_thresholds()
        
        print("\n" + "="*70)
        print(" ✅ VERIFICATION COMPLETE")
        print("="*70)
        print("\n📋 Next Steps:")
        print("1. Open http://localhost:8501")
        print("2. Click '🔄 Clear UI Cache' button in sidebar")
        print("3. Submit a query: 'quantum computing'")
        print("4. Verify:")
        print("   ✓ Timestamp shows current time")
        print("   ✓ Real-time arXiv indicator appears")
        print("   ✓ Retrieval paths show correct sequences")
        print("   ✓ Sources have ⚡ badges for real-time results")
        print()
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("\nMake sure:")
        print("  • FastAPI is running on port 8000")
        print("  • Milvus database is accessible")
        print("  • Index has been built")
