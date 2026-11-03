"""Input-only framed engine and independent physical wrappers."""
from dnam961_t2_framecommon import *
CALL=C.CFUNCTYPE(None,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int)
@functools.lru_cache(None)
def routecount(A,r,fixed):
 route=ROUTES[r]
 @functools.lru_cache(None)
 def count(d,low):
  if d==6:return 1
  j=route[d];lower=low+int(d>0 and route[d-1]>j);vals=[fixed[j]]if fixed[j]>=0 else range(lower,A)
  return sum(count(d+1,x)for x in vals if lower<=x<A)
 return count(0,0)
def words(A,labels,fixed):return sum(routecount(A,r,tuple(fixed))for r,m,o in labels)
def choices(v):
 n=len(v['groups'])
 if v['offsets']=='common':return[(i,)*n for i in range(2)]
 if v['offsets']=='independent':return list(itertools.product(range(2),repeat=n))
 return[(0,)*n]
class Independent:
 def __init__(self):
  self.lib=C.CDLL(str(G/'independent.dylib'));P=C.c_void_p;self.lib.config950.argtypes=[C.c_int,P];self.lib.physical950.argtypes=[C.c_int,C.c_int,P,P,P,C.c_int,P,P]
 def run(self,packet,k,rule,v,advance=None,decrypt=False):
  seq=segments(packet,v);ls=list(map(len,seq));self.lib.config950(len(seq),arr(ls));out=(C.c_int*sum(ls))();depth=(C.c_int*len(ls))();a=advance or(0,)*len(ls)
  ok=self.lib.physical950(27,RULES.index(rule),arr(sum(seq,[])),arr(k),arr(a),int(decrypt),out,depth);flat=list(out);sp=[];at=0
  for n in ls:sp.append(flat[at:at+n]);at+=n
  return(unsegments(sp,v)if ok else None,list(depth))
 def alternatives(self,packet,k,rule,v):
  if v['offsets']!='independent':
   ans=[]
   for a in choices(v):
    pt,d=self.run(packet,k,rule,v,a,True)
    if pt is not None:ans.append(dict(key=k,advance=list(a),plaintext=pt))
   return ans
  # Independent groups factor exactly. Check each binary advance in two calls,
  # retaining per-group valid decodes even when another group is illegal.
  seq=segments(packet,v);ls=list(map(len,seq));options=[[]for _ in seq]
  for a in [0,1]:
   self.lib.config950(len(ls),arr(ls));out=(C.c_int*sum(ls))();depth=(C.c_int*len(ls))();self.lib.physical950(27,RULES.index(rule),arr(sum(seq,[])),arr(k),arr([a]*len(ls)),1,out,depth);at=0
   for b,n in enumerate(ls):
    if depth[b]==n:options[b].append((a,list(out[at:at+n])))
    at+=n
  return[dict(key=k,advance=[x[0]for x in combo],plaintext=unsegments([x[1]for x in combo],v))for combo in itertools.product(*options)]
class Engine:
 def __init__(self,path=None):
  self.lib=C.CDLL(str(path or G/'engine.dylib'));P=C.c_void_p;self.lib.init932.argtypes=[C.c_int,C.c_int];self.lib.frame950.argtypes=[C.c_int,P,C.c_int];self.lib.labels898.argtypes=[P,P,P,P];self.lib.search932.argtypes=[P,P,C.c_int,P,C.c_int,P,C.c_int,C.c_uint64,C.c_uint64,C.c_double,CALL,P];self.lib.eval932.argtypes=[P,P,C.c_int,C.c_int,P,C.c_int,P];self.current=None
 def config(self,rule,v):
  if self.current!=rule:self.lib.init932(27,RULES.index(rule));self.current=rule
  lens=[sum(lengths(v)[b]for b in g)for g in v['groups']];self.lib.frame950(len(lens),arr(lens),{'zero':0,'common':1,'independent':2}[v['offsets']]);return lens
 def labels(self,ct,rule,v):
  self.config(rule,v);out=(C.c_int*(720*6806*3))();st=(C.c_uint64*3)();start=time.monotonic();n=self.lib.labels898(arr(sum(segments(ct,v),[])),None,out,st)
  return[list(out[3*i:3*i+3])for i in range(n)],dict(seconds=time.monotonic()-start,checks=int(st[0]),probes=int(st[1]))
 def search(self,ct,labels,rule,v,fixed=None,domain=27,cap=30,lo=0,hi=None):
  fixed=fixed or[-1]*6;ls=self.config(rule,v);total=words(domain,labels,fixed);hi=total if hi is None else min(total,hi);st=(C.c_uint64*10)();found=[]
  representatives=[]
  def emit(w,m,o,p,eq):
   found.append(list(C.cast(w,C.POINTER(C.c_int))[:6])+[m,o]);flat=list(C.cast(p,C.POINTER(C.c_int))[:sum(ls)]);parts=[];at=0
   for n in ls:parts.append(flat[at:at+n]);at+=n
   representatives.append(unsegments(parts,v))
  cb=CALL(emit);start=time.monotonic();self.lib.search932(arr(sum(segments(ct,v),[])),arr([x for row in labels for x in row]),len(labels),arr(fixed),domain,None,0,lo,hi,cap,cb,st);secs=time.monotonic()-start
  stats=dict(zip(['tested','rejected','pruned','legal','unused','letters','calls','capped','nodes','unused9'],map(int,st)))
  assert stats['capped']or stats['tested']==hi-lo,(stats,total)
  indep=Independent();hits=[]
  for k,rep in zip(found,representatives):
   alternatives=indep.alternatives(ct,k,rule,v);assert any(h['plaintext']==rep for h in alternatives),'NATIVE_PLAINTEXT_DISAGREES';hits.extend(alternatives)
  assert len({tuple(x)for x in found})==len(found),'DUPLICATE_EMITTED_WORD'
  assert all(any(h['key']==k for h in hits)for k in found),'ENGINE_EXTRA_KEY'
  depths=(C.c_uint64*1037)();self.lib.depths936_get(depths)
  return dict(seconds=secs,total=total,lo=lo,hi=hi,stats=stats,hits=hits,depth_histogram={str(i):int(d)for i,d in enumerate(depths)if d})
def signature(hits):return sorted((tuple(h['key']),tuple(h['advance']),digest(h['plaintext']))for h in hits)
