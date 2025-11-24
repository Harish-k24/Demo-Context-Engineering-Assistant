import json, pathlib
class MemoryStore:
 def __init__(s,p='memory.jsonl'): s.p=pathlib.Path(p)
 def append(s,u,m,r): s.p.open('a',encoding='utf-8').write(json.dumps({'user':u,'message':m,'response':r})+'\n')
 def load(s,u,l=5):
  if not s.p.exists(): return []
  rows=[]
  for line in s.p.open('r',encoding='utf-8'):
   try:
    rec=json.loads(line)
    if rec.get('user')==u: rows.append(rec)
   except: pass
  return rows[-l:]
