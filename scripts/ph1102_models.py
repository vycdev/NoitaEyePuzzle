"""Complete public-clock rule tables for the Noita phase/fork puzzle census."""
from ph1102_common import *
PAIRS=[(0,13),(1,8),(2,20),(4,15),(7,18),(9,23),(3,19)]
FAMILIES=['PHASE_AFTER_FORK','EARLY_FIXED_BOUNDARY_SWAP']
SWITCHES=[49,49,25,6,10,6,21,21,21]
def member(family,geometry,key,n=83,A=27):
 assert family in FAMILIES
 if n==83:
  pair=PAIRS[geometry];gaps=[3+int(j in pair) for j in range(A)]
  bank=[sum(gaps[:j]) for j in range(A)];switches=SWITCHES
 else:
  bank=[2*j for j in range(A)];switches=[3,3,2]
 return dict(name=f'{family}_g{geometry}_k{key}',family=family,geometry=geometry,key=key,n=n,A=A,bank=bank,switches=switches,late=49 if n==83 else 3,switch=49 if n==83 else 3)
@lru_cache(None)
def swap_pair(n,bank,start,body):
 fixed={(x+start)%n for x in bank};t=max(start+1,30 if n==83 else start+1)
 xs=sorted({(x+t)%n for x in bank}-fixed);zs=sorted({(x+t+1)%n for x in bank}-fixed)
 pairs=[(x,z) for x in xs for z in zs if x!=z]
 if not pairs:pairs=list(itertools.combinations(sorted(set(range(n))-fixed),2))
 return pairs[(body-1)%len(pairs)] if pairs else None
@lru_cache(None)
def table_part(family,bank,n,A,b,start,late,bit,length):
 def q(t):return (t+int(family==FAMILIES[0] and bit and t>=start))%n
 fixed={(x+q(late))%n for x in bank};route=sorted(set(range(n))-fixed,key=lambda x:((x*x+(b+1)*x)%n,x));tail=list(range(n))
 if b:
  for j,x in enumerate(route):tail[x]=route[(j+7*b+1)%len(route)]
 early=list(range(n))
 if family==FAMILIES[1] and bit:
  pair=swap_pair(n,bank,start,b)
  if pair:early[pair[0]],early[pair[1]]=early[pair[1]],early[pair[0]]
 out=[]
 for t in range(length):
  xs=[(x+q(t))%n for x in bank]
  if t>=late:xs=[tail[x] for x in xs]
  if t>=start:xs=[early[x] for x in xs]
  out.append(tuple(xs))
 return tuple(out)
def bit_for(m,b):return (m['key']>>b)&1 if m['family']==FAMILIES[0] else ((m['key']>>(b-1))&1 if b else 0)
def table(m,lengths=None):
 lengths=lengths or L
 return [table_part(m['family'],tuple(m['bank']),m['n'],m['A'],b,m['switches'][b],m['late'],bit_for(m,b),length) for b,length in enumerate(lengths)]
def sites(m,b,t):
 return table_part(m['family'],tuple(m['bank']),m['n'],m['A'],b,m['switches'][b],m['late'],bit_for(m,b),max(136,t+1))[t]
def encode(m,pt,naming):
 T=table(m,list(map(len,pt)));return [[naming[T[b][t][a]] for t,a in enumerate(row)] for b,row in enumerate(pt)]
def inverse(m,ct,naming):
 T=table(m,list(map(len,ct)));pos={y:x for x,y in enumerate(naming)};out=[]
 for b,row in enumerate(ct):
  dec=[]
  for t,y in enumerate(row):
   if pos[y] not in T[b][t]:return None
   dec.append(T[b][t].index(pos[y]))
  out.append(dec)
 return out
# Frozen1076/1094 census: only the public rule-table adapter is new.
CAP=30;LIMIT=65536
defs(ROOT/'scripts/m87_1091_census.py',{'census'},globals())
defs(ROOT/'scripts/ud1100_screen.py',{'unary_screen'},globals())
defs(ROOT/'scripts/ud1100_checker.py',{'intersection','scalar_candidates','minimal_core','certify'},globals())
defs(ROOT/'scripts/m87_1091_recount.py',{'replay_witness'},globals())
@lru_cache(None)
def body_masks(family,bank,n,A,b,start,late,bit,length):
 return tuple(sum(1<<x for x in row) for row in table_part(family,bank,n,A,b,start,late,bit,length))
def unary(m,ct,T=None):
 d={y:(1<<m['n'])-1 for row in ct for y in row}
 for b,row in enumerate(ct):
  masks=tuple(sum(1<<x for x in r) for r in T[b]) if T is not None else body_masks(m['family'],tuple(m['bank']),m['n'],m['A'],b,m['switches'][b],m['late'],bit_for(m,b),len(row))
  for t,y in enumerate(row):d[y]&=masks[t]
 return d
