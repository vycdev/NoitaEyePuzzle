"""Literal scalar rule reconstruction and exhaustive naming puzzle oracle."""
from ph1102_common import *
def physical(m,ct):
 n=m['n'];bank=m['bank'];T=[]
 for b,row in enumerate(ct):
  bit=(m['key']//2**b)%2 if m['family']=='PHASE_AFTER_FORK' else ((m['key']//2**(b-1))%2 if b else 0)
  start=m['switches'][b];phase=int(m['family']=='PHASE_AFTER_FORK' and bit);late=m['late']
  q0=late+int(late>=start)*phase;fixed={(x+q0)%n for x in bank}
  order=sorted([x for x in range(n) if x not in fixed],key=lambda x:((x*x+(b+1)*x)%n,x));p=list(range(n))
  if b:
   for j,x in enumerate(order):p[x]=order[(j+7*b+1)%len(order)]
  swap=None
  if m['family']=='EARLY_FIXED_BOUNDARY_SWAP' and bit:
   boundary={(x+start)%n for x in bank};t=max(start+1,30 if n==83 else start+1)
   aa=sorted({(x+t)%n for x in bank}-boundary);zz=sorted({(x+t+1)%n for x in bank}-boundary)
   choices=[(x,z) for x in aa for z in zz if x!=z]
   if not choices:choices=list(itertools.combinations(sorted(set(range(n))-boundary),2))
   if choices:swap=choices[(b-1)%len(choices)]
  body=[]
  for t in range(len(row)):
   r=[]
   for a in bank:
    x=(a+t+(phase if t>=start else 0))%n
    if t>=late:x=p[x]
    if t>=start and swap:
     if x==swap[0]:x=swap[1]
     elif x==swap[1]:x=swap[0]
    r.append(x)
   body.append(r)
  T.append(body)
 return T
def brute(m,ct):
 T=physical(m,ct);out=set();keys=0
 for sig in itertools.permutations(range(m['n'])):
  pos={y:x for x,y in enumerate(sig)};pt=[];ok=True
  for b,row in enumerate(ct):
   dec=[]
   for t,y in enumerate(row):
    if pos[y] not in T[b][t]:ok=False;break
    dec.append(T[b][t].index(pos[y]))
   if not ok:break
   pt.append(tuple(dec))
  if ok:out.add(tuple(pt));keys+=1
 return out,keys
