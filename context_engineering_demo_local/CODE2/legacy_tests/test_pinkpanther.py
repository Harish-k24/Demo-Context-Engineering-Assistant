#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test pinkpanther query"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from orchestrate import run_query
import json

print("=" * 70)
print("TESTING: Who is pinkpanther")
print("=" * 70)

r = run_query('who is pinkpanther', user='test', enable_realtime_arxiv=True)

print("\n=== QUERY RESULTS ===")
print(f"Realtime arXiv triggered: {r.get('realtime_arxiv', {}).get('used', False)}")

metrics = r.get('metrics', {})
if metrics:
    print(f"Max score: {metrics.get('max_score', 0):.3f}")
    print(f"Avg score: {metrics.get('avg_score', 0):.3f}")
    print(f"Total hits: {metrics.get('total_hits', 0)}")
else:
    print("No metrics available (error occurred)")

if 'error' in r:
    print(f"\nERROR: {r['error']}")

print(f"\nTop 5 sources:")
for i, s in enumerate(r.get('sources', [])[:5], 1):
    print(f"  {i}. {s['source'][:60]:60} | Score: {s['score']:.3f}")

if r.get('realtime_arxiv', {}).get('used', False):
    print(f"\n⚡ Real-time arXiv WAS triggered")
    print(f"   Reason: {r['realtime_arxiv'].get('reason')}")
    print(f"   Papers found: {r['realtime_arxiv'].get('papers_found')}")
else:
    print(f"\n✅ Using local data (no arXiv)")
