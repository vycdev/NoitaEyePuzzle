import itertools, math, json, hashlib, os, time, sys
from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/protected_block_null_horizon_quotient_study_20261030/PROTOCOL.json')
def stamp(stage):
 with (ROOT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def fmt(x): return str(x) if isinstance(x,F) else x
def jsonwrite(path,x): path.write_text(json.dumps(x,sort_keys=True,indent=2,default=fmt)+'\n')
def hashfile(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def windows(s):
 B=[set() for _ in s['S']]
 for h in s['H']:
  for k in range(h['length']): B[h['i']].add(h['start']+k); B[h['j']].add(h['other_start']+k)
 U=sorted({row[t] for row,b in zip(s['S'],B) for t in b})
 M=sorted({row[t] for i,(row,b) in enumerate(zip(s['S'],B)) for t in b if t<=s['OPEN'][i]})
 return B,U,M
def bases(s,p,B):
 out=[]
 for i,row in enumerate(s['S']):
  out.append(tuple(row[t] if t<=s['OPEN'][i] else p[v] if t in B[i] else None for t,v in enumerate(row)))
 return out
def feasible(s,p,B,M):
 if any(p[m]!=m for m in M): return False
 for row,base in zip(s['S'],bases(s,p,B)):
  hist=Counter(row); known=Counter(x for x in base if x is not None)
  if any(n>hist[v] for v,n in known.items()): return False
  if any(a is not None and a==b for a,b in zip(base,base[1:])): return False
 return True
def fills(s,p,B):
 out=[]
 for row,base in zip(s['S'],bases(s,p,B)):
  hist=Counter(row); hist.subtract(x for x in base if x is not None)
  residual=tuple(v for v in sorted(hist) for _ in range(hist[v]))
  words=sorted(set(itertools.permutations(residual)))
  valid=[]
  for w in words:
   it=iter(w); x=tuple(next(it) if a is None else a for a in base)
   if all(a!=b for a,b in zip(x,x[1:])): valid.append(x)
  out.append((len(words),valid))
 return out
def trans_full(p,valid,N,M):
 d=Counter()
 for a in range(N):
  for b in range(N):
   x=list(p)
   if a not in M and b not in M: x[a],x[b]=x[b],x[a]
   x=tuple(x)
   d[x if x in valid else p]+=1
 return d
def quotient_trans(q,U,M,N,qs):
 # Count proposals by tracked domain pair and by unused image, no permutation completion.
 d=Counter(); free=[i for i,a in enumerate(U) if a not in M]; unused=set(range(N))-set(q)
 for i,j in itertools.combinations(free,2):
  x=list(q); x[i],x[j]=x[j],x[i]; x=tuple(x)
  if x in qs: d[x]+=2
 for i in free:
  for z in unused:
   x=list(q); x[i]=z; x=tuple(x)
   if x in qs: d[x]+=2
 d[q]=N*N-sum(d.values())
 return d
def propagate(mu,edges,N):
 nxt=defaultdict(F)
 for p,v in mu.items():
  for x,n in edges[p].items(): nxt[x]+=v*F(n,N*N)
 return dict(nxt)
def tv(a,b): return sum(abs(a.get(k,F())-b.get(k,F())) for k in set(a)|set(b))/2
def laws(mu,completion,C):
 ann=defaultdict(F); packets=defaultdict(F); mass=F()
 for p,pr in mu.items():
  bodies=completion[p]; counts=[len(v) for _,v in bodies]
  A=math.prod((1-(1-F(c,d))**C for (d,_),c in zip(bodies,counts)),start=F(1))
  # Independent sequential first-success recursion, with early cap failure.
  reach=F(1)
  for d,words in bodies:
   hit=F(len(words),d); failed=F(1); success=F()
   for attempt in range(C): success+=failed*hit; failed*=1-hit
   reach*=success
  assert reach==A
  mass+=pr*A
  if not A: continue
  M=math.prod(counts)
  for packet in itertools.product(*(v for _,v in bodies)):
   w=pr*A/M; ann[(p,packet)]+=w; packets[packet]+=w
 if mass:
  ann={k:v/mass for k,v in ann.items()}; packets={k:v/mass for k,v in packets.items()}
 assert sum(ann.values())==(1 if mass else 0) and sum(packets.values())==(1 if mass else 0)
 return mass,ann,packets
def comp(edges):
 remaining=set(edges); cs=[]
 while remaining:
  stack=[min(remaining)]; found=set(stack)
  while stack:
   p=stack.pop()
   for q,n in edges[p].items():
    if n and q not in found: found.add(q); stack.append(q)
  remaining-=found; cs.append(sorted(found))
 return sorted(cs,key=lambda x:x[0])
def encode_dist(d): return sorted([[repr(k),str(v)] for k,v in d.items()])
def run(s, detailed=True):
 N=s['N']; B,U,M=windows(s); ident=tuple(range(N)); states=[p for p in itertools.permutations(range(N)) if feasible(s,p,B,M)]; valid=set(states); assert ident in valid
 key=lambda p: tuple(p[i] for i in U)
 fibers=defaultdict(list)
 for p in states: fibers[key(p)].append(p)
 assert all(len(v)==math.factorial(N-len(U)) for v in fibers.values())
 edges={p:trans_full(p,valid,N,set(M)) for p in states}; qe={q:quotient_trans(q,U,set(M),N,set(fibers)) for q in fibers}
 for p in states:
  agg=Counter()
  for x,n in edges[p].items(): agg[key(x)]+=n
  assert agg==qe[key(p)] and sum(edges[p].values())==N*N
  for x,n in edges[p].items(): assert edges[x][p]==n
 comps=comp(edges); qc=comp(qe)
 assert sorted(len(x) for x in comps)==sorted(len(x)*math.factorial(N-len(U)) for x in qc)
 for c in comps: assert set(key(p) for p in c)==next(set(v) for v in qc if key(c[0]) in v)
 completion={p:fills(s,p,B) for p in states}; c0=next(c for c in comps if ident in c)
 mu={ident:F(1)}; qmu={key(ident):F(1)}; horizons={}
 for h in range(9):
  if h in (0,1,2,8):
   agg=defaultdict(F)
   for p,w in mu.items(): agg[key(p)]+=w
   assert dict(agg)==qmu and sum(mu.values())==1
   row={'P':encode_dist(mu),'q':encode_dist(qmu),'tv_component':str(tv(mu,{p:F(1,len(c0)) for p in c0})),'caps':{}}
   for C in (1,3):
    mass,ann,pack=laws(mu,completion,C); row['caps'][str(C)]={'success':str(mass),'annotation':encode_dist(ann),'packet':encode_dist(pack)}
   horizons[str(h)]=row
  mu=propagate(mu,edges,N); qmu=propagate(qmu,qe,N)
 stationary={p:F(1,len(c0)) for p in c0}; cap={}
 for C in (1,3):
  mass,ann,pack=laws(stationary,completion,C); cap[str(C)]={'success':str(mass),'annotation':encode_dist(ann),'packet':encode_dist(pack),'packet_tv_uniform':str(tv(pack,{k:F(1,len(pack)) for k in pack}) if pack else F())}
 result={'name':s['name'],'N':N,'U':U,'M':M,'B':[sorted(x) for x in B],'states':[list(p) for p in states], 'fibers':[[list(q),len(v)] for q,v in sorted(fibers.items())], 'components':[len(c) for c in comps],'completion':[[list(p),[[d,len(v)] for d,v in completion[p]]] for p in states], 'horizons':horizons,'stationary':cap}
 return result
if __name__=='__main__':
 mode=sys.argv[1]; stamp(mode+'_start'); specs=json.loads(SRC.read_text())['exact_carriers']
 if mode=='pilot': specs=[specs[0],specs[-1]]
 if mode in ('pilot','census'):
  for s in specs:
   t=time.monotonic(); r=run(s); p=ROOT/'generated'/f"{mode}_{s['name']}.json"; jsonwrite(p,r); print(s['name'],len(r['states']),len(r['fibers']),r['components'],round(time.monotonic()-t,3),flush=True)
 stamp(mode+'_end')
