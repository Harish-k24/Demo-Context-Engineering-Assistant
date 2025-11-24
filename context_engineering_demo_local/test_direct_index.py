"""Direct test of index building without API"""
import sys
import os

# Add current dir to path
sys.path.insert(0, os.path.dirname(__file__))

from ingestors.docs_tensorlake import read_docs
from vector.embed import encode
from vector.faiss_store import upsert, search, get_index_stats, clear_index

print("\n=== Step 1: Clear existing index ===")
clear_index()
print("Index cleared")

print("\n=== Step 2: Read docs from data/docs ===")
chunks = read_docs("data/docs")
print(f"Total chunks read: {len(chunks)}")

if chunks:
    print(f"\nFirst 3 chunks:")
    for i, chunk in enumerate(chunks[:3]):
        print(f"\n  Chunk {i+1}:")
        print(f"  Source: {chunk['source']}")
        print(f"  Text preview: {chunk['text'][:150]}...")

print("\n=== Step 3: Encode chunks ===")
if chunks:
    texts = [c["text"] for c in chunks]
    print(f"Encoding {len(texts)} texts...")
    embs = encode(texts)
    print(f"Generated embeddings shape: {embs.shape}")
    
    print("\n=== Step 4: Insert into FAISS ===")
    upsert(chunks, embs)
    print("Upsert complete")

print("\n=== Step 5: Check index stats ===")
stats = get_index_stats()
print(f"Index stats: {stats}")

print("\n=== Step 6: Test search for 'HCL CEO' ===")
query_vec = encode(["HCL CEO"])[0]
results = search(query_vec, topk=5)

print(f"\nSearch returned {len(results)} results:")
for i, hit in enumerate(results):
    print(f"\n  Result {i+1}:")
    print(f"  Source: {hit['source']}")
    print(f"  Score: {hit['score']:.3f}")
    print(f"  Text: {hit['text'][:150]}...")
