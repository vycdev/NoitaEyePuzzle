"""Zero-bit continuous-image entrance transports of the six 1216 hosts.

Finite source state and atlas clock never reset at a copy entrance. A public
body rotation transports the current image. At the second cell of a two-cell
S2c passage, a literal bipartite matching transports that ongoing image to
forbid adjacent equal cards for every legal source/state transition. The
resulting transport continues on all subsequent clocks. This is an entrance
law extension of a fixed original atlas, not a fitted naming or new source law.
"""
from cw1237_transport_models import *
ENTRANCES=[86,89,92,50,52,54,56,58,60]
def source_slot(i,s,a):return 3*a+context(i,s) if i%2==0 else a+27*context(i,s)
def no_double_transport(d,previous,target,order_offset):
 # For each physical card, forbid all next slots reachable after emitting it.
 forbidden=[set()for _ in range(83)];i=d['index']
 for state in range(d['states']):
  for a in range(27):
   physical=previous[source_slot(i,state,a)];nxt=advance(i,state,a)
   for letter in range(27):forbidden[physical].add(source_slot(i,nxt,letter))
 owner=[-1]*83;rank={v:j for j,v in enumerate(target)}
 def aug(slot,seen):
  # Target card first; remaining choices follow the fixed rotated target.
  choices=target[slot:]+target[:slot]
  for physical in choices:
   if physical in seen or slot in forbidden[physical]:continue
   seen.add(physical)
   if owner[physical]<0 or aug(owner[physical],seen):owner[physical]=slot;return True
  return False
 slots=list(range(83));slots=slots[order_offset%83:]+slots[:order_offset%83]
 for slot in slots:
  if not aug(slot,set()):return None,dict(status='NO_PERFECT_TRANSPORT',first_unmatched_slot=slot,forbidden_sizes=[len(x)for x in forbidden])
 out=[None]*83
 for physical,slot in enumerate(owner):out[slot]=physical
 assert sorted(out)==list(range(83))
 assert all(source_slot(i,advance(i,s,a),b) not in forbidden[previous[source_slot(i,s,a)]] or out[source_slot(i,advance(i,s,a),b)]!=previous[source_slot(i,s,a)] for s in range(d['states'])for a in range(27)for b in range(27))
 assert all(out[slot]!=physical for physical in range(83)for slot in forbidden[physical])
 return tuple(out),dict(status='PERFECT_TRANSPORT',changed_target_slots=sum(x!=y for x,y in zip(out,target)))
@lru_cache(maxsize=6000)
def body_atlases(index,key,b,round_number):
 d=designs()[index];transport=list(range(83));tables=[];origin=0;receipts=[]
 for t in range(L[b]):
  if t in [0,28,36]:origin=t;transport=list(range(83))
  base=atlas(index,key,t-origin)
  if t==ENTRANCES[b]:
   delta=(round_number*(b+1))%83;transport=[(x+delta)%83 for x in transport]
  target=tuple(transport[x]for x in base)
  if b<3 and t==ENTRANCES[b]+1:
   repaired,receipt=no_double_transport(d,tables[-1],target,round_number+b);receipts.append(receipt)
   if repaired is None:raise ValueError(('NO_PERFECT_TRANSPORT',index,key,b,round_number,receipt))
   for rank,physical in enumerate(base):transport[physical]=repaired[rank]
   target=repaired
  tables.append(target)
 return tuple(tables),tuple(receipts)
def atlas_for(d,key,b,t):return body_atlases(d['index'],key,b,d['transport_round'])[0][t]
def emit(d,key,b,t,s,a):return atlas_for(d,key,b,t)[source_slot(d['index'],s,a)]
def encode(d,key,sigma,pt):
 assert sorted(sigma)==list(range(83));out=[]
 for b,row in enumerate(pt):
  s=0;rr=[]
  for t,a in enumerate(row):
   if t in [0,28,36]:s=0
   rr.append(sigma[emit(d,key,b,t,s,a)]);s=advance(d['index'],s,a)
  out.append(rr)
 return out
def replay(d,key,sigma,pt):
 # Literal replay of already fixed public tables, no CP state channel involved.
 result=[]
 for b,row in enumerate(pt):
  state=0;values=[]
  for t,letter in enumerate(row):
   if t==0 or t==28 or t==36:state=0
   deck=atlas_for(d,key,b,t);q=context(d['index'],state);rank=3*letter+q if d['index']%2==0 else letter+27*q;values.append(sigma[deck[rank]]);state=advance(d['index'],state,letter)
  result.append(values)
 return result
