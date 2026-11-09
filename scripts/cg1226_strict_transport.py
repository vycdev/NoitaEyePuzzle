"""Public continuing image transport forcing every reduced copy span nonliteral.

At each entrance the public bipartite matching also forbids the same letter's
three context images already assigned to earlier bodies in that copy group.
All physical images remain bijections and state/local clock keep continuing.
The first cell of each two-cell span is thereby nonliteral for every state;
its second-cell matching forbids adjacent repeats. No new unknown key bits.
"""
from cg1226_transport import *
def match(d,previous,target,extra,offset):
 i=d['index'];forbidden=[set()for _ in range(83)]
 for s in range(d['states']):
  for a in range(27):
   physical=previous[source_slot(i,s,a)];ns=advance(i,s,a)
   for letter in range(27):forbidden[physical].add(source_slot(i,ns,letter))
 for a in range(27):
  for prev in extra:
   for q in range(3):
    physical=prev[a+27*q]
    for qq in range(3):forbidden[physical].add(a+27*qq)
 owner=[-1]*83
 def aug(slot,seen):
  for physical in target[slot:]+target[:slot]:
   if physical in seen or slot in forbidden[physical]:continue
   seen.add(physical)
   if owner[physical]<0 or aug(owner[physical],seen):owner[physical]=slot;return True
  return False
 for slot in list(range(83))[offset%83:]+list(range(83))[:offset%83]:
  if not aug(slot,set()):raise ValueError(('STRICT_NO_PERFECT_TRANSPORT',offset,slot))
 out=[0]*83
 for physical,slot in enumerate(owner):out[slot]=physical
 assert sorted(out)==list(range(83))and all(out[slot]!=p for p in range(83)for slot in forbidden[p]);return tuple(out)
@lru_cache(maxsize=16)
def greedy_tables(key):
 d=designs()[13];tables=[];entrance_images={}
 for b in range(9):
  transport=list(range(83));origin=0;body=[]
  for t in range(L[b]):
   if t in [0,28,36]:transport=list(range(83));origin=t
   base=atlas(13,key,t-origin);target=tuple(transport[x]for x in base)
   if t==ENTRANCES[b]:
    group=0 if b<3 else 3;earlier=[entrance_images[c]for c in range(group,b)];target=match(d,body[-1],target,earlier,b)
    for rank,physical in enumerate(base):transport[physical]=target[rank]
    entrance_images[b]=target
   elif b<3 and t==ENTRANCES[b]+1:
    target=match(d,body[-1],target,[],b+9)
    for rank,physical in enumerate(base):transport[physical]=target[rank]
   body.append(target)
  tables.append(tuple(body))
 for group in [range(3),range(3,9)]:
  for b,c in itertools.combinations(group,2):
   for a in range(27):assert set(entrance_images[b][a+27*q]for q in range(3)).isdisjoint(entrance_images[c][a+27*q]for q in range(3))
 return tuple(tables)
def joint_tables(key):
 # A deterministic public-table constructor, never a fit to puzzle text.
 # Joint matching prevents a greedy early body from blocking a later body.
 from ortools.sat.python import cp_model
 m=cp_model.CpModel();d=designs()[13];images=[];second={}
 for b in range(9):
  previous=atlas(13,key,ENTRANCES[b]-1-36);forbidden=[set()for _ in range(83)]
  for state in range(8):
   for a in range(27):
    physical=previous[source_slot(13,state,a)];nxt=advance(13,state,a)
    for letter in range(27):forbidden[physical].add(source_slot(13,nxt,letter))
  vv=[m.new_int_var_from_domain(cp_model.Domain.from_values([p for p in range(83)if slot not in forbidden[p]]),f'i{b}_{slot}')for slot in range(83)];m.add_all_different(vv);images.append(vv)
 for group in [range(3),range(3,9)]:
  for a in range(27):m.add_all_different([images[b][a+27*q]for b in group for q in range(3)])
 pairs=sorted({(source_slot(13,state,a),source_slot(13,advance(13,state,a),letter))for state in range(8)for a in range(27)for letter in range(27)})
 for b in range(3):
  vv=[m.new_int_var(0,82,f'second{b}_{slot}')for slot in range(83)];m.add_all_different(vv);second[b]=vv
  for u,v in pairs:m.add(images[b][u]!=vv[v])
 solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=1226;solver.parameters.max_time_in_seconds=20;status=solver.solve(m)
 if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):raise ValueError(('STRICT_PUBLIC_CONSTRUCTION_'+('UNSAT'if status==cp_model.INFEASIBLE else'UNKNOWN'),key,solver.status_name(status)))
 entry=[[solver.value(v)for v in row]for row in images];later={b:[solver.value(v)for v in row]for b,row in second.items()};tables=[]
 for b in range(9):
  transport=list(range(83));origin=0;body=[]
  for t in range(L[b]):
   if t in [0,28,36]:transport=list(range(83));origin=t
   base=atlas(13,key,t-origin)
   if t==ENTRANCES[b]or(b<3 and t==ENTRANCES[b]+1):
    target=entry[b]if t==ENTRANCES[b]else later[b]
    for rank,physical in enumerate(base):transport[physical]=target[rank]
   body.append(tuple(transport[x]for x in base))
  tables.append(tuple(body))
 for group in [range(3),range(3,9)]:
  for b,c in itertools.combinations(group,2):
   for a in range(27):assert set(entry[b][a+27*q]for q in range(3)).isdisjoint(entry[c][a+27*q]for q in range(3))
 return tuple(tables)
@lru_cache(maxsize=16)
def all_tables(key):
 p=G/'pins'/f'strict_public_key{key:02d}.json'
 if p.exists():
  receipt=R/'STRICT_PUBLIC_TABLES1226.json'
  if receipt.exists():assert pin(p)==next(x['artifact']for x in read(receipt)['tables']if x['key']==key)
  return tuple(tuple(tuple(row)for row in body)for body in read(p)['tables'])
 try:return greedy_tables(key)
 except ValueError:return joint_tables(key)
def atlas_for(d,key,b,t):return all_tables(key)[b][t]
def emit(d,key,b,t,s,a):return atlas_for(d,key,b,t)[source_slot(13,s,a)]
def encode(d,key,sigma,pt):
 out=[]
 for b,row in enumerate(pt):
  state=0;rr=[]
  for t,a in enumerate(row):
   if t in [0,28,36]:state=0
   rr.append(sigma[emit(d,key,b,t,state,a)]);state=advance(13,state,a)
  out.append(rr)
 return out
def replay(d,key,sigma,pt):return encode(d,key,sigma,pt)

def strict_spans(ct):
 if list(map(len,ct))!=L:return True
 skeleton=read(G/'pins/SKELETON1221.json')
 for group,bodies,starts in [('0',list(range(3)),[54,57,60]),('3',list(range(3,9)),[50,52,54,56,58,60])]:
  for lo,hi in skeleton['spans'][group]:
   for i,j in itertools.combinations(range(len(bodies)),2):
    if ct[bodies[i]][starts[i]+lo:starts[i]+hi]==ct[bodies[j]][starts[j]+lo:starts[j]+hi]:return False
 return True
