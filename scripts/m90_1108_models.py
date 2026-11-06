"""New finite full-permutation deck rules; source ranks, never fitted words."""
from m90_1108_common import *
import math,copy
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
COPIES=[(i,[54,57,60][i],j,[54,57,60][j],34)for i,j in itertools.combinations(range(3),2)]
COPIES +=[(i,50+2*(i-3),j,50+2*(j-3),34)for i,j in itertools.combinations(range(3,9),2)]
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in[4,6,7,8]and j in[4,6,7,8]else 5
TREE=[(i,j,fork(i,j))for i in range(9)for j in range(i+1,9)]
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def pattern(xs):
 d={};return[d.setdefault(x,len(d))for x in xs]
FAMILIES=['LACED_SHUTTLE','CROSSING_WEFT','MATRIX_EJECT','COUNTERMATRIX','CREVASSE_LADDER','FIRN_FOLD','LOCK_CASCADE','BYPASS_SLUICE']
PERSONAS=['Jacquard card lacer','typefounder matrix fitter','crevasse surveyor','canal lock keeper']
def model(family,key,n=83,A=27):
 """Eight normalized recipes,16keys each; no coordinate/letter-map search."""
 fi=FAMILIES.index(family);B=list(range(A));U0=[(x+A)%n for x in range(n)]
 # Read-bank images are disjoint from B for both permutations, proving no doubles.
 # Each operator gives a literal deterministic ordering of the complement.
 outside=list(range(A,n));h=key//4;rotation=key%4
 if family=='LACED_SHUTTLE':out=outside[::2]+outside[1::2]
 elif family=='CROSSING_WEFT':out=list(reversed(outside[::2]))+outside[1::2]
 elif family=='MATRIX_EJECT':out=sorted(outside,key=lambda x:((x-A)%7,(x-A)//7))
 elif family=='COUNTERMATRIX':out=sorted(outside,key=lambda x:((x-A)%8,-(x-A)//8))
 elif family=='CREVASSE_LADDER':out=sorted(outside,key=lambda x:((x-A)*((2*h+3))%(n-A),x))
 elif family=='FIRN_FOLD':out=[outside[(j//2 if j%2==0 else len(outside)-1-j//2)]for j in range(len(outside))]
 elif family=='LOCK_CASCADE':out=sorted(outside,key=lambda x:((x-A)**2+(h+1)*(x-A))%(n-A))
 else:out=sorted(outside,key=lambda x:(((x-A)^(x-A)//2),x))
 shift=(rotation*(max(1,len(outside)//4))+h)%len(outside);out=out[shift:]+out[:shift]
 image=out[:A];rest=[x for x in range(n)if x not in image]
 # A key-dependent outside routing is part of the public family, not an unknown map.
 if fi in[0,2,4,6]:rest=rest[h:]+rest[:h]
 else:rest=list(reversed(rest));rest=rest[h:]+rest[:h]
 U1=image+rest
 assert sorted(U0)==sorted(U1)==list(range(n))
 assert not set(B)&{U[x]for U in[U0,U1]for x in B}
 return dict(family=family,key=key,n=n,A=A,bank=B,actions=[U0,U1],action_rule='rank parity',name=f'{family}_{key:02d}')
def encrypt(m,texts,naming):
 out=[]
 for text in texts:
  deck=naming[:];row=[]
  for a in text:
   row.append(deck[m['bank'][a]]);U=m['actions'][a%2];deck=[deck[U[s]]for s in range(m['n'])]
  out.append(row)
 return out

def synthetic(m,seed,lengths=None,copies=True):
 lengths=L if lengths is None else lengths;rng=random.Random(seed);n=m['n'];A=m['A'];naming=list(range(n));rng.shuffle(naming)
 pt=[[]for _ in lengths];decks=[naming[:]for _ in lengths];ct=[[]for _ in lengths];constraints={}
 if len(lengths)==9 and copies:
  # All copied ranks are chosen once per connected copy cell.
  offsets=[sum(lengths[:b])for b in range(9)];parent=list(range(sum(lengths)))
  def root(x):
   while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
   return x
  for i,s,j,t,k in COPIES:
   for u in range(k):parent[root(offsets[i]+s+u)]=root(offsets[j]+t+u)
  constraints={};values={}
  for b,ln in enumerate(lengths):
   for t in range(ln):
    r=root(offsets[b]+t)
    if r not in values:values[r]=rng.randrange(A)
    if any((b==i and s<=t<s+k)or(b==j and u<=t<u+k)for i,s,j,u,k in COPIES):constraints[b,t]=values[r]
 for t in range(max(lengths)):
  roots=list(range(len(lengths)))
  def root(i):
   while roots[i]!=i:i=roots[i]
   return i
  if len(lengths)==9:
   for i,j,f in TREE:
    if t<f:roots[root(i)]=root(j)
   if t<49 and MASK[t]:roots[root(0)]=root(1)
  groups=collections.defaultdict(list)
  for b,ln in enumerate(lengths):
   if t<ln:groups[root(b)].append(b)
  parity=rng.randrange(2);emitted={}
  for group in sorted(groups.values(),key=min):
   forced={constraints[b,t]for b in group if(b,t)in constraints};assert len(forced)<=1
   candidates=list(forced)if forced else list(range(A));rng.shuffle(candidates)
   for a in candidates:
    if len(lengths)==9 and t<49 and any(b in[0,1]for b in group)and a%2!=parity:continue
    vals={b:decks[b][m['bank'][a]]for b in group}
    if len(lengths)==9:
     if any((t==f and i in group and j in emitted and vals[i]==emitted[j])or(t==f and j in group and i in emitted and vals[j]==emitted[i])for i,j,f in TREE):continue
     if t<49 and not MASK[t]and any(b in[0,1]for b in group):
      b=next(b for b in group if b in[0,1]);other=1-b
      if other in emitted and vals[b]==emitted[other]:continue
    break
   else:raise RuntimeError(('SYNTHETIC_SOURCE_CONSTRAINT',seed,t,group))
   for b in group:
    pt[b].append(a);ct[b].append(vals[b]);emitted[b]=vals[b];U=m['actions'][a%2];decks[b]=[decks[b][U[s]]for s in range(n)]
 assert encrypt(m,pt,naming)==ct
 if len(lengths)==9:
  assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
  assert[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
 return dict(model=m,seed=seed,plaintext=pt,naming=naming,ciphertext=ct,source='Synthetic uniform ranks conditioned only on fixed forks/mask/copies. No books, language, Eye cells, or recovery credit.')
