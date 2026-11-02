"""Input-only B2 search, unchanged898 label/word enumeration, extra sound word prune."""
from common918 import *
from source917 import P
ENC=load("encoder918",D917/"generated/pins/898/independent898.py")
import functools,itertools
ENC=load('encoder904',S/'independent898.py')
class Native:
 def __init__(self,pruned=True):
  self.pruned=pruned;self.current=None;self.lib=C.CDLL(str(G/'search918.dylib'))
  for n,args in [('init898',[C.c_int]),('labels898',[P,P,P,P]),('search898',[P,P,P,P,C.c_int,P,C.c_double,P,P,P,P,P]),('eval898',[P,P,P,C.c_int,C.c_int,P,C.c_double,P,P,P]),('limitsearch898',[C.c_double])]:getattr(self.lib,n).argtypes=args
  if pruned:
   self.lib.wordmodel904.argtypes=[P,P,P,P,C.c_int,C.c_double,C.c_double,C.c_double];self.lib.wordstats904.argtypes=[P]
 def init(self,A):
  if self.current==A:return
  self.lib.init898(A);self.current=A
  if self.pruned:
   m=models(A);r=read(D917/'generated/pins/904/CALIBRATION.json')['rules'][str(A)];c=r['candidate'];assert c==dict(base='unigram_cost',gamma=2.,name='unigram_plus2_oov',ratio=False)
   ws=list(m['counts']);lengths=arr([len(w) for w in ws]);starts=arr([0]+list(np.cumsum(lengths))[:-1]);chars=arr([alphabet(A).index(c) for w in ws for c in w]);cost=arr([math.log((m['total']+.1*(m['V']+1))/(m['counts'][w]+.1)) for w in ws],np.float64)
   self.lib.wordmodel904(ptr(chars),ptr(starts),ptr(lengths),ptr(cost),len(ws),m['unknown_cost'],2.,r['word_ceiling'])
 def labels(self,cipher,A):
  self.init(A);c=arr(sum(cipher,[]));out=np.empty(720*6806*3,np.int32);stats=np.zeros(3,np.uint64);t=time.monotonic();n=self.lib.labels898(ptr(c),None,ptr(out),ptr(stats))
  return out[:3*n].reshape(-1,3).copy(),dict(seconds=time.monotonic()-t,label_candidates=n,route_affine_checks=int(stats[0]),bank_probes=int(stats[1]),unique_warmup_tests=int(stats[2]))
 def search(self,cipher,A,fixed,cap=600.,labelset=None,bound=None):
  self.init(A);r=read(D917/'generated/pins/904/CALIBRATION.json')['rules'][str(A)];ls,lrow=self.labels(cipher,A) if labelset is None else (arr(labelset),{});c=arr(sum(cipher,[]));f=arr(fixed);lp=models(A)['lp'];key=np.full(8,-1,np.int32);plain=np.full(1027,-1,np.int32);score=C.c_double();stats=np.zeros(4,np.uint64);mc=C.c_int();t=time.monotonic();self.lib.limitsearch898(cap)
  n=self.lib.search898(ptr(c),None,ptr(f),ptr(ls),len(ls),ptr(lp),r['ngram_floor'] if bound is None else bound,ptr(key),ptr(plain),C.byref(score),ptr(stats),C.byref(mc));elapsed=time.monotonic()-t;extra=np.zeros(2,np.uint64)
  if self.pruned:self.lib.wordstats904(ptr(extra))
  return dict(found=n,best_key=dict(A=A,w=key[:6].tolist(),mul=int(key[6]),off=int(key[7])) if n else None,plaintext=split(plain.tolist()) if n else None,score=score.value if n else None,seconds=elapsed,label_filter=lrow,tested_words=int(stats[0]),legal_above_both=int(stats[1]),failed_words=int(stats[2]),capped=bool(stats[3]),word_prunes=int(extra[0]),completed_token_checks=int(extra[1]))
 def evaluate(self,cipher,k,bound=None):
  A=k['A'];self.init(A);c=arr(sum(cipher,[]));w=arr(k['w']);lp=models(A)['lp'];pt=np.full(1027,-1,np.int32);s=C.c_double();matched=C.c_int();r=read(D917/'generated/pins/904/CALIBRATION.json')['rules'][str(A)]
  ok=self.lib.eval898(ptr(c),None,ptr(w),k['mul'],k['off'],ptr(lp),r['ngram_floor'] if bound is None else bound,ptr(pt),C.byref(s),C.byref(matched))
  return dict(legal=bool(ok),score=s.value,matched=matched.value,plaintext=split(pt.tolist()) if ok else None)
def arr(x,dtype=np.int32):return np.ascontiguousarray(x,dtype=dtype)
def ptr(x):return None if x is None else x.ctypes.data
ROUTES=list(itertools.permutations(range(6)))
@functools.lru_cache(None)
def routecount(A,r,fixed):
 route=ROUTES[r]
 @functools.lru_cache(None)
 def go(depth,lo):
  if depth==6:return 1
  j=route[depth];low=lo+(depth>0 and route[depth-1]>j)
  return go(depth+1,fixed[j]) if fixed[j]>=low else 0 if fixed[j]>=0 else sum(go(depth+1,x) for x in range(low,A))
 # Explicit fixed check because conditional expression precedence is subtle.
 def count():
  @functools.lru_cache(None)
  def visit(d,lo):
   if d==6:return 1
   j=route[d];low=lo+(d>0 and route[d-1]>j)
   if fixed[j]>=0:return visit(d+1,fixed[j]) if fixed[j]>=low else 0
   return sum(visit(d+1,x) for x in range(low,A))
  return visit(0,0)
 return count()
def countwords(A,labels,fixed):return sum(routecount(A,int(r),tuple(fixed)) for r,_,_ in labels)
