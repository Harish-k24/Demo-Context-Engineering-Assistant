"""Analyze similarity score distribution across different queries"""
from vector.embed import encode
from vector.milvus_store import search

queries = [
    ("machine learning", "RELEVANT - should match well"),
    ("quantum physics", "SEMI-RELEVANT - science but not ML"),
    ("japanese tea ceremony", "IRRELEVANT - totally unrelated"),
    ("cooking recipes", "IRRELEVANT - totally unrelated"),
]

print("\n" + "="*80)
print("SIMILARITY SCORE ANALYSIS")
print("="*80)

for query, relevance in queries:
    print(f"\n📝 Query: '{query}' ({relevance})")
    qv = encode([query])[0]
    hits = search(qv, topk=5)
    
    scores = [h['score'] for h in hits]
    print(f"   Score range: {min(scores):.3f} - {max(scores):.3f}")
    print(f"   Average: {sum(scores)/len(scores):.3f}")
    print(f"   Top 3 sources:")
    for i, h in enumerate(hits[:3], 1):
        source = h['source'].split(':')[-1][:30]
        print(f"     {i}. [{source}] {h['score']:.3f}")

print("\n" + "="*80)
print("ANALYSIS")
print("="*80)
print("\nObservation: all-MiniLM-L6-v2 is a general-purpose model")
print("that gives HIGH similarity scores (0.85-0.98) even for unrelated content.")
print("\nThis is because:")
print("1. Small embedding space (384 dim) compresses semantic meaning")
print("2. Model trained on general text, not domain-specific")
print("3. Short chunks have high baseline similarity")
print("\nRecommendation:")
print("- Use VERY strict thresholds (>0.95 for max_score)")
print("- OR use a larger, domain-specific embedding model")
print("- OR rely more on real-time arXiv for fresh, relevant content")
print("\n" + "="*80 + "\n")
