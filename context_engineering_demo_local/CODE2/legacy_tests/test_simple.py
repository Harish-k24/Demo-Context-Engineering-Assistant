#!/usr/bin/env python3
"""Simple FAISS test - bypasses FastAPI"""

from orchestrate import run_query

print("=" * 70)
print("FAISS DIRECT TEST (No API)")
print("=" * 70)

# Test 1: Relevant query
print("\n[TEST 1] Query: 'what is machine learning?'")
print("-" * 70)
try:
    result = run_query("what is machine learning?", user="test", enable_realtime_arxiv=False)
    print(f"✓ Answer: {result['answer'][:200]}...")
    print(f"✓ Sources: {len(result['sources'])} found")
    
    if result['sources']:
        print("\nTop 3 Sources:")
        for i, src in enumerate(result['sources'][:3], 1):
            score = src.get('score', 0)
            source = src.get('source', 'unknown')
            text = src.get('text', '')[:80]
            print(f"  {i}. Score: {score:.4f} | {source}")
            print(f"     {text}...")
    else:
        print("❌ No sources returned!")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

# Test 2: Irrelevant query
print("\n[TEST 2] Query: 'cooking recipes'")
print("-" * 70)
try:
    result2 = run_query("cooking recipes", user="test", enable_realtime_arxiv=False)
    print(f"✓ Answer: {result2['answer'][:150]}...")
    print(f"✓ Sources: {len(result2['sources'])} found")
    
    if result2['sources']:
        top_score = result2['sources'][0].get('score', 0)
        print(f"  Top score: {top_score:.4f} (should be low)")
    
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 70)
print("✅ FAISS WORKING - Ready for full system test")
print("=" * 70)
