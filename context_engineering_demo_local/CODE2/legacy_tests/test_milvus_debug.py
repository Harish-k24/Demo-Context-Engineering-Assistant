"""Debug script to check what's in Milvus after auto-indexing"""
from vector.embed import encode
from vector.milvus_store import search
import time

query = "blockchain technology consensus"

print("\n" + "="*70)
print("DEBUGGING MILVUS AUTO-INDEXING")
print("="*70)

# Encode the query
print(f"\n📝 Query: '{query}'")
qv = encode([query])[0]
print(f"✓ Query encoded to {len(qv)}-dim vector")

# Search Milvus
print(f"\n🔍 Searching Milvus for top 12 results...")
hits = search(qv, topk=12)

print(f"\n📊 Found {len(hits)} results from Milvus")

if hits:
    # Group by source type
    by_source = {}
    for hit in hits:
        src = hit.get('source', 'unknown')
        if src not in by_source:
            by_source[src] = []
        by_source[src].append(hit)
    
    print(f"\n📂 Results by source type:")
    for src_type, items in by_source.items():
        scores = [h.get('score', 0) for h in items]
        print(f"  {src_type}: {len(items)} results")
        print(f"    Scores: {min(scores):.3f} - {max(scores):.3f}, avg: {sum(scores)/len(scores):.3f}")
    
    print(f"\n🎯 Top 5 results from Milvus:")
    for i, hit in enumerate(hits[:5], 1):
        score = hit.get('score', 0)
        source = hit.get('source', 'unknown')
        text = hit.get('text', '')[:80]
        print(f"\n{i}. [{source}] Score: {score:.4f}")
        print(f"   {text}...")
    
    # Check if we have arxiv:realtime sources
    realtime_arxiv = [h for h in hits if h.get('source') == 'arxiv:realtime']
    print(f"\n⚡ arXiv:realtime results: {len(realtime_arxiv)}")
    if realtime_arxiv:
        scores = [h.get('score', 0) for h in realtime_arxiv]
        print(f"   Scores: {min(scores):.3f} - {max(scores):.3f}")
        print(f"   Max score: {max(scores):.3f}")
        
        if max(scores) <= 0.8:
            print(f"\n   ⚠️ ISSUE: Max score {max(scores):.3f} ≤ 0.8 threshold")
            print(f"   This will trigger real-time arXiv AGAIN even though data is indexed!")
        else:
            print(f"\n   ✓ Max score {max(scores):.3f} > 0.8 - Should NOT trigger real-time")
    else:
        print("   ⚠️ No arxiv:realtime sources found in Milvus!")
        print("   This means auto-indexing failed or data was not persisted")
    
    # Check overall scores
    all_scores = [h.get('score', 0) for h in hits]
    avg_score = sum(all_scores) / len(all_scores)
    max_score = max(all_scores)
    
    print(f"\n📈 Overall statistics:")
    print(f"   Average score: {avg_score:.3f}")
    print(f"   Max score: {max_score:.3f}")
    print(f"   Results >= 3: {len(hits) >= 3}")
    
    # Check threshold conditions
    print(f"\n🔍 Threshold check:")
    print(f"   len(hits) >= 3: {len(hits) >= 3}")
    print(f"   avg_score > 0.65: {avg_score > 0.65} (avg={avg_score:.3f})")
    print(f"   max_score > 0.8: {max_score > 0.8} (max={max_score:.3f})")
    
    has_good_results = len(hits) >= 3 and avg_score > 0.65 and max_score > 0.8
    print(f"\n   has_good_results = {has_good_results}")
    print(f"   Would trigger real-time arXiv: {not has_good_results}")
    
else:
    print("❌ No results found in Milvus!")

print("\n" + "="*70 + "\n")
