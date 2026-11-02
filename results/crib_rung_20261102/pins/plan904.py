"""Deterministic openings-only fallback plan, without inherited passage edges."""
from common904 import *
def run():
 parent=list(range(1027))
 def root(a):
  while a!=parent[a]:a=parent[a]
  return a
 for i,j,f in TREE:
  for t in range(f):
   a,b=root(OFF[i]+t),root(OFF[j]+t);parent[max(a,b)]=min(a,b)
 d={}
 for x in range(1027):d.setdefault(root(x),[]).append(x)
 groups=list(d.values());ids=[0]*1027
 for i,g in enumerate(groups):
  for q in g:ids[q]=i
 plan=dict(ids=ids,groups=groups,neq=sorted({tuple(sorted((ids[OFF[i]+f],ids[OFF[j]+f]))) for i,j,f in TREE}),clauses=[],sites=[],edges=[],framing='openings only, no passage constraints')
 if (G/'OPENINGS.json').exists():assert read(G/'OPENINGS.json')==json.loads(canon(plan))
 write(G/'OPENINGS.json',plan)
if __name__=='__main__':run()
