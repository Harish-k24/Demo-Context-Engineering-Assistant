# test_basic.py - Basic functionality test without external dependencies
"""
Test script to verify the context engineering workflow components.
Run this to ensure all modules are importable and basic functions work.
"""

print("[TEST] Testing Context Engineering Workflow Components\n")
print("=" * 60)

# Test 1: Import all modules
print("\n1️⃣  Testing imports...")
try:
    from vector.embed import encode
    from ingestors.docs_tensorlake import read_docs
    from ingestors.arxiv import search_arxiv
    from memory.zep_store import append, recent
    from agents.filter_agent import filter_context
    from agents.synth_agent import synthesize_answer
    print("   [CHECK] All modules imported successfully")
except ImportError as e:
    print(f"   [CROSS] Import failed: {e}")
    exit(1)

# Test 2: Document ingestion
print("\n2️⃣  Testing document ingestion...")
try:
    chunks = read_docs("data/docs")
    print(f"   [CHECK] Loaded {len(chunks)} chunks from documents")
    if chunks:
        print(f"   Sample: {chunks[0]['text'][:80]}...")
except Exception as e:
    print(f"   [CROSS] Document ingestion failed: {e}")

# Test 3: arXiv search
print("\n3️⃣  Testing arXiv integration...")
try:
    papers = search_arxiv("machine learning", max_results=3)
    print(f"   [CHECK] Retrieved {len(papers)} arXiv papers")
    if papers:
        print(f"   Sample: {papers[0]['text'][:80]}...")
except Exception as e:
    print(f"   [WARN] arXiv search failed (network issue?): {e}")

# Test 4: Embeddings
print("\n4️⃣  Testing embeddings...")
try:
    test_texts = ["context engineering", "vector search"]
    embeddings = encode(test_texts)
    print(f"   [CHECK] Generated embeddings: shape {embeddings.shape}")
except Exception as e:
    print(f"   [CROSS] Embedding failed: {e}")

# Test 5: Memory
print("\n5️⃣  Testing memory...")
try:
    append("test_user", "test query", "test response")
    history = recent("test_user", k=1)
    print(f"   [CHECK] Memory working: {len(history)} entries")
except Exception as e:
    print(f"   [CROSS] Memory failed: {e}")

# Test 6: Agent functions
print("\n6️⃣  Testing agent functions...")
try:
    test_chunks = [{"text": "test", "source": "test", "score": 0.9}]
    filtered = filter_context(test_chunks, top_k=1)
    answer = synthesize_answer("test", filtered)
    print(f"   [CHECK] Filter function working: {len(filtered)} chunks")
    print(f"   [CHECK] Synthesis function working: {len(answer)} chars")
except Exception as e:
    print(f"   [CROSS] Agent functions failed: {e}")

print("\n" + "=" * 60)
print("[SUCCESS] Basic tests completed!")
print("\nNext steps:")
print("1. Start Milvus: docker compose up -d")
print("2. Build index: py pipeline.py --index")
print("3. Query: py pipeline.py 'your question'")
