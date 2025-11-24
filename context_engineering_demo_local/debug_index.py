"""Debug script to check what's in the FAISS index"""
import sys
sys.path.insert(0, '.')

from vector.faiss_store import get_index_stats, ensure_index, search
from vector.embed import encode

print("=" * 80)
print("INDEX DEBUG - Checking FAISS Contents")
print("=" * 80)

# Get stats
stats = get_index_stats()
print(f"\n📊 Index Statistics:")
print(f"  Total vectors: {stats['total_vectors']}")
print(f"  Permanent chunks: {stats['permanent_chunks']}")
print(f"  Temporary chunks: {stats['temporary_chunks']}")
print(f"\n📚 Sources in index:")
for source, count in sorted(stats['sources'].items()):
    print(f"  {source}: {count} chunks")

# Get the actual index data
index, metadata = ensure_index()
print(f"\n🔍 Searching for HCL-related content...")
print(f"  Total metadata entries: {len(metadata['texts'])}")

# Check if HCL.md is in the index
hcl_chunks = []
for i, (text, source) in enumerate(zip(metadata['texts'], metadata['sources'])):
    if 'HCL' in source or 'HCL' in text:
        hcl_chunks.append({
            'index': i,
            'source': source,
            'text_preview': text[:150]
        })

if hcl_chunks:
    print(f"\n✅ Found {len(hcl_chunks)} HCL-related chunks:")
    for chunk in hcl_chunks[:5]:  # Show first 5
        print(f"\n  Chunk {chunk['index']}:")
        print(f"    Source: {chunk['source']}")
        print(f"    Text: {chunk['text_preview']}...")
else:
    print("\n❌ NO HCL chunks found in index!")
    print("\n  Showing first 5 chunks in index:")
    for i in range(min(5, len(metadata['texts']))):
        print(f"\n  Chunk {i}:")
        print(f"    Source: {metadata['sources'][i]}")
        print(f"    Text: {metadata['texts'][i][:100]}...")

# Test search
print("\n" + "=" * 80)
print("TESTING SEARCH: 'Who is the CEO of HCL?'")
print("=" * 80)

query = "Who is the CEO of HCL?"
qv = encode([query])[0]
results = search(qv, topk=5, exclude_temporary=False)

print(f"\n🔍 Search Results ({len(results)} found):")
for i, result in enumerate(results, 1):
    print(f"\n  Result {i}:")
    print(f"    Source: {result['source']}")
    print(f"    Score: {result['score']:.4f}")
    print(f"    Text: {result['text'][:100]}...")

print("\n" + "=" * 80)
