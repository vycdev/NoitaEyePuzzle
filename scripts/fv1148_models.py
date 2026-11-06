"""Literal digit-block puzzle encoders and exact unknown-key decoders.

No public Eye packet is read by this module. Numeric glyphs retain their
canonical base-five trigrams; free 83! output naming is NOT added.
"""
from fv1148_common import *

PERIODS = list(range(3, 21)) + [0]  # 0 means the whole current body.
ORIENTATIONS = list(itertools.permutations(range(3)))
MODES = ['RESET', 'FINAL_TABLE']

def digits(g, q=5, d=3):
 return [(g // q**j) % q for j in range(d-1, -1, -1)]

def value(ds, q=5):
 x=0
 for d in ds:x=q*x+d
 return x

def flatten(rows):return [x for row in rows for x in row]

def reshape(xs, lengths):
 ans=[];i=0
 for n in lengths:ans.append(xs[i:i+n]);i+=n
 assert i==len(xs)
 return ans

def rank(M, q):
 a=[list(r) for r in M];h=0
 if not a:return 0
 for j in range(len(a[0])):
  pivot=next((i for i in range(h,len(a)) if a[i][j]%q),None)
  if pivot is None:continue
  a[h],a[pivot]=a[pivot],a[h];z=pow(a[h][j]%q,-1,q);a[h]=[(x*z)%q for x in a[h]]
  for i in range(len(a)):
   if i!=h:
    z=a[i][j]%q;a[i]=[(x-z*y)%q for x,y in zip(a[i],a[h])]
  h+=1
  if h==len(a):break
 return h

def inverse(M,q):
 n=len(M);a=[list(r)+[int(i==j) for j in range(n)] for i,r in enumerate(M)]
 for j in range(n):
  p=next((i for i in range(j,n) if a[i][j]%q),None)
  if p is None:raise ValueError('SINGULAR_MATRIX')
  a[j],a[p]=a[p],a[j];z=pow(a[j][j]%q,-1,q);a[j]=[(x*z)%q for x in a[j]]
  for i in range(n):
   if i!=j:
    z=a[i][j];a[i]=[(x-z*y)%q for x,y in zip(a[i],a[j])]
 return [r[n:] for r in a]

def mv(M,x,q):return [sum(a*b for a,b in zip(r,x))%q for r in M]

def random_matrix(n,q,rng):
 while True:
  M=[[rng.randrange(q) for _ in range(n)] for _ in range(n)]
  if rank(M,q)==n:return M

def qtrifid_encode(pt, key, period, orientation=(0,1,2), mode='RESET', q=5, d=3):
 table=key['table'];A=len(table);assert len(set(table))==A and all(0<=x<q**d for x in table)
 assert sorted(orientation)==list(range(d));assert mode in MODES
 out=[];shift=0
 # Literal1144FINAL_STATE port: the table is read-only, so terminal table
 # equals initial table. No uncharged clock or pending block is carried.
 for body in pt:
  p=period or max(1,len(body));rr=[]
  for t in range(0,len(body),p):
   block=body[t:t+p];coords=[digits(table[a],q,d) for a in block]
   stream=[c[j] for j in range(d) for c in coords]
   rr += [value([stream[u+j] for j in orientation],q) for u in range(0,len(stream),d)]
  out.append(rr)
 return out

def qtrifid_cells(ct, period, orientation=(0,1,2), q=5,d=3):
 out=[]
 for body in ct:
  p=period or max(1,len(body));rr=[]
  for t in range(0,len(body),p):
   block=body[t:t+p];stream=[];n=len(block)
   for g in block:
    xs=digits(g,q,d);raw=[None]*d
    for j,k in enumerate(orientation):raw[k]=xs[j]
    stream.extend(raw)
   rr.extend(value([stream[j*n+i] for j in range(d)],q) for i in range(n))
  out.append(rr)
 return out

def qtrifid_solve(ct,A=27,periods=None,orientations=None):
 witnesses=[];counts=[]
 for p in PERIODS if periods is None else periods:
  for o in ORIENTATIONS if orientations is None else orientations:
   cells=qtrifid_cells(ct,p,o);used=sorted(set(flatten(cells)));counts.append(dict(period=p,orientation=list(o),distinct_cells=len(used)))
   if len(used)<=A:
    table=used+[x for x in range(125) if x not in used][:A-len(used)];names={x:i for i,x in enumerate(table)}
    pt=[[names[x] for x in r] for r in cells];key=dict(table=table)
    assert qtrifid_encode(pt,key,p,o)==ct
    witnesses.append(dict(period=p,orientation=list(o),key=key,plaintext=pt,cells=cells))
 return dict(status='SAT' if witnesses else 'UNSAT',candidates=witnesses,counts=counts,proof='Inverse coordinate permutation is unique for each mechanical setting. A legal injective A-cell table exists iff the inverse packet occupies at most A distinct cube cells. Every possible table and letter assignment is quantified.',mode_aliases=MODES)

def hill_encode(pt,key,k,field=5):
 """RESET per body; incomplete final character blocks use identity.

 This standard unpadded tail convention is part of the frozen subclass;
 padded/stealing/changing-dimension tails are outside its claims.
 """
 M=key['matrix'];n=(3*k if field==5 else k);assert len(M)==n and all(len(r)==n for r in M) and rank(M,field)==n
 out=[]
 for row in pt:
  rr=[];h=len(row)//k*k
  for t in range(0,h,k):
   x=flatten([digits(a) for a in row[t:t+k]]) if field==5 else row[t:t+k]
   y=mv(M,x,field);rr.extend(value(y[u:u+3]) for u in range(0,len(y),3)) if field==5 else rr.extend(y)
  rr.extend(row[h:]);out.append(rr)
 return out

def hill_blocks(ct,k,field):
 blocks=[];tails=[]
 for b,row in enumerate(ct):
  h=len(row)//k*k
  blocks.extend(flatten([digits(g) for g in row[t:t+k]]) if field==5 else row[t:t+k] for t in range(0,h,k))
  tails.extend((b,t,g) for t,g in enumerate(row[h:],h))
 return blocks,tails

def hill_decode(ct,M,k,field):
 return hill_encode(ct,dict(matrix=inverse(M,field)),k,field)

def independent_encrypt(model,key,pt,setting):
 # Deliberately separate scalar implementations for returned-key checks.
 if model=='QTRIFID125':
  out=[];p=setting['period'];o=setting['orientation']
  for row in pt:
   rr=[];step=p or max(1,len(row))
   for s in range(0,len(row),step):
    z=row[s:s+step];buf=[]
    for axis,div in enumerate([25,5,1]):buf += [(key['table'][a]//div)%5 for a in z]
    for u in range(0,len(buf),3):rr.append(sum(buf[u+j]*[25,5,1][i] for i,j in enumerate(o)))
   out.append(rr)
  return out
 field=5 if model=='HILL5' else 83;k=setting['k'];M=key['matrix'];out=[]
 for row in pt:
  rr=[]
  for t in range(0,len(row)//k*k,k):
   a=row[t:t+k];x=[(z//div)%5 for z in a for div in [25,5,1]] if field==5 else a
   y=[]
   for r in M:
    v=0
    for j,z in enumerate(x):v=(v+r[j]*z)%field
    y.append(v)
   rr += [25*y[j]+5*y[j+1]+y[j+2] for j in range(0,len(y),3)] if field==5 else y
  rr += row[len(row)//k*k:];out.append(rr)
 return out

def gl(n,q):return math.prod(q**n-q**i for i in range(n))

def draw_key(model,seed,setting,A=27):
 rng=random.Random(seed)
 if model=='QTRIFID125':return dict(table=rng.sample(range(125),A))
 q=5 if model=='HILL5' else 83;n=3*setting['k'] if q==5 else setting['k']
 return dict(matrix=random_matrix(n,q,rng))

def encrypt(model,key,pt,setting):
 if model=='QTRIFID125':return qtrifid_encode(pt,key,setting['period'],setting['orientation'],setting.get('mode','RESET'))
 return hill_encode(pt,key,setting['k'],5 if model=='HILL5' else 83)
