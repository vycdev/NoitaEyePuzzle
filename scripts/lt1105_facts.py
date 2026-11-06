"""Exact fact-subproblem tick automata: one repeated glyph, free other emissions."""
from lt1105_model import *
@lru_cache(1024)
def tick_masks(n,bank,Rset,limit):
 out=[]
 for z in range(n):
  mm=[0,0]
  for a,v in enumerate(bank):
   residue=(z-v)%n
   for k in range(residue,limit+1,n):mm[int(a in Rset)] |= 1<<k
  out.append(tuple(mm))
 return out

def dilate(bits,gap):
 # OR all shifts0..gap in logarithmic shifts, preserving exact integer clocks.
 width=1
 while gap:
  z=min(width,gap);bits |= bits<<z;gap-=z;width+=z
 return bits

def fact_domain(m,coords,witness=False):
 """Exact common-site domain for stated occurrences of ONE glyph."""
 by=collections.defaultdict(list)
 for b,t in coords:by[b].append(t)
 n=m['n'];maxt=max((t for b,t in coords),default=0);masks=tick_masks(n,tuple(m['bank']),tuple(m['R']),max(136,maxt+1));domain=[]
 for x in range(n):
  okay=True
  for b,times in by.items():
   bits=1;prev=0;p=charts(n,tuple(m['bank']),m['switch'],b);inv=[p.index(v) for v in range(n)]
   for t in sorted(times):
    bits=dilate(bits,t-prev);z=((inv[x] if t>=m['switch'] else x)-t)%n;m0,m1=masks[z];bits=(bits&m0)|((bits&m1)<<1);prev=t+1
    if not bits:okay=False;break
   if not okay:break
  if okay:domain.append(x)
 return domain

def fact_schedule(m,coords,site):
 # Scalar backwards witnesses with explicitly permitted per-position tick bits.
 schedules=[]
 for b in sorted({b for b,t in coords}):
  required={t for bb,t in coords if bb==b};h=max(required)+1;prev={0:None};layers=[prev]
  for t in range(h):
   nxt={}
   for q in sorted(prev):
    opts=range(m['A'])
    if t in required:opts=[a for a,x in enumerate(sites(m,b,t,q)) if x==site]
    for a in opts:
     bit=int(a in m['R']);nq=q+1+bit;nxt.setdefault(nq,(q,bit))
   prev=nxt;layers.append(nxt)
  assert prev
  q=min(prev);bits=[]
  for t in range(h,0,-1):q,bit=layers[t][q];bits.append(bit)
  schedules.append(dict(body=b,bits=bits[::-1]))
 return schedules

def minimal_fact_core(m,coords):
 assert not fact_domain(m,coords);core=list(coords)
 for c in list(core):
  rem=[v for v in core if v!=c]
  if not fact_domain(m,rem):core=rem
 removals=[]
 for c in core:
  rem=[v for v in core if v!=c];d=fact_domain(m,rem);assert d;removals.append(dict(removed=list(c),site=d[0],schedules=fact_schedule(m,rem,d[0])))
 return dict(coordinates=list(map(list,core)),deletion_minimal=True,removal_witnesses=removals,reason='No physical preimage has any path in the exact per-body tick automata; unconstrained positions may emit any rank.')
