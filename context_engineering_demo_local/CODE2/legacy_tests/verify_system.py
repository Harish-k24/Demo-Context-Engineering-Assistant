#!/usr/bin/env python3
"""Complete system verification test"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 70)
print("SYSTEM VERIFICATION")
print("=" * 70)

# Test 1: Check FAISS index
print("\n1. Checking FAISS index...")
try:
    from vector.faiss_store import ensure_index
    index, metadata = ensure_index()
    print(f"   ✓ FAISS index loaded: {index.ntotal} vectors")
except Exception as e:
    print(f"   ✗ FAISS error: {e}")

# Test 2: Check imports
print("\n2. Checking imports...")
try:
    from orchestrate import run_query, build_index
    print("   ✓ orchestrate.py imports successfully")
except Exception as e:
    print(f"   ✗ Import error: {e}")

# Test 3: Run test queries
print("\n3. Testing queries...")
from orchestrate import run_query

# Test 3a: Relevant query
print("\n   3a. Relevant query: 'machine learning basics'")
try:
    r1 = run_query('machine learning basics', user='test', enable_realtime_arxiv=True)
    print(f"      Max score: {r1['metrics']['max_score']:.3f}")
    print(f"      Avg score: {r1['metrics']['avg_score']:.3f}")
    print(f"      arXiv triggered: {r1.get('realtime_arxiv', {}).get('used', False)}")
    if r1.get('realtime_arxiv', {}).get('used', False):
        print("      ⚠️  WARNING: arXiv should NOT be triggered for this query!")
    else:
        print("      ✓ PASS: Using local data")
except Exception as e:
    print(f"      ✗ Error: {e}")

# Test 3b: Pinkpanther query
print("\n   3b. Strong local match: 'who is pinkpanther'")
try:
    r2 = run_query('who is pinkpanther', user='test', enable_realtime_arxiv=True)
    print(f"      Max score: {r2['metrics']['max_score']:.3f}")
    print(f"      Avg score: {r2['metrics']['avg_score']:.3f}")
    print(f"      arXiv triggered: {r2.get('realtime_arxiv', {}).get('used', False)}")
    if r2.get('realtime_arxiv', {}).get('used', False):
        print("      ⚠️  WARNING: arXiv should NOT be triggered (strong local match)!")
    else:
        print("      ✓ PASS: Using local data")
except Exception as e:
    print(f"      ✗ Error: {e}")

# Test 3c: Irrelevant query
print("\n   3c. Irrelevant query: 'quantum computing applications'")
try:
    r3 = run_query('quantum computing applications', user='test', enable_realtime_arxiv=True)
    print(f"      Max score: {r3['metrics']['max_score']:.3f}")
    print(f"      Avg score: {r3['metrics']['avg_score']:.3f}")
    print(f"      arXiv triggered: {r3.get('realtime_arxiv', {}).get('used', False)}")
    if not r3.get('realtime_arxiv', {}).get('used', False):
        print("      ⚠️  WARNING: arXiv SHOULD be triggered (no relevant local data)!")
    else:
        print(f"      ✓ PASS: arXiv triggered - {r3['realtime_arxiv']['papers_found']} papers found")
except Exception as e:
    print(f"      ✗ Error: {e}")

# Test 4: Check API endpoint
print("\n4. Checking API availability...")
try:
    import requests
    response = requests.get("http://localhost:8000/", timeout=2)
    if response.status_code == 200:
        print("   ✓ FastAPI server is running")
    else:
        print(f"   ⚠️  API returned status {response.status_code}")
except requests.exceptions.ConnectionError:
    print("   ✗ FastAPI server not running")
except Exception as e:
    print(f"   ✗ API check error: {e}")

print("\n" + "=" * 70)
print("VERIFICATION COMPLETE")
print("=" * 70)
