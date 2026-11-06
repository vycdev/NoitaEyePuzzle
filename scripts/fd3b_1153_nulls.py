"""Strict parent-matched block-swap nulls; no Eye access on import."""
from fd3b_1153_common import *
flatten=lambda rows:[x for r in rows for x in r]
digits=lambda g:[g//25,g//5%5,g%5]
import ctypes
import numpy as np

def prepare():
 src=ROOT/'scripts/fd3b_1153_screen_metrics.cpp'
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(src),'-o',str(G/'metrics125.dylib')],check=True,timeout=10)

def detect(ct):
 assert all(0<=g<125 for g in flatten(ct))
 if not (G/'metrics125.dylib').exists():prepare()
 a=np.asarray(flatten(ct),np.int32);l=np.asarray(list(map(len,ct)),np.int32);records=np.zeros((8192,10),np.int32);maps=np.zeros((8192,125),np.int32)
 fn=ctypes.CDLL(str(G/'metrics125.dylib')).detect1065;fn.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int]
 n=fn(a.ctypes.data,l.ctypes.data,records.ctypes.data,maps.ctypes.data,8192);assert n>=0
 return [dict(zip(['i','j','s','t','u','v','d','n','rich','literal'],map(int,r)),arrows=[[x,int(y)] for x,y in enumerate(f) if y>=0]) for r,f in zip(records[:n],maps[:n])]

def metrics125(ct):
 if not (G/'metrics125.dylib').exists():prepare()
 def arr(x):return (ctypes.c_int*len(x))(*x)
 out=(ctypes.c_int*(8+len(COPIES)))();fn=ctypes.CDLL(str(G/'metrics125.dylib')).cy_metrics;fn.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]
 assert fn(arr(flatten(ct)),arr(L),arr(sum(map(list,COPIES),[])),len(COPIES),out)==0
 return dict(zip(['detected','non_identity','merged','closures','raw_closures','noncommuting','defined_comparisons','copies_found'],map(int,out[:8])))

def make(parent,seed):
 hits=detect(parent);fixed=[]
 for b in range(9):
  f=max(lcp(parent[b],parent[j]) for j in range(9) if j!=b);fixed.append(set(range(min(len(parent[b]),f+1))))
 for b in [0,1]:fixed[b].update(range(49))
 for h in hits:
  for b,s in [(h['i'],h['s']),(h['j'],h['u'])]:fixed[b].update(range(max(0,s-1),min(len(parent[b]),s+h['n']+1)))
 runs=[]
 for b,row in enumerate(parent):
  s=0
  while s<len(row):
   if s in fixed[b]:s+=1;continue
   end=s+1
   while end<len(row) and end not in fixed[b]:end+=1
   blocks=list(range(s,end-3,4))
   if len(blocks)>=2:runs.append((b,blocks))
   s=end
 movable=sum(4*len(bs) for _,bs in runs)
 if movable<30:return None,dict(status='EXACT_LOCK_BOUND_FAILURE',seed=seed,movable_upper_bound=movable,required_changes=30,reason='All original detected spans/borders,actualforks,andfirst49E1/W1arefixed. Fewer than30movable cells under frozen4blocklaw.',fixed_positions=[sorted(x) for x in fixed])
 rng=random.Random(seed);child=copy.deepcopy(parent);initial_doubles=[sum(a==z for a,z in zip(r,r[1:])) for r in parent];accepted=0
 for attempt in range(20000):
  b,bs=rng.choice(runs);p,q=rng.sample(bs,2);r=child[b];r[p:p+4],r[q:q+4]=r[q:q+4],r[p:p+4]
  # When a plant already violates the source contract, preserve the exact
  # double count and report diagnostic-only null credit. Legal parents keep0.
  if sum(a==z for a,z in zip(r,r[1:]))!=initial_doubles[b]:r[p:p+4],r[q:q+4]=r[q:q+4],r[p:p+4];continue
  accepted+=1;changes=sum(a!=z for a,z in zip(flatten(parent),flatten(child)))
  if attempt>=127 and changes>=30 and pattern(flatten(parent))!=pattern(flatten(child)):break
 else:return None,dict(status='UNKNOWN_CONSTRUCTOR_CAP',seed=seed,attempts=20000,changes=changes)
 checks=dict(lengths=list(map(len,child))==L,per_body_glyph_histograms=all(collections.Counter(a)==collections.Counter(b) for a,b in zip(parent,child)),per_body_digit_histograms=all(collections.Counter(d for g in a for d in digits(g))==collections.Counter(d for g in b for d in digits(g)) for a,b in zip(parent,child)),forks=all(lcp(child[i],child[j])==lcp(parent[i],parent[j]) for i,j,_ in TREE),mask49=[a==b for a,b in zip(child[0][:49],child[1][:49])]==[a==b for a,b in zip(parent[0][:49],parent[1][:49])],double_counts=[sum(a==z for a,z in zip(r,r[1:])) for r in child]==initial_doubles,fixed=all(child[b][t]==parent[b][t] for b in range(9) for t in fixed[b]),isomorph_spans=all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']]) for h in hits),changed_equality=pattern(flatten(parent))!=pattern(flatten(child)),changes_at_least30=changes>=30)
 assert all(checks.values()),checks
 return child,dict(status='BUILT',seed=seed,attempt=attempt,accepted_swaps=accepted,changes=changes,checks=checks,fixed_positions=[sorted(s) for s in fixed],detected_blocks=[{k:h[k] for k in ['i','j','s','t','u','v','n']} for h in hits],law='Frozen persistent4cellblocktranspositions in unlocked intervals. Reject every move changing a bodydoublecount. Literal locks preserve all detectedspans/borders plus first49andactualforks. >=30changedcells and changedglobalpartition. No mixing,exchangeabilityorindependentpvalueclaim.',strict_eye_style_parent=not any(initial_doubles) and max(flatten(parent))<83 and len(set(flatten(parent)))==83)
