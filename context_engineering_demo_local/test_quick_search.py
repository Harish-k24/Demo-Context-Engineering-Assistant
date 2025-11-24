"""Quick test of search functionality without API"""

import sys
sys.path.insert(0, '.')

from vector.embed import encode
from vector.faiss_store import search, get_index_stats

print("=" * 80)
print("QUICK SEARCH TEST - Direct FAISS Access")
print("=" * 80)

# Check index stats
print("\n1. Index Statistics:")
try:
    stats = get_index_stats()
    print(f"   Total vectors: {stats['total_vectors']}")
    print(f"   Permanent chunks: {stats['permanent_chunks']}")
    print(f"   Temporary chunks: {stats['temporary_chunks']}")
    print(f"   Sources: {stats['sources']}")
except Exception as e:
    print(f"   Error: {e}")
    sys.exit(1)

# Test query
query = "Who is the CEO of HCL?"
print(f"\n2. Testing Query: '{query}'")
print("-" * 80)

try:
    # Encode query
    qv = encode([query])[0]
    print(f"   ✅ Query encoded: {qv.shape}")
    
    # Search
    results = search(qv, topk=5, exclude_temporary=False)
    print(f"   ✅ Search complete: {len(results)} results")
    
    # Display results
    print(f"\n3. Search Results:")
    for idx, hit in enumerate(results, 1):
        source = hit.get('source', 'Unknown')
        score = hit.get('score', 0)
        text_preview = hit.get('text', '')[:100].replace('\n', ' ')
        print(f"\n   Result {idx}:")
        print(f"   Source: {source}")
        print(f"   Score: {score:.4f}")
        print(f"   Text: {text_preview}...")
    
    # Check max score
    if results:
        max_score = max([r.get('score', 0) for r in results])
        print(f"\n4. Score Analysis:")
        print(f"   Max score: {max_score:.4f}")
        print(f"   Threshold: 0.90")
        if max_score >= 0.90:
            print(f"   ✅ PASS: Score >= 0.90, should use local data only")
        else:
            print(f"   ⚠️  Score < 0.90, will trigger fallback")
            
            # Determine fallback type
            academic_keywords = ['machine learning', 'deep learning', 'neural', 'algorithm', 
                               'research', 'paper', 'study', 'analysis', 'model', 'training']
            is_academic = any(kw in query.lower() for kw in academic_keywords)
            
            if is_academic:
                print(f"   → Would trigger: arXiv search (academic query)")
            else:
                print(f"   → Would trigger: Web scraping (general query)")
    else:
        print(f"\n   ❌ No results found!")
        
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
