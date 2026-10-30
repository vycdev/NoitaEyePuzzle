import itertools, json, time, hashlib, os, sys
from collections import Counter, defaultdict, deque
from pathlib import Path
P=Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
K=(-5,1,2,8); N=3

def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f: f.write(json.dumps({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def arrows(m): return [(i,x,y) for i,a in enumerate(m) for x,y in a]
def comps(m):
 # Separate role graph; original arrows are the only increments.
 adj=defaultdict(list)
 for i,x,y in arrows(m):
  a=('s',x); b=('o',y); adj[a].append((b,K[i],(i,x,y))); adj[b].append((a,-K[i],(i,x,y)))
 out=[]; seen=set()
 for v in sorted(adj):
  if v in seen: continue
  pot={v:0}; q=[v]; seen.add(v); es=[]
  for u in q:
   for w,delta,e in adj[u]:
    es.append((u,w,delta,e))
    if w not in pot: pot[w]=pot[u]+delta; seen.add(w); q.append(w)
  out.append((pot,es))
 return out
def spec_component(c,n):
 pot,es=c; vs=list(pot); good=[]
 for d in range(1,n+1):
  if any((pot[u]+z-pot[v])%d for u,v,z,e in es): continue
  if any(pot[a]%d==pot[b]%d for j,a in enumerate(vs) for b in vs[j+1:] if a[0]==b[0]): continue
  good.append(d)
 return tuple(good)
def spectrum(m,n): return tuple(spec_component(c,n) for c in comps(m))
def literal(c,d):
 pot,es=c; vs=list(pot); root=vs[0]
 for coords in itertools.product(range(d),repeat=len(vs)-1):
  p={root:0}; p.update(zip(vs[1:],coords))
  if any((p[u]+z-p[v])%d for u,v,z,e in es): continue
  if any(p[a]==p[b] for j,a in enumerate(vs) for b in vs[j+1:] if a[0]==b[0]): continue
  return True
 return False
def maps3():
 r=[]
 for n in range(4):
  for xs in itertools.combinations(range(3),n):
   for ys in itertools.permutations(range(3),n): r.append(tuple(zip(xs,ys)))
 return sorted(r)
def power(g,x,k):
 if k<0:
  inv=[0]*len(g)
  for a,b in enumerate(g): inv[b]=a
  return power(inv,x,-k)
 for _ in range(k): x=g[x]
 return x
def truth(maps,cycle=False):
 idx={m:i for i,m in enumerate(maps)}; S=set()
 for h in itertools.permutations(range(3)):
  for g in itertools.permutations(range(3)):
   if cycle and not (power(g,0,1)!=0 and power(g,0,2)!=0): continue
   restrictions=[]
   for k in K:
    full=[h[power(g,x,k)] for x in range(3)]
    restrictions.append([idx[tuple((x,full[x]) for x in range(3) if mask>>x&1)] for mask in range(8)])
   S.update(itertools.product(*restrictions))
 return S
def controls():
 global K

 maps=maps3(); assert len(maps)==34
 strict=tuple(tuple(enumerate(a)) for a in ((0,1,2),(0,2,1),(0,1,2),(0,2,1)))
 assert any(not s for s in spectrum(strict,3))
 # All partial restrictions of all legal h,g pairs include noncommuting and shared cycles.
 pos=0; noncomm=0
 for h in itertools.permutations(range(3)):
  for g in itertools.permutations(range(3)):
   noncomm+=any(h[g[x]]!=g[h[x]] for x in range(3))
   full=tuple(tuple((x,h[power(g,x,k)]) for x in range(3)) for k in K)
   for mask in (0,1,3,7):
    m=tuple(tuple(a for a in row if mask>>a[0]&1) for row in full)
    cs=comps(m)
    for c in cs:
     assert spec_component(c,3)==tuple(d for d in range(1,4) if literal(c,d))
    assert all(spec_component(c,3) for c in cs); pos+=1
 assert noncomm
 # repeated and zero offsets, loops, independent site/output roles
 old=K; K=(0,0,1,-1)
 for m in [( ((0,0),), ((0,0),), (), () ), (((0,0),),((1,0),),(),()), (((0,0),),(),((0,1),),())]:
  for c in comps(m): assert spec_component(c,3)==tuple(d for d in range(1,4) if literal(c,d))
 K=old
 return {'positive_restrictions':pos,'noncommuting_pairs':noncomm,'strict_rejected':True,'traps':'pass'}
def run(limit, offset=0, rebuild=False):
 maps=maps3(); gen=truth(maps); cyc=truth(maps,True); counts=Counter(); started=time.monotonic(); cache={}
 for ids in itertools.islice(itertools.product(range(34),repeat=4),offset,offset+limit):
  m=tuple(maps[i] for i in ids); cs=comps(m); ss=[]
  for c in cs:
   # literal coordinate oracle via exhaustive choices of site/output coordinates, independent of closure
   sig=(tuple(sorted(c[0])),tuple(sorted((u,v,z) for u,v,z,e in c[1])))
   if sig not in cache:
    s=spec_component(c,3); oracle=tuple(d for d in range(1,4) if literal(c,d)); assert s==oracle; cache[sig]=s
   ss.append(cache[sig])
  general=all(ss); single=all(3 in s for s in ss)
  gt=ids in gen; ct=ids in cyc
  counts['tuples']+=1; counts['components']+=len(cs); counts['general_feasible']+=gt; counts['single_feasible']+=ct
  counts['general_false_rejections']+=gt and not general; counts['single_false_rejections']+=ct and not single
  counts['general_impossible_survive']+=not gt and general; counts['single_impossible_survive']+=not ct and single
  counts['general_rejected']+=not general; counts['single_rejected']+=not single
  assert not (gt and not general or ct and not single)
 return {'counts':dict(counts),'seconds':time.monotonic()-started,'oracle_component_patterns':len(cache),'general_truth_size':len(gen),'single_truth_size':len(cyc)}
if __name__=='__main__':
 clock(sys.argv[1]+'_start')
 if sys.argv[1]=='controls': dump(P/'CONTROLS.json',controls())
 if sys.argv[1]=='pilot': dump(P/'PILOT.json',run(4096))
 if sys.argv[1]=='census': dump(P/'CENSUS.json',run(34**4))
 if sys.argv[1]=='rebuild': dump(G/'REBUILD_CENSUS.json',run(34**4))
 clock(sys.argv[1]+'_end')
