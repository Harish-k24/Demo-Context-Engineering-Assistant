"""Test script to verify real-time arXiv is working correctly"""
import httpx
import json

def test_query(query_text, user="test"):
    """Test a query and display real-time arXiv behavior"""
    print(f"\n{'='*70}")
    print(f"QUERY: {query_text}")
    print('='*70)
    
    url = f"http://localhost:8000/ask?q={query_text}&user={user}&enable_realtime_arxiv=true"
    url = url.replace(" ", "%20")
    
    try:
        resp = httpx.get(url, timeout=30.0)
        result = resp.json()
        
        # Check if real-time arXiv was triggered
        realtime_used = "realtime_arxiv" in result
        
        print(f"\n📊 RESULTS:")
        print(f"  Status Code: {resp.status_code}")
        print(f"  Real-time arXiv Triggered: {'✅ YES' if realtime_used else '❌ NO'}")
        
        if realtime_used:
            arxiv_info = result["realtime_arxiv"]
            print(f"  Papers Found: {arxiv_info['papers_found']}")
            print(f"  Reason: {arxiv_info['reason']}")
        
        # Analyze sources
        sources = result.get('sources', [])
        print(f"\n  Total Sources: {len(sources)}")
        
        # Count by type
        realtime_arxiv = [s for s in sources if s.get('source') == 'arxiv:realtime']
        indexed_arxiv = [s for s in sources if s.get('source') == 'arxiv']
        docs = [s for s in sources if s.get('source', '').startswith('doc:')]
        web = [s for s in sources if s.get('source', '').startswith('web:')]
        
        print(f"    ⚡ Real-time arXiv: {len(realtime_arxiv)}")
        print(f"    📚 Indexed arXiv: {len(indexed_arxiv)}")
        print(f"    📄 Local Docs: {len(docs)}")
        print(f"    🌐 Web: {len(web)}")
        
        # Show score distribution
        if sources:
            scores = [s.get('score', 0) for s in sources]
            avg_score = sum(scores) / len(scores)
            max_score = max(scores)
            min_score = min(scores)
            
            print(f"\n📈 SCORE DISTRIBUTION:")
            print(f"  Average: {avg_score:.3f}")
            print(f"  Max: {max_score:.3f}")
            print(f"  Min: {min_score:.3f}")
        
        # Show top 3 sources
        if sources:
            print(f"\n🎯 TOP 3 SOURCES:")
            for i, src in enumerate(sources[:3], 1):
                source_name = src.get('source', 'Unknown')
                score = src.get('score', 0)
                text = src.get('text', '')[:100]
                print(f"\n  {i}. [{source_name.upper()}] Score: {score:.3f}")
                print(f"     {text}...")
        
        return result
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return None

if __name__ == "__main__":
    print("\n" + "="*70)
    print(" REAL-TIME ARXIV TESTING SUITE")
    print("="*70)
    
    # Test 1: Topic definitely not in index
    print("\n\n🧪 TEST 1: Topic NOT in index (should trigger real-time)")
    test_query("blockchain consensus algorithms", user="test1")
    
    # Test 2: Topic partially in index
    print("\n\n🧪 TEST 2: Topic PARTIALLY in index")
    test_query("quantum computing", user="test2")
    
    # Test 3: Generic ML topic
    print("\n\n🧪 TEST 3: Generic ML topic")
    test_query("neural network optimization", user="test3")
    
    print("\n\n" + "="*70)
    print(" TESTING COMPLETE")
    print("="*70)
    print("\n✅ If real-time arXiv triggered for queries 1-2, the feature is working!")
    print("📝 Check the UI at http://localhost:8501 to verify visualization.\n")
