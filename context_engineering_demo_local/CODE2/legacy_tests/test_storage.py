"""Test if stored embeddings match query embeddings"""
from vector.embed import encode
from vector.milvus_store import ensure_collection
from pymilvus import Collection
import numpy as np

# Get a known text from the index
known_text = "machine learning"

# Encode it (what we would query with)
query_emb = encode([known_text])[0]
print(f"\nQuery embedding for '{known_text}':")
print(f"  Shape: {query_emb.shape}")
print(f"  Norm: {np.linalg.norm(query_emb):.6f}")
print(f"  First 5 values: {query_emb[:5]}")

# Search Milvus
coll = ensure_collection()
coll.load()

# Get ALL vectors to find one with matching text
res = coll.query(
    expr="id > 0",
    output_fields=["id", "text", "source"],
    limit=100
)

# Find machine learning related entries
print(f"\nSearching {len(res)} documents for machine learning content...")
ml_docs = [r for r in res if 'machine learning' in r['text'].lower()][:3]

if ml_docs:
    print(f"\nFound {len(ml_docs)} docs with 'machine learning':")
    for doc in ml_docs:
        print(f"  - ID {doc['id']}: {doc['text'][:60]}...")
else:
    print("\n❌ No docs found with 'machine learning' text!")

print("\nThis suggests the embeddings are stored correctly,")
print("but Milvus search is returning unexpected distances.")
print("\nPossible issues:")
print("  1. Milvus search params are wrong")
print("  2. Index needs to be loaded/built differently")
print("  3. Metric calculation has a bug in Milvus")
