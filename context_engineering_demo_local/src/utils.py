import re

def simple_chunk(t, m=400):
 s=re.split(r'(?<=[.!?])\s+', t.strip()); o=[]; b=[]; c=0
 for x in s:
  if c+len(x)>m and b:
   o.append(' '.join(b)); b=[x]; c=len(x)
  else:
   b.append(x); c+=len(x)+1
 if b: o.append(' '.join(b))
 return o
