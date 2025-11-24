"""Test with topic NOT in index"""
import httpx
import time

q = 'quantum entanglement physics'
u = f'test_{int(time.time())}'

print(f'\n=== FIRST QUERY: {q} ===')
r1 = httpx.get(f'http://localhost:8000/ask?q={q.replace(" ","%20")}&user={u}&enable_realtime_arxiv=true', timeout=30)
d1 = r1.json()
print(f'Real-time triggered: {"realtime_arxiv" in d1}')
print(f'Sources: {len(d1.get("sources",[]))}')
print('Top 5 sources:')
for s in d1.get('sources',[])[:5]:
    print(f'  {s.get("source")}: {s.get("score"):.3f}')

print(f'\n⏳ Waiting 3 seconds for indexing...')
time.sleep(3)

print(f'\n=== SECOND QUERY (same): {q} ===')
r2 = httpx.get(f'http://localhost:8000/ask?q={q.replace(" ","%20")}&user={u}&enable_realtime_arxiv=true', timeout=30)
d2 = r2.json()
print(f'Real-time triggered: {"realtime_arxiv" in d2}')
print(f'Sources: {len(d2.get("sources",[]))}')
print('Top 5 sources:')
for s in d2.get('sources',[])[:5]:
    print(f'  {s.get("source")}: {s.get("score"):.3f}')

if d1.get('realtime_arxiv') and not d2.get('realtime_arxiv'):
    print('\n✅ SUCCESS! First query triggered real-time, second used indexed data')
elif d1.get('realtime_arxiv') and d2.get('realtime_arxiv'):
    print('\n❌ ISSUE: Both queries triggered real-time arXiv')
else:
    print('\n⚠️ Unexpected behavior')
