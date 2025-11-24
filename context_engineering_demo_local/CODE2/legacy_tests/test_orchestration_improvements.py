#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test orchestration improvements - verify thresholds, scoring, and logging"""

import sys
import io
# Fix Windows encoding issues
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from orchestrate import run_query
import json

print("=" * 70)
print("ORCHESTRATION IMPROVEMENTS TEST")
print("=" * 70)

# Test 1: Relevant query (should use local FAISS, not trigger arXiv)
print("\n" + "=" * 70)
print("TEST 1: Relevant query - 'machine learning basics'")
print("=" * 70)
result1 = run_query("machine learning basics", user="test", enable_realtime_arxiv=True)
print(f"\n✓ Answer generated: {len(result1['answer'])} chars")
print(f"✓ Sources: {len(result1['sources'])}")
print(f"✓ Metrics: {json.dumps(result1.get('metrics', {}), indent=2)}")
print(f"✓ Realtime arXiv used: {result1.get('realtime_arxiv', {}).get('used', False)}")
if result1.get('realtime_arxiv'):
    print(f"  Reason: {result1['realtime_arxiv'].get('reason')}")
    print(f"  Details: {json.dumps(result1['realtime_arxiv'].get('trigger_details', {}), indent=2)}")

# Test 2: Previously indexed query (should find exact match)
print("\n" + "=" * 70)
print("TEST 2: Previously indexed query - 'machine learning' (from index build)")
print("=" * 70)
result2 = run_query("machine learning", user="test", enable_realtime_arxiv=True)
print(f"\n✓ Answer generated: {len(result2['answer'])} chars")
print(f"✓ Sources: {len(result2['sources'])}")
print(f"✓ Metrics: {json.dumps(result2.get('metrics', {}), indent=2)}")
print(f"✓ Realtime arXiv used: {result2.get('realtime_arxiv', {}).get('used', False)}")
if result2.get('realtime_arxiv'):
    print(f"  Reason: {result2['realtime_arxiv'].get('reason')}")

# Test 3: Irrelevant query (should trigger arXiv fallback)
print("\n" + "=" * 70)
print("TEST 3: Irrelevant query - 'quantum computing applications'")
print("=" * 70)
result3 = run_query("quantum computing applications", user="test", enable_realtime_arxiv=True)
print(f"\n✓ Answer generated: {len(result3['answer'])} chars")
print(f"✓ Sources: {len(result3['sources'])}")
print(f"✓ Metrics: {json.dumps(result3.get('metrics', {}), indent=2)}")
print(f"✓ Realtime arXiv used: {result3.get('realtime_arxiv', {}).get('used', False)}")
if result3.get('realtime_arxiv'):
    print(f"  Reason: {result3['realtime_arxiv'].get('reason')}")
    print(f"  Details: {json.dumps(result3['realtime_arxiv'].get('trigger_details', {}), indent=2)}")
    print(f"  Papers found: {result3['realtime_arxiv'].get('papers_found')}")

# Summary
print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)
print(f"Test 1 (Relevant): arXiv triggered = {result1.get('realtime_arxiv', {}).get('used', False)} (Expected: False)")
print(f"Test 2 (Indexed): arXiv triggered = {result2.get('realtime_arxiv', {}).get('used', False)} (Expected: False)")
print(f"Test 3 (Irrelevant): arXiv triggered = {result3.get('realtime_arxiv', {}).get('used', False)} (Expected: True)")

# Verify scores
print("\n" + "=" * 70)
print("SCORE VERIFICATION")
print("=" * 70)
print(f"Test 1 max score: {result1['metrics']['max_score']:.3f} (Expected: >= 0.50)")
print(f"Test 2 max score: {result2['metrics']['max_score']:.3f} (Expected: >= 0.50)")
print(f"Test 3 max score before arXiv: {result3.get('realtime_arxiv', {}).get('trigger_details', {}).get('max_score_before', 0):.3f} (Expected: < 0.50)")

# Check if improvements work
all_pass = True
if result1.get('realtime_arxiv', {}).get('used', False):
    print("\n❌ FAIL: Test 1 should NOT trigger arXiv (relevant content exists)")
    all_pass = False
if result2.get('realtime_arxiv', {}).get('used', False):
    print("\n❌ FAIL: Test 2 should NOT trigger arXiv (indexed query match)")
    all_pass = False
if not result3.get('realtime_arxiv', {}).get('used', False):
    print("\n❌ FAIL: Test 3 SHOULD trigger arXiv (no relevant local content)")
    all_pass = False

if all_pass:
    print("\n✅ ALL TESTS PASSED - Orchestration improvements working correctly!")
else:
    print("\n⚠️  Some tests failed - review thresholds and logic")
