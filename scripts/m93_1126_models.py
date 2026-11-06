"""Small-key letter-dependent permutation puzzle machines, with no fitted charts.

A fixed safety wrapper places 27 distinct reserve origins under the readers.
It is a packet permutation, not a scalar cumulative ring or hidden class map.
"""
from m93_1126_common import *
from functools import lru_cache
ALPH='abcdefghijklmnopqrstuvwxyz '
PERSONAS=['glycan biosynthesis pathway curator','volcanic tephra shard classifier','nematode cell-lineage tracer','foraminifera chamber morphometrist']
MODELS=['EUCLID_SPLICE','BITONIC_ROUTE','TREE_ZIPPER','CHIP_AVALANCHE','INTERVAL_BRAID','STABLE_EXTRACT','PALINDROMIC_DUPLEX','MATCH_EJECT','PREFIX_FOLD','TRIPLE_RACK','READER_EXCHANGE','RESERVE_REVERSE']
NEW=set(MODELS[:6])  # Six scoped new complete rules; reflection words are extensions.
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
TREE=[(i,j,24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5)for i in range(9)for j in range(i+1,9)]
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def pattern(xs):
 d={};return [d.setdefault(x,len(d))for x in xs]
def rotate(x,k):
 k%=len(x);return x[k:]+x[:k]
def cycles(p):
 seen=set();out=[]
 for i in range(len(p)):
  if i in seen:continue
  x=i;part=[]
  while x not in seen:seen.add(x);part.append(x);x=p[x]
  out.append(len(part))
 return sorted(out)
def operator(kind,a,k,n):
 """Permutation of sites before the bank/reserve safety wrapper."""
 p=list(range(n));h=a+1+3*k
 if kind=='EUCLID_SPLICE':
  # Actual quotient/remainder packet cuts, rather than an arithmetic chart.
  left=p;out=[];width=2+h%(n-1)
  while left:
   width=min(width,len(left));out.extend(reversed(left[:width]));left=left[width:]
   if left:width=1+(width+len(left))%len(left)
  p=rotate(out,h)
 elif kind=='BITONIC_ROUTE':
  # Fixed comparator network; source bits choose ascending/descending lanes.
  m=1
  while m<n:m*=2
  v=list(range(m));size=2
  while size<=m:
   stride=size//2
   while stride:
    for i in range(m):
     j=i^stride
     if j>i:
      asc=((i&size)==0)^bool((h>>(stride.bit_length()%5))&1)
      if (v[i]>v[j])==asc:v[i],v[j]=v[j],v[i]
    stride//=2
   size*=2
  p=[x for x in v if x<n]
 elif kind=='TREE_ZIPPER':
  # Rotate an implicit binary tree on the source's binary root-to-leaf path.
  def walk(xs,depth):
   if len(xs)<=1:return xs
   mid=len(xs)//2;lo=walk(xs[:mid],depth+1);hi=walk(xs[mid+1:],depth+1)
   return hi+[xs[mid]]+lo if (h>>depth)&1 else lo+hi+[xs[mid]]
  p=walk(p,0)
 elif kind=='CHIP_AVALANCHE':
  # Finite path chip firing; stable firing order becomes a lossless site deal.
  chips=[0]*n;chips[h%n]=2*n;order=[];seen=set();cursor=h%n
  for tick in range(8*n*n):
   if chips[cursor]>=2:
    chips[cursor]-=2;chips[(cursor-1)%n]+=1;chips[(cursor+1)%n]+=1
    if cursor not in seen:seen.add(cursor);order.append(cursor)
   cursor=(cursor+1)%n
   if len(order)==n:break
  p=order+[x for x in p if x not in seen]
 elif kind=='INTERVAL_BRAID':
  # Five unequal intervals; source factoradic controls order and orientations.
  cuts=[0,n//7,n//3,n//2,3*n//4,n];pieces=[p[cuts[i]:cuts[i+1]]for i in range(5)]
  rank=h;pool=list(range(5));order=[]
  for j in range(5,0,-1):rank,d=divmod(rank,j);order.append(pool.pop(d))
  p=sum([(list(reversed(pieces[x]))if (h>>x)&1 else pieces[x])for x in order],[])
 elif kind=='STABLE_EXTRACT':
  # Repeated stable extraction with source-dependent growing strides.
  out=[];pool=p;round_=0
  while pool:
   step=2+(h+round_)%7;take=[x for i,x in enumerate(pool)if i%step==round_%step]
   if not take:take=pool[:1]
   selected=set(take);out+=take;pool=[x for x in pool if x not in selected];round_+=1
  p=out
 elif kind=='PALINDROMIC_DUPLEX':
  # A source-selected palindrome of dense involutions, not a step codebook.
  gs=[[(c-x)%n for x in range(n)]for c in [1,7,19,31]]
  word=[(h>>(2*j))&3 for j in range(3)];word+=list(reversed(word[:-1]))
  for g in word:p=[p[gs[g][x]]for x in range(n)]
 elif kind=='MATCH_EJECT':
  p=rotate(p,h);p=p[::2]+p[1::2]
 elif kind=='PREFIX_FOLD':
  r=1+h%n;p=list(reversed(p[:r]))+p[r:]
 elif kind=='TRIPLE_RACK':
  p=sum([rotate(p[j::3],h*(j+1))for j in range(3)],[])
 elif kind=='READER_EXCHANGE':
  for j in range(min(4,n//2)):
   x=(h+j)%n;y=(2*h+3*j+1)%n;p[x],p[y]=p[y],p[x]
 elif kind=='RESERVE_REVERSE':
  p=rotate(p,h);p=list(reversed(p))if h%2 else p
 else:raise ValueError(kind)
 assert sorted(p)==list(range(n));return p
@lru_cache(None)
def actions(kind,k,n=83,A=27):
 assert A*2<=n
 ans=[];B=set(range(A))
 for a in range(A):
  p=operator(kind,a,k,n);r=[x for x in p if x not in B];b=[x for x in p if x in B]
  # Generic safety wrapper. Every reader pulls a reserve card. The residual
  # deal still contains every card, including both83-card excess positions.
  u=r[:A]+b+r[A:]
  assert sorted(u)==list(range(n)) and not(set(u[:A])&B)
  ans.append(tuple(u))
 return tuple(ans)
def encode(kind,key,pt,n=83,A=27):
 k,u,v=key;U=actions(kind,k,n,A);out=[]
 for row in pt:
  deck=[(u*x+v)%n for x in range(n)];cy=[]
  for a in row:cy.append(deck[a]);deck=[deck[x]for x in U[a]]
  out.append(cy)
 return out
def decode(kind,key,ct,n=83,A=27):
 k,u,v=key;U=actions(kind,k,n,A);out=[]
 for row in ct:
  deck=[(u*x+v)%n for x in range(n)];pt=[]
  for g in row:
   opts=[a for a in range(A)if deck[a]==g]
   if len(opts)!=1:return None
   a=opts[0];pt.append(a);deck=[deck[x]for x in U[a]]
  out.append(pt)
 return out

def unary(kind,k,n=83,A=27):
 # Single-origin reachability is EXACT. Correlations between different sites
 # are intentionally discarded; this is the existential1100 F test only.
 U=actions(kind,k,n,A);prev=[1<<x for x in range(n)];outputs=[]
 for t in range(49):
  bits=0
  for x in range(A):bits|=prev[x]
  outputs.append(bits)
  nxt=[]
  for x in range(n):
   b=0
   for a in range(A):b|=prev[U[a][x]]
   nxt.append(b)
  prev=nxt
 for t in range(48):
  both=outputs[t]&outputs[t+1]
  if both:return dict(admits_F=True,clock=t,other_clock=t+1,shared_origin=(both&-both).bit_length()-1,origin_counts=[x.bit_count()for x in outputs[:5]])
 return dict(admits_F=False,origin_counts=[x.bit_count()for x in outputs[:5]])

def fork(i,j):return next(k for a,b,k in TREE if (a,b)==(min(i,j),max(i,j)))
def structural(ct):
 f=collections.Counter(sum(ct,[]));total=sum(map(len,ct))
 return dict(lengths=list(map(len,ct))==L,forks=sum(lcp(ct[i],ct[j])==k for i,j,k in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(f),pearson=sum((f[i]-total/83)**2/(total/83)for i in range(83)))
