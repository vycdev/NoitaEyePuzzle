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
 # Exact public construction by factoring a regular bipartite multigraph.
 # Source parity gives each previous card exactly one allowed next context.
 # Its three context banks each contain27cards. Edge colors are letters;
 # all27colors occur once per bank and at most once per physical card.
 d=designs()[13];entry={}
 for group in [list(range(3)),list(range(3,9))]:
  n=83;adj=[collections.Counter()for _ in range(n)];unused={}
  for j,b in enumerate(group):
   previous=atlas(13,key,ENTRANCES[b]-1-36);unused[b]=previous[81:]
   for q in range(3):
    for a in range(27):
     forbidden={context(13,advance(13,state,a))for state in range(8)if context(13,state)==q};allowed=set(range(3))-forbidden;assert len(allowed)==1
     bank=next(iter(allowed));adj[previous[a+27*q]][3*j+bank]+=1
  real=3*len(group)
  assert all(sum(row.get(bank,0)for row in adj)==27 for bank in range(real))
  # Dummy right vertices complete an83x83 27-regular multigraph. Parallel
  # dummy edges are harmless. A regular bipartite graph has a perfect
  # matching by edge counting/Hall; removing it preserves regularity.
  dummy=real;capacity=27
  for physical in range(83):
   deficit=27-sum(adj[physical].values())
   while deficit:
    count=min(deficit,capacity);adj[physical][dummy]+=count;deficit-=count;capacity-=count
    if capacity==0:dummy+=1;capacity=27
  assert dummy==83
  for b in group:entry[b]=[None]*83;entry[b][81:]=unused[b]
  for letter in range(27):
   owner=[-1]*83;order=list(range(83));shift=(key+letter)%83;order=order[shift:]+order[:shift]
   def augment(physical,seen):
    for bank in sorted(adj[physical]):
     if not adj[physical][bank]or bank in seen:continue
     seen.add(bank)
     if owner[bank]<0 or augment(owner[bank],seen):owner[bank]=physical;return True
    return False
   for physical in order:assert augment(physical,set()),('REGULAR_MATCHING_BUG',key,letter)
   for bank,physical in enumerate(owner):
    adj[physical][bank]-=1
    if bank<real:entry[group[bank//3]][letter+27*(bank%3)]=physical
  assert all(not sum(row.values())for row in adj)
 tables=[]
 for b in range(9):
  transport=list(range(83));origin=0;body=[]
  for t in range(L[b]):
   if t in [0,28,36]:transport=list(range(83));origin=t
   base=atlas(13,key,t-origin)
   if t==ENTRANCES[b]or(b<3 and t==ENTRANCES[b]+1):
    target=entry[b]if t==ENTRANCES[b]else match(d,body[-1],tuple(transport[x]for x in base),[],b+9)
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

def build_public():
 public=[]
 for key in range(16):
  clock('strict_public:'+str(key));disk('strict_public');tables=all_tables(key);path=G/'pins'/f'strict_public_key{key:02d}.json';write(path,dict(key=key,tables=tables));public.append(dict(key=key,artifact=pin(path)))
 dump('STRICT_PUBLIC_TABLES1226',dict(utc=utc(),tables=public,public_only=True,no_plants_or_Eye_used=True))
if __name__=='__main__':build_public()
