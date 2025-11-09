import json, pathlib
from .utils import simple_chunk
def load_docs(r='data/docs'):
 out=[]
 for p in pathlib.Path(r).glob('*.md'):
  for c in simple_chunk(p.read_text(encoding='utf-8')):
   out.append(f'[DOC:{p.name}] {c}')
 return out
def load_web_stubs(p='data/stubs/web.json'):
 d=json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
 return [f"[WEB:{x['title']}] {x['snippet']} ({x['url']})" for x in d]
def load_arxiv_stubs(p='data/stubs/arxiv.json'):
 d=json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
 return [f"[ARXIV:{x['id']}] {x['title']} — {x['summary']}" for x in d]
