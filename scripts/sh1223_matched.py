"""Frozen matched null law: block shuffles outside all detected copy spans."""
from sh1223_transport import *
import copy,ctypes
import numpy as np
def detected(parent):
 arr=np.asarray(sum(parent,[]),dtype=np.int32);lengths=np.asarray(list(map(len,parent)),dtype=np.int32);out=np.zeros((8192,10),np.int32);maps=np.zeros((8192,83),np.int32)
 lib=ctypes.CDLL(str(G/'independent.dylib'));f=lib.detect1065;f.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int];n=f(arr.ctypes.data,lengths.ctypes.data,out.ctypes.data,maps.ctypes.data,8192);assert n>=0
 return [dict(zip(['i','j','s','t','u','v','d','n','rich','literal'],map(int,r))) for r in out[:n]]
def matched(parent,seed):
 hits=detected(parent);fixed=[set(range(49)) for _ in parent]
 # Every detected maximal rich span, including literal copies, plus borders.
 for h in hits:
  for b,s in ((h['i'],h['s']),(h['j'],h['u'])):fixed[b].update(range(max(0,s-1),min(len(parent[b]),s+h['n']+1)))
 for cells in read(G/'pins/SKELETON1221.json')['levels']['S2c']:
  for b,t in cells:fixed[b].update(range(max(0,t-1),min(len(parent[b]),t+2)))
 runs=[]
 for b,row in enumerate(parent):
  p=0
  while p<len(row):
   if p in fixed[b]:p+=1;continue
   end=p+1
   while end<len(row) and end not in fixed[b]:end+=1
   if end-p>=5:runs.append((b,p,end))
   p=end
 rng=random.Random(seed);doubles=lambda p:sum(a==b for r in p for a,b in zip(r,r[1:]));nd=doubles(parent)
 for trial in range(10000):
  ct=copy.deepcopy(parent)
  for b,s,t in runs:
   blocks=[parent[b][p:min(p+4,t)] for p in range(s,t,4)];rng.shuffle(blocks);ct[b][s:t]=sum(blocks,[])
  changes=sum(a!=b for a,b in zip(sum(ct,[]),sum(parent,[])))
  if changes<30 or doubles(ct)>nd+(2 if nd else 0) or pattern(sum(ct,[]))==pattern(sum(parent,[])):continue
  checks=dict(lengths=list(map(len,ct))==list(map(len,parent)),histograms=all(collections.Counter(a)==collections.Counter(b) for a,b in zip(ct,parent)),first49=all(a[:49]==b[:49] for a,b in zip(ct,parent)),fixed=all(ct[b][t]==parent[b][t] for b in range(9) for t in fixed[b]),isomorphs=all(pattern(ct[h['i']][h['s']:h['t']])==pattern(ct[h['j']][h['u']:h['v']]) for h in hits),changed=changes>=30)
  assert all(checks.values());return dict(status='PASS',ciphertext=ct,certificate=dict(seed=seed,trial=trial,changes=changes,hits=len(hits),checks=checks,runs=runs,parent_doubles=nd,null_doubles=doubles(ct)))
 return dict(status='CONSTRUCTION_CAP',seed=seed,runs=runs)
