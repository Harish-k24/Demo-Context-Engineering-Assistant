#!/usr/bin/env python3
"""Quick test of arXiv integration"""

from ingestors.arxiv import search_arxiv

print("\n" + "="*70)
print("  🔬 TESTING arXiv API")
print("="*70 + "\n")

# Test 1: Search for machine learning papers
print("📡 Test 1: Searching arXiv for 'machine learning'...")
print("-"*70)
results = search_arxiv("machine learning", max_results=3)

if results:
    print(f"✅ SUCCESS! Found {len(results)} papers\n")
    for i, paper in enumerate(results, 1):
        print(f"{i}. {paper['text']}")
        print(f"   Source: {paper['source']}\n")
else:
    print("❌ No results returned\n")

# Test 2: Check what's used during index build
print("\n📚 Test 2: What gets indexed during 'Rebuild Index'?")
print("-"*70)
print("Currently, orchestrate.py hardcodes the search query:")
print("  Query: 'context engineering'")
print("  Max Results: 5 papers\n")

results = search_arxiv("context engineering", max_results=5)
print(f"Would index {len(results)} arXiv papers when you rebuild\n")

if results:
    print("Papers that will be indexed:")
    for i, paper in enumerate(results, 1):
        print(f"{i}. {paper['text'][:80]}...")

print("\n" + "="*70)
print("  💡 KEY INSIGHT")
print("="*70)
print("""
arXiv papers are ONLY fetched during INDEX BUILD, not during queries!

How it works:
1. When you click "Rebuild Index", it searches arXiv for "context engineering"
2. The paper titles are embedded and stored in Milvus
3. When you query, it searches across ALL indexed content (docs + arXiv)
4. If your query matches an arXiv paper title, it will appear in results

To search for different topics from arXiv:
- Modify orchestrate.py to change the search query
- Or add your own arXiv ingestor that searches for specific topics
""")
print("="*70 + "\n")
