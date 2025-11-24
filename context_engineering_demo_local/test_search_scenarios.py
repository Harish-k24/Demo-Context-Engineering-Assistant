"""
Test script to verify search functionality with different scenarios
Tests the 0.90 threshold and smart fallback behavior
"""

import requests
import json
from datetime import datetime

API_URL = "http://localhost:8000"

def print_separator(title):
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")

def test_query(query, scenario_name):
    """Test a query and display results"""
    print(f"🔍 Testing: {scenario_name}")
    print(f"   Query: \"{query}\"")
    print("-" * 80)
    
    try:
        response = requests.get(
            f"{API_URL}/ask",
            params={"q": query, "user": "test_user"},
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            
            # Display answer summary
            answer = result.get('answer', '')
            print(f"\n✅ Answer received ({len(answer)} chars)")
            print(f"   Preview: {answer[:200]}...")
            
            # Display sources
            sources = result.get('sources', [])
            print(f"\n📚 Sources ({len(sources)} found):")
            for idx, source in enumerate(sources, 1):
                src_name = source.get('source', 'Unknown')
                score = source.get('score', 0)
                text_preview = source.get('text', '')[:80].replace('\n', ' ')
                print(f"   {idx}. [{src_name}] Score: {score:.3f}")
                print(f"      {text_preview}...")
            
            # Check for realtime search
            realtime = result.get('realtime_search', {})
            if realtime.get('used'):
                print(f"\n⚡ Realtime Search Triggered:")
                print(f"   Reason: {realtime.get('reason', 'N/A')}")
                print(f"   arXiv papers: {realtime.get('arxiv_papers', 0)}")
                print(f"   Web results: {realtime.get('web_results', 0)}")
            else:
                print(f"\n✅ Used local index only (no fallback triggered)")
            
            return True, sources
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"   {response.text}")
            return False, []
            
    except requests.exceptions.Timeout:
        print(f"⏱️ Query timed out")
        return False, []
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False, []

# Test scenarios
print_separator("SEARCH FUNCTIONALITY VERIFICATION TEST")
print(f"Timestamp: {datetime.now()}")
print(f"Testing with threshold: 0.90 (max_score must be >= 0.90 to avoid fallback)")

test_scenarios = [
    {
        "query": "Who is the CEO of HCL?",
        "name": "LOCAL DOCUMENT TEST (HCL.md)",
        "expected": "Should find in HCL.md with high score (>= 0.90), no fallback"
    },
    {
        "query": "What is Python programming language?",
        "name": "LOCAL DOCUMENT TEST (Python concepts)",
        "expected": "Should find in local docs, possibly trigger fallback if score < 0.90"
    },
    {
        "query": "machine learning best practices",
        "name": "ACADEMIC QUERY TEST",
        "expected": "If score < 0.90, should trigger arXiv search (academic keywords)"
    },
    {
        "query": "latest news about artificial intelligence",
        "name": "GENERAL QUERY TEST",
        "expected": "If score < 0.90, should trigger web scraping (non-academic)"
    },
    {
        "query": "deep learning neural networks",
        "name": "ACADEMIC FALLBACK TEST",
        "expected": "Likely to trigger arXiv (academic query + potentially low local match)"
    }
]

results_summary = []

for idx, scenario in enumerate(test_scenarios, 1):
    print_separator(f"TEST {idx}/{len(test_scenarios)}: {scenario['name']}")
    print(f"Expected: {scenario['expected']}\n")
    
    success, sources = test_query(scenario['query'], scenario['name'])
    
    results_summary.append({
        "test": scenario['name'],
        "query": scenario['query'],
        "success": success,
        "sources_count": len(sources)
    })
    
    input("\nPress Enter to continue to next test...")

# Final summary
print_separator("TEST SUMMARY")
for idx, result in enumerate(results_summary, 1):
    status = "✅ PASS" if result['success'] else "❌ FAIL"
    print(f"{idx}. {status} - {result['test']}")
    print(f"   Query: {result['query']}")
    print(f"   Sources found: {result['sources_count']}")
    print()

print("="*80)
print("\n🎯 Key Observations to Verify:")
print("1. Queries with high local matches (>= 0.90) should NOT trigger fallback")
print("2. Academic queries with low scores should trigger arXiv search")
print("3. General queries with low scores should trigger web scraping")
print("4. Source tags should correctly identify: docs, web:realtime, arxiv:auto, etc.")
print("\n✅ Testing complete! Review the results above.")
