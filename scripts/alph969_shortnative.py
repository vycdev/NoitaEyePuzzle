"""Input-only exact A30 enumeration; no truth, book or Eye loaders."""
from alph969_common import *
ALLRULES=["T1","H2","H3","B3","L1","B2"];RULES=ALLRULES;ROUTES=list(itertools.permutations(range(6)))
@functools.lru_cache(None)
def routecount(A,r,fixed):
 route=ROUTES[r]
 @functools.lru_cache(None)
 def count(d,lo):
  if d==6:return 1
  j=route[d];low=lo+(d>0 and route[d-1]>j)
  if fixed[j]>=0:return count(d+1,fixed[j])if low<=fixed[j]<A else 0
  return sum(count(d+1,x)for x in range(low,A))
 return count(0,0)
def words(A,labels,fixed):return sum(routecount(A,int(r),tuple(fixed))for r,m,o in labels)
def integers(x):return (C.c_int*len(x))(*x)
CALLBACK=C.CFUNCTYPE(None,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int)
class Engine:
 def __init__(self,path=None):
  self.lib=C.CDLL(str(path or G/'short969.dylib'));self.current=None;self.packet_cache=None;P=C.c_void_p
  self.lib.init932.argtypes=[C.c_int,C.c_int];self.lib.expand932.argtypes=[P,C.c_int,C.c_int,P,P];self.lib.labels898.argtypes=[P,P,P,P]
  self.lib.eval932.argtypes=[P,P,C.c_int,C.c_int,P,C.c_int,P]
  self.lib.search932.argtypes=[P,P,C.c_int,P,C.c_int,P,C.c_int,C.c_uint64,C.c_uint64,C.c_double,CALLBACK,P]
 def init(self,A,rule):
  if self.current!=(A,rule):self.lib.init932(A,ALLRULES.index(rule));self.current=(A,rule)
 def expanded(self,k,rule):
  self.init(k['A'],rule);w=integers(k['w']);d=(C.c_int*83)();a=(C.c_int*(k['A']*83))();self.lib.expand932(w,k['mul'],k['off'],d,a)
  return dict(deck=list(d),read=[83*j//k['A']for j in range(k['A'])],S=list(range(1,83))+[0],actions=[list(a[j*83:(j+1)*83])for j in range(k['A'])])
 def labels(self,ct,A,rule):
  self.init(A,rule);out=(C.c_int*(720*6806*3))();st=(C.c_uint64*3)();t=time.monotonic();n=self.lib.labels898(integers(sum(ct,[])),None,out,st)
  return [list(out[3*i:3*i+3])for i in range(n)],dict(seconds=time.monotonic()-t,checks=int(st[0]),probes=int(st[1]),unique_warmup_tests=int(st[2]))
 def evaluate(self,ct,k,rule):
  self.init(k['A'],rule);out=(C.c_int*1027)();ok=self.lib.eval932(integers(sum(ct,[])),integers(k['w']),k['mul'],k['off'],None,0,out)
  return split(list(out))if ok else None
 def prepare_packet(self,inp):
  # Deep equality snapshot makes mutation invalidate the exact ctypes cache.
  cached=self.packet_cache
  if cached is None or inp!=cached[0]:
   snapshot=json.loads(canon(inp));cached=(snapshot,integers(sum(inp['ciphertext'],[])),integers([x for row in inp['labels']for x in row]));self.packet_cache=cached
  return cached[1],cached[2]
 def search(self,inp,rule,fixed,lo=0,hi=None,domain=None,cap=120):
  A=inp['A'];assert A in (26,27,29,30) and rule in RULES;self.init(A,rule);domain=A if domain is None else domain;labels=inp['labels'];total=words(domain,labels,fixed);hi=total if hi is None else min(hi,total)
  st=(C.c_uint64*10)();hits=[];textcache={};errors=[]
  def emit(w,m,o,p,eq):
   try:
    raw=C.string_at(p,1027*4);ident=hashlib.sha256(raw).hexdigest()
    if ident not in textcache:textcache[ident]=split(list(C.cast(p,C.POINTER(C.c_int))[:1027]))
    hits.append(dict(key=dict(A=A,w=list(C.cast(w,C.POINTER(C.c_int))[:6]),mul=m,off=o),plaintext=textcache[ident]))
   except BaseException as err:errors.append(repr(err))
  cb=CALLBACK(emit);t=time.monotonic();ct_array,label_array=self.prepare_packet(inp);self.lib.search932(ct_array,label_array,len(labels),integers(fixed),domain,None,0,lo,hi,cap,cb,st);elapsed=time.monotonic()-t
  assert not errors,errors
  stats=dict(zip(['tested','bank_reject','pruned_nodes','complete_legal','unused4','decoded_letters','decoder_calls','capped','dfs_nodes','unused9'],map(int,st)))
  assert stats['capped']or stats['tested']==hi-lo,('ENUMERATION_COUNT',stats,lo,hi,total)
  depths=None
  if hasattr(self.lib,'depths936_get'):
   ds=(C.c_uint64*1028)();self.lib.depths936_get(ds);depths={str(i):int(x)for i,x in enumerate(ds)if x}
  return dict(seconds=elapsed,expected_words=total,lo=lo,hi=hi,stats=stats,hits=hits,depths=depths)
def signature(hits):return sorted((digest(h['key']),digest(h['plaintext']))for h in hits)
