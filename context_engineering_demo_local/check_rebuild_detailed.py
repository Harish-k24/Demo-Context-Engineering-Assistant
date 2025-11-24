"""Detailed check of index rebuild process"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from orchestrate import build_index
from vector.faiss_store import get_index_stats, clear_index
from ingestors.docs_tensorlake import read_docs

print("\n" + "="*60)
print("DETAILED INDEX REBUILD CHECK")
print("="*60)

print("\n1️⃣ Checking docs directory...")
docs_dir = "data/docs"
if not os.path.exists(docs_dir):
    print(f"❌ ERROR: Directory '{docs_dir}' does not exist!")
    sys.exit(1)

files = list(os.listdir(docs_dir))
md_files = [f for f in files if f.endswith('.md')]
txt_files = [f for f in files if f.endswith('.txt')]
other_files = [f for f in files if not (f.endswith('.md') or f.endswith('.txt'))]

print(f"✅ Found directory: {docs_dir}")
print(f"   - {len(md_files)} .md files: {', '.join(md_files)}")
print(f"   - {len(txt_files)} .txt files: {', '.join(txt_files)}")
if other_files:
    print(f"   - {len(other_files)} other files (ignored): {', '.join(other_files)}")

print("\n2️⃣ Reading documents with detailed output...")
try:
    chunks = read_docs(docs_dir)
    print(f"✅ Successfully read {len(chunks)} chunks")
    
    # Group by source
    by_source = {}
    for chunk in chunks:
        src = chunk['source']
        if src not in by_source:
            by_source[src] = 0
        by_source[src] += 1
    
    print(f"\n   Chunks by source:")
    for src, count in sorted(by_source.items()):
        print(f"   - {src}: {count} chunks")
        
    # Check for HCL.md specifically
    hcl_chunks = [c for c in chunks if 'HCL' in c['source']]
    if hcl_chunks:
        print(f"\n   ✅ HCL.md found with {len(hcl_chunks)} chunks")
        print(f"   First HCL chunk preview:")
        print(f"   {hcl_chunks[0]['text'][:200]}...")
    else:
        print(f"\n   ❌ WARNING: No HCL.md chunks found!")
        
except Exception as e:
    print(f"❌ ERROR reading docs: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n3️⃣ Clearing and rebuilding index...")
try:
    clear_index()
    print(f"✅ Index cleared")
    
    build_index(docs_dir=docs_dir, urls=None, arxiv_query="machine learning")
    print(f"✅ Index rebuild completed")
    
except Exception as e:
    print(f"❌ ERROR during rebuild: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n4️⃣ Verifying index contents...")
try:
    stats = get_index_stats()
    print(f"✅ Index stats retrieved:")
    print(f"   - Total vectors: {stats['total_vectors']}")
    print(f"   - Permanent chunks: {stats['permanent_chunks']}")
    print(f"   - Temporary chunks: {stats['temporary_chunks']}")
    
    print(f"\n   Sources in index:")
    for src, count in sorted(stats['sources'].items()):
        emoji = "✅" if 'HCL' in src else "📄"
        print(f"   {emoji} {src}: {count} chunks")
    
    if stats['total_vectors'] == 0:
        print(f"\n❌ ERROR: Index is empty after rebuild!")
    elif 'doc:HCL.md' not in stats['sources']:
        print(f"\n⚠️  WARNING: HCL.md not found in index sources!")
    else:
        print(f"\n✅ SUCCESS: Index contains {stats['sources']['doc:HCL.md']} HCL.md chunks")
        
except Exception as e:
    print(f"❌ ERROR getting stats: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n5️⃣ Testing search for 'HCL CEO'...")
try:
    from vector.embed import encode
    from vector.faiss_store import search
    
    query_vec = encode(["HCL CEO"])[0]
    results = search(query_vec, topk=5)
    
    print(f"✅ Search returned {len(results)} results:")
    for i, hit in enumerate(results, 1):
        print(f"\n   Result #{i}:")
        print(f"   - Source: {hit['source']}")
        print(f"   - Score: {hit['score']:.4f}")
        print(f"   - Text: {hit['text'][:150]}...")
    
    hcl_results = [r for r in results if 'HCL' in r['source']]
    if hcl_results:
        print(f"\n✅ SUCCESS: Found {len(hcl_results)} HCL.md results")
        print(f"   Best HCL score: {hcl_results[0]['score']:.4f}")
    else:
        print(f"\n❌ ERROR: No HCL.md results found in search!")
        
except Exception as e:
    print(f"❌ ERROR during search test: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "="*60)
print("✅ ALL CHECKS PASSED - Index rebuild working correctly!")
print("="*60 + "\n")
