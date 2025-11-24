import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
class HybridRetriever:
 def __init__(s,docs):
  s.docs=docs
  s.v=TfidfVectorizer(ngram_range=(1,2),min_df=1,max_df=0.95)
  s.X=s.v.fit_transform(docs)
 def _kw(s,q):
  w=[x for x in q.lower().split() if x.isalpha()]; sc=np.zeros(len(s.docs))
  for i,d in enumerate(s.docs):
   S=d.lower(); sc[i]=sum(S.count(x) for x in w)
  if sc.max()>0: sc/=sc.max()
  return sc
 def _vec(s,q):
  qv=s.v.transform([q]); sim=cosine_similarity(qv,s.X).ravel()
  if sim.max()>0: sim/=sim.max()
  return sim
 def search(s,q,k=8,alpha=0.4):
  sc=alpha*s._kw(q)+(1-alpha)*s._vec(q)
  idx=np.argsort(-sc)[:k]
  return [{'text':s.docs[i],'score':float(sc[i])} for i in idx if sc[i]>0]
