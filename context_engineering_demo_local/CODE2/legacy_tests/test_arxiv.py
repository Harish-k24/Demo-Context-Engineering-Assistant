"""
Test script to verify arXiv Papers integration is working
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

print("\n" + "="*70)
print("  🔬 TESTING arXiv PAPERS INTEGRATION")
print("="*70 + "\n")

# Test 1: Test arXiv API connection
print("📡 Test 1: Testing arXiv API Connection...")
print("-" * 70)
try:
    from ingestors.arxiv import search_arxiv
    
    print("Searching arXiv for 'machine learning'...")
    results = search_arxiv("machine learning", max_results=3)
    
    if results:
        print(f"✅ SUCCESS! Retrieved {len(results)} papers from arXiv\n")
        print("📚 Sample Results:")
        for idx, paper in enumerate(results, 1):
            print(f"  {idx}. {paper['text'][:80]}...")
            print(f"     Source: {paper['source']}")
        print()
    else:
        print("⚠️  No results returned from arXiv (might be connection issue)")
        print()
except Exception as e:
    print(f"❌ ERROR: {type(e).__name__}: {e}\n")

# Test 2: Check if arXiv papers are in the index
print("📊 Test 2: Checking if arXiv papers are indexed in Milvus...")
print("-" * 70)
try:
    from vector.milvus_store import connect
    from pymilvus import Collection
    
    # Connect to Milvus
    collection = connect()
    
    # Count total documents
    collection.load()
    total_count = collection.num_entities
    print(f"Total indexed chunks in Milvus: {total_count}")
    
    # Try to find arXiv sources
    # Note: Milvus doesn't support direct filtering by string in this setup,
    # so we'll need to search and check results
    
    if total_count > 0:
        print("✅ Index is populated")
        print("💡 To see arXiv results, rebuild the index or search for relevant terms\n")
    else:
        print("⚠️  Index is empty - you need to rebuild it")
        print("   Run: Click 'Rebuild Index' in the UI or use the API\n")
        
except Exception as e:
    print(f"⚠️  Could not check index: {type(e).__name__}: {e}")
    print("   Make sure Milvus is running (docker-compose up -d)\n")

# Test 3: Test search with arXiv-related query
print("🔍 Test 3: Testing search for arXiv-related content...")
print("-" * 70)
try:
    from vector.embed import encode
    from vector.milvus_store import search
    
    # Search for something likely to be in arXiv papers
    test_query = "neural networks machine learning"
    print(f"Query: '{test_query}'")
    
    qv = encode([test_query])[0]
    hits = search(qv, topk=10)
    
    # Check if any results are from arXiv
    arxiv_results = [h for h in hits if h.get('source') == 'arxiv']
    
    if arxiv_results:
        print(f"✅ FOUND {len(arxiv_results)} arXiv papers in search results!\n")
        print("📚 arXiv Results:")
        for idx, result in enumerate(arxiv_results, 1):
            score = result.get('score', 0)
            text = result.get('text', 'N/A')
            print(f"  {idx}. Score: {score:.3f}")
            print(f"     Text: {text[:100]}...")
        print()
    else:
        print("⚠️  No arXiv papers found in search results")
        print("   This could mean:")
        print("   1. Index needs to be rebuilt to include arXiv papers")
        print("   2. arXiv papers don't match this query well")
        print("   3. Network issue when fetching arXiv papers during indexing\n")
        
    # Show all results for reference
    if hits:
        print(f"Total search results: {len(hits)}")
        print("\nAll sources found:")
        source_types = {}
        for h in hits:
            src = h.get('source', 'Unknown')
            if src.startswith('doc:'):
                category = 'Local Docs'
            elif src.startswith('web:'):
                category = 'Web'
            elif src == 'arxiv':
                category = 'arXiv'
            else:
                category = 'Other'
            source_types[category] = source_types.get(category, 0) + 1
        
        for category, count in source_types.items():
            icon = "📄" if category == "Local Docs" else "🌐" if category == "Web" else "📚" if category == "arXiv" else "❓"
            print(f"  {icon} {category}: {count}")
        print()
    
except Exception as e:
    print(f"❌ ERROR during search: {type(e).__name__}: {e}\n")

# Test 4: Manual rebuild with arXiv
print("🔧 Test 4: Instructions for Manual Testing...")
print("-" * 70)
print("""
To manually test arXiv integration:

1️⃣  Rebuild the index (this fetches fresh arXiv papers):
   
   Method A - Via UI:
   - Go to http://localhost:8501
   - Click "🔄 Rebuild Index" in the sidebar
   
   Method B - Via API:
   - Run: curl -X POST http://localhost:8000/index?docs_dir=data/docs
   
   Method C - Via Python:
   - Run: py -c "from orchestrate import build_index; build_index()"

2️⃣  Search for arXiv-related content:
   
   In the UI, try queries like:
   - "machine learning algorithms"
   - "neural networks"
   - "deep learning architectures"
   - "context engineering"

3️⃣  Check the visualization:
   
   - Look for sources tagged with "📚 arXiv Papers"
   - Check the percentage breakdown
   - Expand sources to see which are from arXiv
""")

print("\n" + "="*70)
print("  🎯 TEST SUMMARY")
print("="*70)
print("""
✅ Tests completed!

Next steps:
1. Rebuild the index to ensure arXiv papers are included
2. Use the UI to search for ML/AI related topics
3. Check the new visualization to see arXiv sources
4. Look for the "📚 arXiv Papers" category in results

💡 TIP: arXiv papers are indexed during build_index() with the query
   "context engineering" by default. You can modify this in orchestrate.py
""")
print("="*70 + "\n")
