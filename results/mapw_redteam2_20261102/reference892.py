"""Task-owned execution adapter; original source, null and card algorithms unchanged."""
import ctypes as C
import ref_common892 as common
import ref_law892 as law
import ref_counter892 as counter
LIB=C.CDLL(str(common.G/'ref_census892.dylib'))
LIB.census781.argtypes=[C.POINTER(C.c_int),C.c_int,C.POINTER(C.c_int),C.c_int]
def windows(pt):
 xs=(C.c_int*1027)(*sum(pt,[]));capacity=256
 while True:
  out=(C.c_int*(capacity*5))();n=LIB.census781(xs,0,out,capacity)
  if n>=0:return [tuple(out[5*k:5*k+5]) for k in range(n)]
  capacity*=2
def count(pt):
 ws=windows(pt);m=counter.shape(ws)
 m.update(hist={str(k):v for k,v in __import__('collections').Counter(_sizes(ws)).items()},unused=len(m['bodies_in_no_class']),confined=m['confinement']==1)
 return m,ws
# Histogram is an auxiliary receipt, not used by original card.
def _sizes(ws):
 parent={}
 def root(x):
  parent.setdefault(x,x)
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b,d,s,t in ws:
  for x in range(s,t):parent[root((b,x+d))]=root((a,x))
 out=__import__('collections').Counter(root(x) for x in list(parent))
 return out.values()
def texts(s):
 alphabet=next(b['alphabet'] for b in law.BOOKS if b['book']==s['book'])
 return [''.join(alphabet[c] for c in row) for row in s['pt']]
def source(which,index,namespace):
 import rebuild892 as r
 # Fresh seed namespace 892 replaces only the PRNG seed provider in the copied
 # original generator. Historical saved replay does not use this function.
 law.seed=lambda *tags:r.seed(892,namespace,'original',*tags)
 spec=next(x for x in law.SETTINGS[which] if x['id']=={'C1':'C1_2_5_0','G3L':'G3L_2_5_1'}[which])
 for attempt in range(10000):
  s=law.generate(spec,index*10000+attempt,index)
  if not s['rejected']:return s,attempt+1
 raise RuntimeError('reference proposal cap')
