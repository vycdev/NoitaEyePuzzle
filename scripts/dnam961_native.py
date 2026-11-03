"""Input-only search bridge. Every nominal layout parameter remains paid."""
from dnam961_common import *
from dnam961_layouts import route,parameters,base,deck,renaming
import functools,random,collections
IDS=['ROW_MAJOR','COL5_WORD','REVERSE6','BOUST6','KEYCOL6','KEYWORD_FIRST','PILE_DEAL']
@functools.lru_cache(None)
def routecount(A,r,fixed):
 c=ROUTES[r]
 @functools.lru_cache(None)
 def n(d,low):
  if d==6:return 1
  j=c[d];lower=low+int(d>0 and c[d-1]>j)
  return sum(n(d+1,x)for x in ([fixed[j]]if fixed[j]>=0 else range(lower,A))if lower<=x<A)
 return n(0,0)
def words(A,labels,fixed):return sum(routecount(A,r,tuple(fixed))for r,m,o in labels)
def key(seed,A):
 rng=random.Random(seed);return[rng.randrange(A)for _ in range(6)]+[rng.randrange(1,83),rng.randrange(83)]
def qclasses(name):
 # Only literal all-word deck aliases removed. Multiplicity stays in receipts.
 groups={}
 for q in parameters(name):
  sig=tuple(route(name,[0,1,2,3,4,5],q));groups.setdefault(sig,[]).append(list(q))
 return[dict(q=qs[0],multiplicity=len(qs),aliases=qs)for sig,qs in groups.items()]
class Physical:
 def __init__(self):self.reference=Independent(G/'independent.dylib')
 def h(self,k,name,q):return renaming(base(k[:6],k[6],k[7]),deck(name,k[:6],q,k[6],k[7]))if name!='BASE'else list(range(83))
 def encrypt(self,A,rule,pt,k,name,q):
  ct=self.reference.encrypt(A,rule,pt,k);h=self.h(k,name,q);return[[h[x]for x in b]for b in ct]
 def decode(self,A,rule,ct,k,name,q):
  h=self.h(k,name,q);ih=[h.index(x)for x in range(83)];pt,depth=self.reference.decode(A,rule,[[ih[x]for x in b]for b in ct],k);return(split(pt)if pt is not None else None,depth)
class LayoutEngine:
 def __init__(self,A,path=None,grouped=False):
  self.grouped=grouped
  self.A=A;self.lib=C.CDLL(str(path or G/f'engine{A}.dylib'));P=C.c_void_p;self.current=None
  self.lib.init932.argtypes=[C.c_int,C.c_int];self.lib.layout961.argtypes=[C.c_int,P];self.lib.route961.argtypes=[C.c_int,P];self.lib.expand932.argtypes=[P,C.c_int,C.c_int,P,P];self.lib.labels898.argtypes=[P,P,P,P];self.lib.search932.argtypes=[P,P,C.c_int,P,C.c_int,P,C.c_int,C.c_uint64,C.c_uint64,C.c_double,EMIT,P];self.lib.depth961_get.argtypes=[P];self.lib.eval932.argtypes=[P,P,C.c_int,C.c_int,P,C.c_int,P]
 def config(self,rule,name,q=()):
  if self.current!=rule:self.lib.init932(self.A,RULES.index(rule));self.current=rule
  self.lib.layout961(IDS.index(name)if name!='BASE'else-1,arr(list(q)+[0]*(3-len(q))))
 def labels(self,ct,rule,name,q=()):
  self.config(rule,name,q);out=(C.c_int*(720*6806*3))();st=(C.c_uint64*3)();t=time.monotonic();n=self.lib.labels898(arr(sum(ct,[])),None,out,st)
  return[list(out[3*i:3*i+3])for i in range(n)],dict(seconds=time.monotonic()-t,checks=int(st[0]),probes=int(st[1]),tests=int(st[2]))
 def one(self,ct,labels,rule,name,q=(),fixed=None,domain=None,cap=60,lo=0,hi=None):
  self.config(rule,name,q);fixed=fixed or[-1]*6;domain=domain or self.A;total=words(domain,labels,fixed);hi=total if hi is None else min(hi,total);st=(C.c_uint64*10)();hits=[];errors=[];groups={}
  def emit(w,m,o,p,eq):
   try:
    kk=list(C.cast(w,C.POINTER(C.c_int))[:6])+[m,o]
    if self.grouped:
     from dnam961_groups import physical_class
     sig=physical_class(rule,name,q,kk)
     if sig in groups:groups[sig]['group_keys'].append(kk)
     else:
      h=dict(key=kk,q=list(q),plaintext=split(list(C.cast(p,C.POINTER(C.c_int))[:1027])),group_keys=[kk]);groups[sig]=h;hits.append(h)
    else:hits.append(dict(key=kk,q=list(q),plaintext=split(list(C.cast(p,C.POINTER(C.c_int))[:1027]))))
   except BaseException as ex:errors.append(repr(ex))
  cb=EMIT(emit);t=time.monotonic();self.lib.search932(arr(sum(ct,[])),arr(sum(labels,[])),len(labels),arr(fixed),domain,None,0,lo,hi,cap,cb,st);seconds=time.monotonic()-t;bd=(C.c_int*9)();self.lib.depth961_get(bd)
  assert not errors,errors
  assert st[7]or st[0]==hi-lo,('COVERAGE_ERROR',list(st),lo,hi)
  if self.grouped:
   for h in hits:h['key']=min(h['group_keys'])
   assert sum(len(h['group_keys'])for h in hits)==st[3],'EMISSION_COUNT'
  else:assert len(hits)==st[3],'EMISSION_COUNT'
  return dict(seconds=seconds,total=total,lo=lo,hi=hi,stats=list(st),capped=bool(st[7]),hits=hits,body_depths=list(bd))
 def search(self,ct,rule,name,fixed=None,cap=60,domain=None):
  fixed=fixed or[-1]*6;domain=domain or self.A;start=time.monotonic();rows=[];hits=[];total=fulltotal=covered=0;bd=[0]*9;capped=False;cens=[];calls=[]
  for par in qclasses(name)if name!='BASE'else[dict(q=[],multiplicity=1,aliases=[[]])]:
   q=par['q'];labels,ls=self.labels(ct,rule,name,q);n=words(domain,labels,fixed);full=words(domain,labels,[-1]*6);total+=n;fulltotal+=full;cens.append(dict(**par,labels=labels,total=n,fulltotal=full,label_stats=ls))
  for entry in cens:
   if not entry['total']:continue
   remaining=cap-(time.monotonic()-start)
   if remaining<=0:capped=True;break
   out=self.one(ct,entry['labels'],rule,name,entry['q'],fixed,domain,remaining);covered+=out['stats'][0];hits+=out['hits'];bd=[max(x,y)for x,y in zip(bd,out['body_depths'])];rows.append(dict(q=entry['q'],total=entry['total'],stats=out['stats'],seconds=out['seconds']))
   if out['capped']:capped=True;break
  # Explicit counters include warmup-only empty cells.
  return dict(seconds=time.monotonic()-start,total=total,fulltotal=fulltotal,covered=covered,capped=capped,hits=hits,body_depths=bd,census=cens,production_calls=len(rows),entries=rows)
def signature(hits):return sorted((tuple(h['key']),tuple(h.get('q',[])),digest(h['plaintext']))for h in hits)
