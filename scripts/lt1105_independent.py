"""Separate literal puzzle checker; no production decoder/model imports."""
from lt1105_common import *
def physical_word(m,pt,fixed=False):
 out=[];traces=[]
 for b,row in enumerate(pt):
  perm=list(range(m['n']));fixedsites=[(v+m['switch'])%m['n'] for v in m['bank']]
  rr=sorted([v for v in range(m['n']) if v not in fixedsites],key=lambda v:((v*v+(b+1)*v)%m['n'],v))
  if b:
   for j,v in enumerate(rr):perm[v]=rr[(j+7*b+1)%len(rr)]
  k=0;body=[];ss=[]
  for t,a in enumerate(row):
   ss.append(k);v=(m['bank'][a]+t+k)%m['n'];body.append(v if t<m['switch'] else perm[v]);k+=int(not fixed and a in m['R'])
  out.append(body);traces.append(ss)
 return out,traces

def trial_inverse(m,ct,sigma,fixed=False):
 # Deliberately builds the entire trial source alphabet at each character.
 out=[];traces=[]
 for b,row in enumerate(ct):
  pt=[];k=0;ss=[]
  for t,y in enumerate(row):
   got=[]
   for a in range(m['A']):
    body,_=physical_word(m,[[]]*b+[pt+[a]],fixed)
    if sigma[body[b][-1]]==y:got.append(a)
   if len(got)!=1:return None
   ss.append(k);pt.append(got[0]);k+=int(not fixed and got[0] in m['R'])
  out.append(pt);traces.append(ss)
 return dict(text=out,tick_counts=traces)

def brute(m,ct):
 # First independent exhaustive axis: every naming, with a literal prefix inverse.
 keys=set();legal=0
 for sig in itertools.permutations(range(m['n'])):
  # Faster scalar reconstruction: precompute every possible source-prefix word.
  rows=[];ok=True
  for b,row in enumerate(ct):
   node=PREFIX[(canon(m),b,len(row))]
   pt=[]
   for y in row:
    choices=[(a,ch) for a,(x,ch) in node.items() if sig[x]==y]
    if not choices:ok=False;break
    a,node=choices[0];pt.append(a)
   if not ok:break
   rows.append(pt)
  if ok:keys.add(tuple(map(tuple,rows)));legal+=1
 # Second independent exhaustive axis: every binary tick sequence, with all
 # source sequences compatible with that sequence and one shared bijection.
 texts=set();seen_ticks=set();cells=sum(map(len,ct));lengths=list(map(len,ct))
 for flat in itertools.product(range(m['A']),repeat=cells):
  pt=[];off=0
  for length in lengths:pt.append(list(flat[off:off+length]));off+=length
  ticks=tuple(int(a in m['R']) for a in flat);seen_ticks.add(ticks)
  physical,_=physical_word(m,pt);mp={};rev={};ok=True
  for x,y in zip(sum(physical,[]),sum(ct,[])):
   if (x in mp and mp[x]!=y) or (y in rev and rev[y]!=x):ok=False;break
   mp[x]=y;rev[y]=x
  if ok:texts.add(tuple(map(tuple,pt)))
 assert texts==keys
 return keys,dict(namings=math.factorial(m['n']),legal_namings=legal,source_words=m['A']**cells,binary_tick_sequences=len(seen_ticks))
PREFIX={}
def prepare_prefix(m,b,length):
 def grow(pt):
  if len(pt)==length:return {}
  z={}
  for a in range(m['A']):
   w,_=physical_word(m,[[]]*b+[pt+[a]]);z[a]=(w[b][-1],grow(pt+[a]))
  return z
 PREFIX[(canon(m),b,length)]=grow([])

def schedule_domains(m,ct,schedule,facts=None):
 """Literal chart construction, independent of bit-mask/CP implementations."""
 facts={(b,t) for b,row in enumerate(ct) for t in range(len(row))} if facts is None else set(map(tuple,facts));dd={ct[b][t]:set(range(m['n'])) for b,t in facts}
 for b,bits in enumerate(schedule):
  perm=list(range(m['n']));fixed={(v+m['switch'])%m['n'] for v in m['bank']};route=sorted(set(range(m['n']))-fixed,key=lambda v:((v*v+(b+1)*v)%m['n'],v))
  if b:
   for j,v in enumerate(route):perm[v]=route[(j+7*b+1)%len(route)]
  clock=0
  for t,bit in enumerate(bits):
   if (b,t) in facts:
    candidates=[]
    for a,v in enumerate(m['bank']):
     if int(a in m['R'])!=bit:continue
     x=(v+clock)%m['n'];candidates.append(perm[x] if t>=m['switch'] else x)
    dd[ct[b][t]] &= set(candidates)
   clock+=1+bit
 return dd

def scalar_fact_domain(m,coords):
 # Exact simple state-set DP for one repeated glyph, no production mask logic.
 result=[]
 for site in range(m['n']):
  okay=True
  for b in sorted({b for b,t in coords}):
   req={t for bb,t in coords if bb==b};states={0};p=list(range(m['n']));fix={(x+m['switch'])%m['n'] for x in m['bank']};rr=sorted(set(range(m['n']))-fix,key=lambda v:((v*v+(b+1)*v)%m['n'],v))
   if b:
    for j,v in enumerate(rr):p[v]=rr[(j+7*b+1)%len(rr)]
   for t in range(max(req)+1):
    nxt=set()
    for q in states:
     if t not in req:
      nxt.update([q+1,q+2]);continue
     for a,v in enumerate(m['bank']):
      x=(v+q)%m['n'];x=p[x] if t>=m['switch'] else x
      if t not in req or x==site:nxt.add(q+1+int(a in m['R']))
    states=nxt
   if not states:okay=False;break
  if okay:result.append(site)
 return result

def exact_fact_check(m,ct,facts,cap=10):
 """Independent Z3 reconstruction from literal rank/clock equations only."""
 import z3
 start=time.monotonic();s=z3.Solver();s.set(timeout=max(1,int(cap*1000)),random_seed=1105);n=m['n'];by=collections.defaultdict(list)
 for b,t in facts:by[b].append(t)
 labels={ct[b][t] for b,t in facts};xx={y:z3.Int(f'physical_{y}') for y in labels}
 for x in xx.values():s.add(x>=0,x<n)
 def arr(vals):
  a=z3.K(z3.IntSort(),z3.IntVal(0))
  for i,v in enumerate(vals):a=z3.Store(a,i,int(v))
  return a
 bank=arr(m['bank'])
 for b,ts in by.items():
  h=max(ts)+1;q=[z3.Int(f'clock_{b}_{t}') for t in range(h+1)];s.add(q[0]==0);req=set(ts);perm=list(range(n));fixed={(x+m['switch'])%n for x in m['bank']};rr=sorted(set(range(n))-fixed,key=lambda v:((v*v+(b+1)*v)%n,v))
  if b:
   for j,v in enumerate(rr):perm[v]=rr[(j+7*b+1)%len(rr)]
  chart=arr(perm)
  for t in range(h):
   a=z3.Int(f'rank_{b}_{t}');s.add(a>=0,a<m['A']);tick=z3.If(z3.Or([a==r for r in m['R']]),1,0);s.add(q[t+1]==q[t]+1+tick)
   if t in req:
    v=(z3.Select(bank,a)+q[t])%n
    if t>=m['switch']:v=z3.Select(chart,v)
    s.add(xx[ct[b][t]]==v)
 st=s.check();return dict(status='DEAD' if st==z3.unsat else 'OPEN' if st==z3.sat else 'UNRESOLVED',solver=str(st),seconds=time.monotonic()-start,implementation='independent literal rank/clock/chart Z3; no production model or decoder import')
