"""Direct test of Milvus scoring"""
from pymilvus import Collection
from vector.embed import encode
from vector.milvus_store import ensure_collection

# Get collection
coll = ensure_collection()
coll.load()

# Test query
query = "machine learning"
qv = encode([query])[0]

print(f"\n=== Direct Milvus Test ===")
print(f"Query: '{query}'")
print(f"Embedding shape: {qv.shape}\n")

# Search
res = coll.search(
    [qv.tolist()],
    "emb",
    param={"nprobe": 16},
    limit=5,
    output_fields=["text", "source"]
)

print("Results (sorted by Milvus):\n")
for i, h in enumerate(res[0], 1):
    dist = float(h.distance)
    text = h.entity.get("text", "")[:60]
    source = h.entity.get("source", "")
    
    print(f"{i}. Distance: {dist:.6f}")
    print(f"   Source: {source}")
    print(f"   Text: {text}...")
    print()

print("\nInterpretation:")
print("If this is COSINE metric:")
print("- Lower distance should mean MORE similar (better match)")
print("- Results should be sorted ascending (best matches first)")
print("\nExpected for 'machine learning' query:")
print("- 'machine_learning_basics.md' should have LOW distance (< 0.3)")
print("- 'api_design_principles.md' should have HIGH distance (> 0.7)")
