"""Trace the distance-to-score conversion issue"""
from vector.embed import encode
from pymilvus import Collection
from vector.milvus_store import ensure_collection

# Direct Milvus query
coll = ensure_collection()
coll.load()

queries = [
    "machine learning algorithms",  # Should match well
    "cooking recipes"  # Should NOT match
]

for query in queries:
    print(f"\n{'='*70}")
    print(f"Query: '{query}'")
    print('='*70)
    
    qv = encode([query])[0]
    res = coll.search(
        [qv.tolist()],
        "emb",
        param={"nprobe": 16},
        limit=3,
        output_fields=["text", "source"]
    )
    
    print("\nTop 3 results from Milvus:\n")
    for i, h in enumerate(res[0], 1):
        dist = float(h.distance)
        source = h.entity.get("source", "")
        text = h.entity.get("text", "")[:50]
        
        # Current formula
        score_current = 1.0 - dist
        
        # Alternative formulas to test
        score_direct = dist
        score_inverted = 2.0 - dist
        
        print(f"{i}. Source: {source}")
        print(f"   Text: {text}...")
        print(f"   RAW distance from Milvus: {dist:.6f}")
        print(f"   Current score (1-dist): {score_current:.6f}")
        print(f"   If using dist directly: {score_direct:.6f}")
        print(f"   If using (2-dist): {score_inverted:.6f}")
        print()

print("\n" + "="*70)
print("ANALYSIS")
print("="*70)
print("\nFor COSINE metric, Milvus returns:")
print("  distance = 1 - cosine_similarity")
print("  where cosine_similarity is in [-1, 1]")
print("\nSo distance range is [0, 2]:")
print("  0.0 = identical vectors (similarity = 1.0)")
print("  1.0 = orthogonal vectors (similarity = 0.0)")
print("  2.0 = opposite vectors (similarity = -1.0)")
print("\nTo convert distance → similarity score:")
print("  score = 1 - distance ✓ (this is correct!)")
print("\nBUT if the model/data produces:")
print("  - Small distances for UNrelated content")
print("  - Large distances for RELATED content")
print("Then we have a DATA or MODEL problem, not a formula problem!")
print("="*70 + "\n")
