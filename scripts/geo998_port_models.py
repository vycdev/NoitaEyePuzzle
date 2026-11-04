"""Memoryless gated puzzle action priors, conjugated to the981 reader chart.

Naming parameters are absorbed only by fully free initial card names. No
historical Eye runner or historical answer is imported. Tables are keyword laws.
"""
from geo998_common import *
CATALOG=[dict(id='M63_G1',name='Cycle-walk arrow odometer (G1/G2 free-name action class)',keys=1,domains=[[0],[0],[0],[0]],prior='notes/MARATHON63_20261103.md'),dict(id='M61_A1',name='Affine safe-reader map',keys=450,domains=[list(range(15)),list(range(30)),[0],[0]],prior='notes/M61_GATE_EYE_20261102.md'),dict(id='M61_A4',name='Reader/complement rank rotation',keys=900,domains=[list(range(30)),list(range(30)),[0],[0]],prior='notes/M61_GATE_EYE_20261102.md'),dict(id='M62_K1',name='Keyword cumulative rank increment',keys=900,domains=[list(range(30)),list(range(30)),[0],[0]],prior='notes/MARATHON62_20261102.md')]
def order(u,v):return list(dict.fromkeys([u,v]+list(range(30))))
def chart(readers):
 H=[None]*83
 for a,r in enumerate(readers):H[83*a//30]=r
 rest=iter(p for p in range(83)if p not in readers)
 for p in range(83):
  if H[p]is None:H[p]=next(rest)
 assert sorted(H)==list(range(83));return H
@functools.lru_cache(None)
def pull(model,w,a):
 x,k=w[:2]
 if model in ['M63_G1','M62_K1']:
  inc=[order(x,k).index(b)+1 for b in range(30)]if model=='M62_K1'else list(range(1,31));H=chart(inc);old=[(p+inc[a])%83 for p in range(83)]
 else:
  H=chart([2*((b+k)%30)for b in range(30)]);b=(a+k)%30
  if b==0:old=[(p+1)%83 for p in range(83)]
  elif model=='M61_A1':
   slope=1 if b%2==0 else -1;v=2*((b+x)%15)+1 if slope==1 else 53+2*((b+x)%15);old=[(slope*p+v)%83 for p in range(83)]
  else:
   bank=list(range(0,60,2));P=list(range(83))
   for group in [bank,[p for p in range(83)if p not in bank]]:
    z=(b+x)%len(group)if group==bank else(3*b+x)%len(group)
    for i,p in enumerate(group):P[p]=group[(i+z)%len(group)]
   old=[P[(p+1)%83]for p in range(83)]
 inv=[H.index(p)for p in range(83)];ans=tuple(inv[old[H[p]]]for p in range(83));assert sorted(ans)==list(range(83));return ans

def encode(model,w,q,pt):
 out=[]
 for b in pt:
  d=[q.index(p)for p in range(83)];row=[]
  for a in b:row.append(d[83*a//30]);d=[d[p]for p in pull(model,tuple(w),a)]
  out.append(row)
 return out

def replay(model,w,q,pt,ct):
 assert sorted(q)==list(range(83));count=0
 for text,observed in zip(pt,ct):
  positions=q[:];assert len(text)==len(observed)
  for a,y in zip(text,observed):
   assert positions[y]==83*a//30
   P=pull(model,tuple(w),a);inv=[0]*83
   for destination,source in enumerate(P):inv[source]=destination
   positions=[inv[p]for p in positions];count+=1
 return count

def write_table(model,path):
 row=next(x for x in CATALOG if x['id']==model);buf=bytearray()
 for w in itertools.product(*row['domains']):
  for a in range(30):buf.extend(pull(model,w,a))
 Path(path).write_bytes(buf);return dict(model=model,bytes=len(buf),sha256=sha(path),keywords=row['keys'],cells=len(buf))

