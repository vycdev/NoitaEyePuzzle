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
def all_tables(key):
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
