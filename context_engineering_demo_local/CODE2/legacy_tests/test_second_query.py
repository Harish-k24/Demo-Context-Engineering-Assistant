"""Test to verify second query uses indexed data instead of re-fetching from arXiv"""
import httpx
import time

def test_second_query():
    """Test that second identical query uses indexed data"""
    query = "blockchain technology consensus"
    user = f"test_double_{int(time.time())}"
    
    print("\n" + "="*70)
    print("TESTING SECOND QUERY BEHAVIOR")
    print("="*70)
    
    # First query
    print(f"\n🔵 FIRST QUERY: '{query}'")
    print("Expected: Should trigger real-time arXiv and auto-index results")
    
    url = f"http://localhost:8000/ask?q={query.replace(' ', '%20')}&user={user}&enable_realtime_arxiv=true"
    resp1 = httpx.get(url, timeout=30.0)
    result1 = resp1.json()
    
    realtime1 = result1.get("realtime_arxiv", {}).get("used", False)
    sources1 = result1.get("sources", [])
    
    print(f"  ✓ Real-time triggered: {realtime1}")
    print(f"  ✓ Sources found: {len(sources1)}")
    print(f"  ✓ Source types: {set(s.get('source') for s in sources1)}")
    
    if realtime1:
        print(f"  ✓ Papers indexed: {result1['realtime_arxiv']['papers_found']}")
    
    # Wait a moment for indexing to complete
    print("\n⏳ Waiting 2 seconds for indexing to complete...")
    time.sleep(2)
    
    # Second query (same query)
    print(f"\n🟢 SECOND QUERY (same): '{query}'")
    print("Expected: Should use indexed data, NOT trigger real-time arXiv again")
    
    resp2 = httpx.get(url, timeout=30.0)
    result2 = resp2.json()
    
    realtime2 = result2.get("realtime_arxiv", {}).get("used", False)
    sources2 = result2.get("sources", [])
    scores2 = [s.get('score', 0) for s in sources2]
    
    print(f"  ✓ Real-time triggered: {realtime2}")
    print(f"  ✓ Sources found: {len(sources2)}")
    print(f"  ✓ Source types: {set(s.get('source') for s in sources2)}")
    
    if scores2:
        print(f"  ✓ Score range: {min(scores2):.3f} - {max(scores2):.3f}")
        print(f"  ✓ Average score: {sum(scores2)/len(scores2):.3f}")
        print(f"  ✓ Max score: {max(scores2):.3f}")
    
    # Analysis
    print("\n" + "="*70)
    print("ANALYSIS")
    print("="*70)
    
    if realtime1 and not realtime2:
        print("✅ CORRECT BEHAVIOR:")
        print("   First query triggered real-time arXiv and indexed results")
        print("   Second query found indexed data with good scores")
        print("   System is working as expected!")
    elif realtime1 and realtime2:
        print("❌ ISSUE DETECTED:")
        print("   Both queries triggered real-time arXiv")
        print("   This means auto-indexed data is NOT being found or scores are too low")
        print("\n   Possible causes:")
        print("   1. Auto-indexing failed (check Milvus connection)")
        print("   2. Indexed embeddings don't match well (embedding issue)")
        print("   3. Thresholds are too strict (max_score > 0.8 threshold)")
        
        if scores2:
            max_score = max(scores2)
            if max_score <= 0.8:
                print(f"\n   ⚠️ Max score on 2nd query: {max_score:.3f} ≤ 0.8")
                print(f"      This is why real-time triggered again!")
                print(f"      The auto-indexed data should have score ~0.9+ for exact match")
    else:
        print("⚠️ UNEXPECTED: First query didn't trigger real-time arXiv")
    
    # Check if sources changed
    print(f"\n📊 Source comparison:")
    print(f"   First query sources: {len(sources1)}")
    print(f"   Second query sources: {len(sources2)}")
    
    if len(sources2) > len(sources1):
        print("   ✓ More sources found in second query (accumulation working)")
    
    return {
        "first_realtime": realtime1,
        "second_realtime": realtime2,
        "issue_detected": realtime1 and realtime2,
        "max_score_query2": max(scores2) if scores2 else 0
    }

if __name__ == "__main__":
    result = test_second_query()
    
    print("\n" + "="*70)
    if result["issue_detected"]:
        print("❌ TEST FAILED - Second query should not hit arXiv again")
        print(f"\nRoot cause: Max score {result['max_score_query2']:.3f} ≤ 0.8 threshold")
        print("\nRecommended fix: Check auto-indexing or adjust threshold")
    else:
        print("✅ TEST PASSED - System working correctly!")
    print("="*70 + "\n")
