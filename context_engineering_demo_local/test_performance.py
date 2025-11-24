"""Performance diagnostic - identify bottlenecks"""
import sys
import os
import time
sys.path.insert(0, os.path.dirname(__file__))

print("\n" + "="*70)
print("PERFORMANCE DIAGNOSTIC - IDENTIFYING BOTTLENECKS")
print("="*70)

# Test 1: LLM Availability
print("\n1️⃣ Checking LLM availability...")
start = time.time()
from agents.llm_provider import check_llm_availability
status = check_llm_availability()
elapsed = time.time() - start

print(f"   Time: {elapsed:.3f}s")
print(f"   OpenAI: {'✅' if status['openai'] else '❌'}")
print(f"   Ollama: {'✅' if status['ollama'] else '❌'}")
print(f"   Text fallback: {'✅' if status['fallback'] else '❌'}")

# Test 2: Vector Search
print("\n2️⃣ Testing vector search speed...")
from vector.embed import encode
from vector.faiss_store import search

queries = ["machine learning", "API design", "database optimization"]
total_search_time = 0

for q in queries:
    start = time.time()
    qv = encode([q])[0]
    results = search(qv, topk=12)
    elapsed = time.time() - start
    total_search_time += elapsed
    print(f"   '{q}': {elapsed:.3f}s ({len(results)} results)")

avg_search = total_search_time / len(queries)
print(f"   Average search time: {avg_search:.3f}s")

# Test 3: LLM Synthesis (if available)
print("\n3️⃣ Testing LLM synthesis speed...")
from agents.llm_provider import get_llm

llm = get_llm()
if llm:
    print("   Testing LLM response time...")
    start = time.time()
    try:
        from langchain_core.messages import HumanMessage
        response = llm.invoke([HumanMessage(content="What is 2+2? Answer in one sentence.")])
        elapsed = time.time() - start
        print(f"   ✅ LLM response time: {elapsed:.3f}s")
        print(f"   Response: {response.content[:100]}")
    except Exception as e:
        elapsed = time.time() - start
        print(f"   ❌ LLM failed after {elapsed:.3f}s")
        print(f"   Error: {e}")
else:
    print("   ⏭️ No LLM available - skipping test")

# Test 4: Text-based synthesis (fallback)
print("\n4️⃣ Testing text-based synthesis speed...")
from agents.synth_agent import synthesize_answer

# Get some test chunks
qv = encode(["machine learning"])[0]
chunks = search(qv, topk=6)

start = time.time()
answer = synthesize_answer("What is machine learning?", chunks)
elapsed = time.time() - start

print(f"   Time: {elapsed:.3f}s")
print(f"   Answer length: {len(answer)} chars")
print(f"   Answer preview: {answer[:150]}...")

# Test 5: Full query workflow
print("\n5️⃣ Testing full query workflow...")
start = time.time()
try:
    from orchestrate import run_query
    result = run_query("What is machine learning?", user="test", enable_realtime_arxiv=False)
    elapsed = time.time() - start
    print(f"   ✅ Total time: {elapsed:.3f}s")
    print(f"   Sources: {len(result['sources'])}")
    print(f"   Answer length: {len(result['answer'])} chars")
except Exception as e:
    elapsed = time.time() - start
    print(f"   ❌ Failed after {elapsed:.3f}s")
    print(f"   Error: {e}")

# Performance Summary
print("\n" + "="*70)
print("PERFORMANCE ANALYSIS")
print("="*70)

print(f"""
Component Breakdown:
1. LLM Check:        {elapsed:.3f}s  {'⚡ Fast' if elapsed < 0.5 else '⚠️ Slow' if elapsed < 2 else '❌ Very Slow'}
2. Vector Search:    {avg_search:.3f}s  {'⚡ Fast' if avg_search < 0.1 else '⚠️ Slow' if avg_search < 0.5 else '❌ Very Slow'}
3. LLM Synthesis:    {'Not tested' if not llm else f'{elapsed:.3f}s'}
4. Text Synthesis:   {elapsed:.3f}s  {'⚡ Fast' if elapsed < 0.1 else '⚠️ Slow'}

Recommendations:
""")

if not status['openai'] and not status['ollama']:
    print("⚠️ CRITICAL: No LLM available - system may be hanging on LLM calls")
    print("   • Install Ollama: https://ollama.ai/download")
    print("   • OR set OPENAI_API_KEY in .env")
    print("   • OR disable LLM and use text fallback only")
    
if avg_search > 0.5:
    print("⚠️ Vector search is slow")
    print("   • Consider using GPU acceleration for embeddings")
    print("   • Reduce index size or optimize chunking")

print("\n" + "="*70)
