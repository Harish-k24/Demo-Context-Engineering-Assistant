#!/usr/bin/env python3
"""Test FAISS scoring - verify it returns correct similarity scores"""

from vector.embed import encode
from vector.faiss_store import search

# Test 1: Relevant query
print("=" * 60)
print("TEST 1: Relevant query - 'machine learning basics'")
print("=" * 60)
query_vec = encode("machine learning basics")
results = search(query_vec, topk=5)

for i, hit in enumerate(results, 1):
    print(f"\n{i}. Score: {hit['score']:.4f} | Source: {hit['source']}")
    print(f"   Text: {hit['text'][:100]}...")

# Test 2: Irrelevant query
print("\n" + "=" * 60)
print("TEST 2: Irrelevant query - 'cooking recipes for dinner'")
print("=" * 60)
query_vec2 = encode("cooking recipes for dinner")
results2 = search(query_vec2, topk=5)

for i, hit in enumerate(results2, 1):
    print(f"\n{i}. Score: {hit['score']:.4f} | Source: {hit['source']}")
    print(f"   Text: {hit['text'][:100]}...")

# Summary
print("\n" + "=" * 60)
print("SCORING VERIFICATION:")
print("=" * 60)
if results:
    print(f"✓ Relevant query top score: {results[0]['score']:.4f}")
    print(f"  Expected: > 0.5 (higher = more similar)")
if results2:
    print(f"✓ Irrelevant query top score: {results2[0]['score']:.4f}")
    print(f"  Expected: < 0.3 (lower = less similar)")

if results and results2:
    if results[0]['score'] > results2[0]['score']:
        print("\n✅ FAISS SCORING CORRECT: Relevant scores higher than irrelevant!")
    else:
        print("\n❌ FAISS SCORING BROKEN: Irrelevant scores higher - same bug as Milvus!")
