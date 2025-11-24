"""Debug Milvus distance values"""
from vector.embed import encode
from vector.milvus_store import ensure_collection

query = "japanese tea ceremony"
print(f"\n=== Testing query: '{query}' ===\n")

# Encode query
qv = encode([query])[0]
print(f"Query vector shape: {qv.shape}")

# Search Milvus directly
coll = ensure_collection()
coll.load()
res = coll.search(
    [qv.tolist()],
    "emb",
    param={"nprobe": 16},
    limit=5,
    output_fields=["text", "source"]
)

print(f"\nTop 5 results:\n")
for i, h in enumerate(res[0], 1):
    distance = float(h.distance)
    text = h.entity.get("text", "")[:80]
    source = h.entity.get("source", "")
    
    # Try different score calculations
    score_method1 = 1 - distance  # Original
    score_method2 = 1 - (distance / 2)  # New
    score_method3 = distance  # Raw distance
    
    print(f"{i}. Source: {source}")
    print(f"   Distance (raw): {distance:.6f}")
    print(f"   Score (1-dist): {score_method1:.6f}")
    print(f"   Score (1-dist/2): {score_method2:.6f}")
    print(f"   Text: {text}...")
    print()

print("\n=== Interpretation ===")
print("For COSINE metric in Milvus:")
print("- Distance = cosine distance (1 - cosine_similarity)")
print("- Range: [0, 2] where 0=identical, 2=opposite")
print("- Lower distance = more similar")
print("- Correct score: 1 - distance (converts to similarity [0,1])")
