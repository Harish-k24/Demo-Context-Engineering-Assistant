def filter_context(items,m=6):
 seen=set(); out=[]
 for it in sorted(items, key=lambda x:-x.get('score',0.0)):
  tag=it['text'].split(']')[0] if ']' in it['text'] else it['text'][:20]
  if tag not in seen:
   out.append(it); seen.add(tag)
  if len(out)>=m: break
 return out
def synthesize_answer(q,ctx):
 bullets='\n'.join([f"- {c['text'][:220]}" for c in ctx])
 return f"Answer (draft):\nQuery: {q}\n\nKey contextual evidence:\n{bullets}\n\nSynthesis:\nCombine docs, memory, web, arXiv; prioritize retrieval quality (chunking + embeddings)."
