"""Prepilot construction repair: repeat the three delayed source-context letters."""
from common916 import *
from geometry916 import isomorphs

def context_plan(F):
 parent=list(range(1027))
 def root(q):
  while parent[q]!=q:parent[q]=parent[parent[q]];q=parent[q]
  return q
 def union(a,b):
  a,b=root(a),root(b);parent[max(a,b)]=min(a,b)
 for g in F['groups']:
  for q in g[1:]:union(g[0],q)
 for h in F['passages']:
  for j in [1,2,3]:union(OFF[h['i']]+h['start']-j,OFF[h['j']]+h['other_start']-j)
 groups=collections.defaultdict(list)
 for q in range(1027):groups[root(q)].append(q)
 return list(groups.values())
def project(base,F):
 flat=sum(base,[]);out=flat[:]
 for g in context_plan(F):
  for q in g:out[q]=flat[g[0]]
 return [out[o:o+n] for o,n in zip(OFF,L)]
if __name__=='__main__':
 clock('stage2_context_construction_before');tic=time.monotonic();F=read(D/'FORM.json');rows=[]
 for i in range(2):
  src=read(G/'answers'/('r0_'+str(i)+'.json'))['source'];pt=project(src['base'],F);assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in TREE);hist=collections.Counter();found=[]
  for j in range(512):
   k=KEY.build_key(916220000000+i*10000+j);cs=[ENC.encode(k,b) for b in pt];z=sum(isomorphs(cs,F));hist[z]+=1
   if z==18:found.append(j)
  rows.append(dict(id='r0_'+str(i),keys=512,histogram=dict(hist),full18=len(found),first_full=found[0] if found else None))
 charge('context_source_construction_1024keys',time.monotonic()-tic);write(D/'CONTEXT_BUILD.json',dict(rows=rows,source_groups=len(context_plan(F))));clock('stage2_context_construction_complete',rows=rows)
