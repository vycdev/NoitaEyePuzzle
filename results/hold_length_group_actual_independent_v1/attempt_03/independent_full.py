import json,hashlib,time,itertools
from pathlib import Path
from array import array

N=83;KDES=8;CAP=55.0

def rotate(v,d,L):return ((v<<d)|(v>>(L-d)))&((1<<L)-1)
def moment(I,M):
 if not I:return 0
 z=I+2*M;return (I*I+z-1)//z

def make_tables(times,k=KDES,deadline=None):
 labels=sorted(times);n=len(labels);heavy=sorted(labels,key=lambda x:(-len(times[x]),x))[:min(k,n)];light=[x for x in labels if x not in heavy]
 W=1<<len(heavy);u=len(light);individual=[None]*(n+1);groups=[None]*(n+1)
 for L in range(1,n+1):
  if deadline and time.monotonic()>deadline:raise TimeoutError('table build cap')
  order=heavy+light
  masks=[sum(1<<r for r in {t%L for t in times[x]}) for x in order]
  sizes=[v.bit_count() for v in masks]
  ov=[[0]*n for _ in range(n)]
  if L>1:
   rots=[[rotate(v,d,L) for d in range(1,L)] for v in masks]
   for i in range(n):
    for j in range(i+1,n):
     best=0
     for v in rots[j]:
      z=(masks[i]&v).bit_count()
      if z>best:best=z
     ov[i][j]=ov[j][i]=best
  light_sizes=sorted(sizes[len(heavy):]);small=[0]
  for v in light_sizes:small.append(small[-1]+v)
  light_pairs=sorted((ov[i][j] for i in range(len(heavy),n) for j in range(i+1,n)),reverse=True);pair_pref=[0]
  for v in light_pairs:pair_pref.append(pair_pref[-1]+v)
  incidence=[0]*W;pairs=[0]*W;largest=[0]*W;cross=[[0]*u for _ in range(W)];cross_pref=[]
  ind=[None]*W
  for mask in range(W):
   if mask:
    bit=mask&-mask;i=bit.bit_length()-1;prev=mask^bit
    incidence[mask]=incidence[prev]+sizes[i]
    largest[mask]=max(largest[prev],sizes[i])
    pairs[mask]=pairs[prev]+sum(ov[i][j] for j in range(len(heavy)) if prev>>j&1)
    cross[mask]=[cross[prev][q]+ov[i][len(heavy)+q] for q in range(u)]
   cp=[0]
   for v in sorted(cross[mask],reverse=True):cp.append(cp[-1]+v)
   cross_pref.append(cp)
   m=L-mask.bit_count()
   if 0<=m<=u:
    base=max(largest[mask],moment(incidence[mask],pairs[mask]),light_sizes[m-1] if m else 0)
    fillerK=m*(m-1)//2
    ind[mask]=max(base,moment(incidence[mask]+small[m],pairs[mask]+cp[m]+pair_pref[fillerK]))
    if not 0<=ind[mask]<=L:raise AssertionError(('single floor',L,mask,ind[mask]))
  individual[L]=ind
  group_by_r=[None];prev=[10**9]*W;prev[0]=0
  for r in range(1,n//L+1):
   if deadline and time.monotonic()>deadline:raise TimeoutError('group table cap')
   baseline=[10**9]*W
   for mask in range(W):
    sub=mask;best=10**9
    while True:
     f=ind[sub]
     if f is not None and prev[mask^sub]<10**9:best=min(best,prev[mask^sub]+f)
     if sub==0:break
     sub=(sub-1)&mask
    baseline[mask]=best
   curr=[None]*W
   for mask in range(W):
    m=r*L-mask.bit_count()
    if m<0 or m>u or baseline[mask]>=10**9:continue
    full,tail=divmod(m,L);K=full*(L*(L-1)//2)+tail*(tail-1)//2
    if K>len(pair_pref)-1:continue
    pairupper=pairs[mask]+cross_pref[mask][m]+pair_pref[K]
    Imin=incidence[mask]+small[m]
    value=max(baseline[mask],moment(Imin,pairupper))
    if not 0<=value<=r*L:raise AssertionError(('group floor',L,r,mask,value))
    curr[mask]=value
   group_by_r.append(curr);prev=baseline
  groups[L]=group_by_r
 return individual,groups,heavy,light

def old_partition(ind,n,k):
 W=1<<k;full=W-1;inf=n+1;dp=[[inf]*W for _ in range(n+1)];dp[0][0]=0
 for used in range(n):
  for mask,v in enumerate(dp[used]):
   if v==inf:continue
   avail=full^mask;sub=avail
   while True:
    h=sub.bit_count()
    for L in range(max(1,h),n-used+1):
     f=ind[L][sub]
     if f is not None:dp[used+L][mask|sub]=min(dp[used+L][mask|sub],v+f)
    if sub==0:break
    sub=(sub-1)&avail
 return dp[n][full]

def grouped_partition(groups,n,k,deadline=None):
 W=1<<k;full=W-1;inf=n+1;dp=[inf]*((n+1)*W);dp[0]=0;traces=[None]
 for L in range(1,n+1):
  if deadline and time.monotonic()>deadline:raise TimeoutError('outer dp cap')
  following=dp.copy();choices=array('I',[0])*len(dp)
  for covered in range(n):
   maxr=(n-covered)//L
   if maxr==0:continue
   off=covered*W
   for used in range(W):
    value=dp[off+used]
    if value==inf:continue
    avail=full^used;sub=avail
    while True:
     targetmask=used|sub
     for r in range(1,maxr+1):
      if r>=len(groups[L]):break
      cost=groups[L][r][sub]
      if cost is None:continue
      idx=(covered+r*L)*W+targetmask;total=value+cost
      if total<following[idx]:following[idx]=total;choices[idx]=r*W+sub
     if sub==0:break
     sub=(sub-1)&avail
  dp=following;traces.append(choices)
 value=dp[n*W+full]
 if value==inf:raise ValueError('no complete partition')
 covered=n;mask=full;path=[]
 for L in range(n,0,-1):
  code=traces[L][covered*W+mask]
  if not code:continue
  r,sub=divmod(code,W);cost=groups[L][r][sub]
  path.append([L,r,sub,cost]);covered-=r*L;mask^=sub
 if covered or mask or sum(x[3] for x in path)!=value:raise AssertionError('bad trace')
 path.reverse()
 if len({x[0] for x in path})!=len(path):raise AssertionError('length repeated')
 return value,path

def frame_extract(rows,hold):
 times={x:set() for x in range(N) if x!=hold};frames=[];first=[]
 for name,stream in rows:
  if not stream:raise ValueError('empty ciphertext body')
  first.append(stream[0]);frame=list(range(N));seq=[]
  for t,card in enumerate(stream[1:]):
   x=frame.index(card)
   if x==hold:raise ValueError(('selected held frame position',name,t))
   times[x].add(t);seq.append(x);frame[x],frame[hold]=frame[hold],frame[x]
  frames.append({'name':name,'positions':seq})
 if len(set(first))!=1:raise ValueError(('prefix differs',first))
 return first[0],times,frames

def calc(times,deadline=None):
 n=len(times);ind,groups,heavy,light=make_tables(times,KDES,deadline);old=old_partition(ind,n,len(heavy));new,path=grouped_partition(groups,n,len(heavy),deadline)
 return {'old':old,'new':new,'path':path,'heavy':heavy,'light':light,'individual':ind,'groups':groups}

