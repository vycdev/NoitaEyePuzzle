"""Exact glyph-naming census for public-clock Noita puzzle recipes.

There is one position variable per observed glyph. Every occurrence supplies
one unary set of occupied physical sites; the only other condition is that
positions differ. A matching search therefore exhausts the legal plaintext
classes. Unused positions never affect text and are completed in sorted order.
"""
from m87_1091_models import *
CAP=120
LIMIT=65536

def census(m,ct,cap=CAP,limit=LIMIT,supplied=None):
 tick=time.monotonic();n=m['n'];observed=sorted(set(sum(ct,[])));domains={y:set(range(n)) for y in observed};occ={}
 for b,row in enumerate(ct):
  for t,y in enumerate(row):
   xs=sites(m,b,t);domains[y].intersection_update(xs);occ[(b,t)]={x:a for a,x in enumerate(xs)}
 if supplied is not None:
  pos={y:x for x,y in enumerate(supplied)}
  for y in domains:domains[y].intersection_update([pos[y]])
 initial={str(y):sorted(v) for y,v in domains.items()};solutions=[];seen=set();nodes=0;matchchecks=0;timed=False;overflow=False
 def expired():return time.monotonic()-tick>=cap
 def hall(ds):
  nonlocal matchchecks
  matchchecks+=1;owner={}
  def augment(y,visited):
   for x in sorted(ds[y]):
    if x in visited:continue
    visited.add(x)
    if x not in owner or augment(owner[x],visited):owner[x]=y;return True
   return False
  return all(augment(y,set()) for y in sorted(ds,key=lambda y:(len(ds[y]),y)))
 def propagate(ds):
  while True:
   if any(not v for v in ds.values()):return None
   singles={next(iter(v)) for v in ds.values() if len(v)==1}
   if len(singles)!=sum(len(v)==1 for v in ds.values()):return None
   changed=False
   for y,v in ds.items():
    if len(v)>1:
     nv=v-singles
     if nv!=v:ds[y]=nv;changed=True
   if not changed:return ds if hall(ds) else None
 def search(ds):
  nonlocal nodes,timed,overflow
  if timed or overflow:return
  if expired():timed=True;return
  nodes+=1;ds=propagate({y:set(v) for y,v in ds.items()})
  if ds is None:return
  todo=[y for y in ds if len(ds[y])>1]
  if not todo:
   pos={y:next(iter(v)) for y,v in ds.items()};pt=[[occ[(b,t)][pos[y]] for t,y in enumerate(row)] for b,row in enumerate(ct)];key=tuple(map(tuple,pt))
   if key in seen:return
   if len(solutions)>=limit:overflow=True;return
   seen.add(key);naming=[None]*n
   for y,x in pos.items():naming[x]=y
   rest=iter(sorted(set(range(n))-set(observed)))
   for x in range(n):
    if naming[x] is None:naming[x]=next(rest)
   assert encode(m,pt,naming)==ct
   solutions.append(dict(text=pt,naming=naming));return
  y=min(todo,key=lambda y:(len(ds[y]),y))
  for x in sorted(ds[y]):
   child=ds.copy();child[y]={x};search(child)
   if timed or overflow:return
 search(domains)
 status='UNRESOLVED_TIME' if timed else 'UNRESOLVED_STORAGE' if overflow else 'COMPLETE'
 return dict(status=status,witnesses=solutions,classes=len(solutions),nodes=nodes,hall_checks=matchchecks,initial_domains=initial,seconds=time.monotonic()-tick,free_naming=True,unused_completions_quotiented=True)

def solve(m,ct,label,cap=CAP,limit=LIMIT,supplied=None):
 clock('call_before',label=label,recipe=m['name'],cap_seconds=cap)
 ip=G/f'inputs/{label}.json';op=G/f'outputs/{label}.json'
 write(ip,dict(recipe=m,ciphertext=ct,supplied_naming=supplied))
 obj=census(m,ct,cap,limit,supplied);write(op,obj)
 call=dict(label=label,recipe=m['name'],status=obj['status'],classes=obj['classes'],nodes=obj['nodes'],hall_checks=obj['hall_checks'],seconds=obj['seconds'],cap_seconds=cap,class_cap=limit,input=pin(ip),output=pin(op))
 with (G/'calls1091.jsonl').open('a') as f:f.write(canon(call)+'\n')
 print('CALL',label,obj['status'],obj['classes'],round(obj['seconds'],6),flush=True)
 return obj,call

def select(obj):
 if obj['status']!='COMPLETE' or not obj['witnesses']:return None
 return min(obj['witnesses'],key=lambda w:(w['text'],w['naming']))
