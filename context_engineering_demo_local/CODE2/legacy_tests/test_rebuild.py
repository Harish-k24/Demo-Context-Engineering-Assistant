#!/usr/bin/env python3
"""Quick test after index rebuild"""
from orchestrate import run_query
import json

print("=" * 70)
print("TESTING REBUILT FAISS INDEX")
print("=" * 70)

# Test with relevant query
r = run_query('what is machine learning', user='test', enable_realtime_arxiv=True)

print("\n=== QUERY RESULTS ===")
print(f"Realtime arXiv triggered: {r.get('realtime_arxiv', {}).get('used', False)}")
print(f"Max score: {r['metrics']['max_score']:.3f}")
print(f"Avg score: {r['metrics']['avg_score']:.3f}")
print(f"Total hits: {r['metrics']['total_hits']}")
print(f"Has indexed arXiv: {r['metrics']['has_indexed_arxiv']}")

print(f"\nTop 5 sources:")
for i, s in enumerate(r['sources'][:5], 1):
    print(f"  {i}. {s['source'][:60]:60} | Score: {s['score']:.3f}")

if r.get('realtime_arxiv', {}).get('used', False):
    print(f"\n❌ PROBLEM: arXiv was triggered when it shouldn't be!")
    print(f"   Reason: {r['realtime_arxiv'].get('reason')}")
else:
    print(f"\n✅ SUCCESS: Using local FAISS data (no arXiv trigger)")
