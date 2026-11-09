"""Complete supported closure QA for the frozen autonomous replay-cache law.

For an equal word prefix W, D_b W (D_a W)^-1 = D_b D_a^-1.
Thus every supported edge map acts identically at every aligned cell.  Lift
each partial glyph map to all those cells and close its equalities.  A row
cannot identify two glyphs because its inverse entrance chart is bijective.
This checks arbitrary supported closed walks, including parallel windows;
it does not assert a contradiction for arbitrary isomorph-producing models.
"""
from m109_1222_common import *
from collections import deque

def audit(clauses, maps, lengths):
 offsets=[0]
 for n in lengths:offsets.append(offsets[-1]+n)
 n=offsets[-1]*83;parent=list(range(n));size=[1]*n;edges=[]
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(a,b):
  a,b=find(a),find(b)
  if a==b:return
  if size[a]<size[b]:a,b=b,a
  parent[b]=a;size[a]+=size[b]
 for c,m in zip(clauses,maps):
  for t in range(c['length']):
   a=offsets[c['i']]+c['start']+t;b=offsets[c['j']]+c['other_start']+t
   for g,h in sorted(m.items()):
    x=a*83+int(g);y=b*83+int(h);join(x,y)
    edges.append((x,y,c['clause'],t))
 bad=None
 for a in range(offsets[-1]):
  seen={}
  for g in range(83):
   r=find(a*83+g)
   if r in seen:bad=(a*83+seen[r],a*83+g);break
   seen[r]=g
  if bad:break
 def cell(x):
  a,g=divmod(x,83);b=next(b for b in range(len(lengths))if offsets[b]<=a<offsets[b+1]);return [b,a-offsets[b],g]
 result=dict(status='REJECTS'if bad else'SURVIVES',lifted_equalities=len(edges),row_cells=offsets[-1],glyphs=83)
 if bad:
  adj={}
  for x,y,c,t in edges:adj.setdefault(x,[]).append((y,c,t));adj.setdefault(y,[]).append((x,c,t))
  q=deque([bad[0]]);prev={bad[0]:None}
  while q and bad[1]not in prev:
   x=q.popleft()
   for y,c,t in adj.get(x,[]):
    if y not in prev:prev[y]=(x,c,t);q.append(y)
  path=[];v=bad[1]
  while prev[v]is not None:
   u,c,t=prev[v];path.append(dict(source=cell(u),target=cell(v),clause=c,offset=t));v=u
  result['death']=dict(shape='CLOSURE_ROW_BIJECTION_COLLISION',first_cell=cell(bad[0]),second_cell=cell(bad[1]),supported_closed_walk=list(reversed(path)))
 return result

def main():
 clock('closure_QA_start');disk('closure_QA_start')
 frozen=read(R/'CLOSURE_QA_FREEZE1222.json');assert pin(Path(__file__))==frozen['script'];pushed('CLOSURE_QA_FREEZE1222')
 from m109_1222_cache_v3_models import design,core_source,draw,encode,core_copies,L
 target=read(R/'ISOTARGET_RESULT1222.json');clauses=target['kept'];d=design(0)
 def maps(ct):
  mm=[]
  for c in clauses:
   a=ct[c['i']][c['start']:c['end']];b=ct[c['j']][c['other_start']:c['other_end']];m=dict(zip(a,b));assert len(m)==len(set(b))and all(m[x]==y for x,y in zip(a,b));mm.append(m)
  return mm
 positive=[]
 for i in range(200):
  if i%20==0:clock('closure_QA_positive');disk('closure_QA_positive')
  pt,_=core_source(('EN','FI')[i%2],1254100000+i,'panel',i//2);k,sigma=draw(1254110000+i,d);ct=encode(d,k,sigma,pt);r=audit(clauses,maps(ct),L);assert r['status']=='SURVIVES';positive.append(r['status'])
 eye=audit(clauses,[{int(g):h for g,h in m['mapping'].items()}for m in target['maps']],L)
 parents=[audit(clauses,maps(read(G/f'inputs/parent{i}.json')['ct']),L)for i in range(8)]
 dump('CLOSURE_QA1222',dict(utc=utc(),scope='Exact necessary closure condition for autonomous right-action replay cache only. Reuses frozen Stage2 maps; no new source windows or recovery fit.',positive_replays=len(positive),known_legal_UNSAT=0,Eye=eye,parents=parents,EYE_CONTRAST1222=eye['status']=='SURVIVES'and sum(x['status']=='REJECTS'for x in parents)>=6,supersedes='Weak necessary S83 cache roots in TAIL_ROOT1222_300; original receipts remain preserved.',no_gate_or_actual_decode=True))
 checkpoint('closeout complete supported closure QA')
if __name__=='__main__':main()
