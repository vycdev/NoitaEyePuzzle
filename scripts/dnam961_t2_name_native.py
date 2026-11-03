from dnam961_t2_namecommon import *
CALL=C.CFUNCTYPE(None,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int)
class Independent:
 def __init__(self):
  self.lib=C.CDLL(str(G/'independent.dylib'));P=C.c_void_p
  self.lib.decode949.argtypes=[C.c_int,C.c_int,P,P,P,P];self.lib.encrypt949.argtypes=[C.c_int,C.c_int,P,P,P]
 def encrypt(self,pt,w,h,rule):
  out=(C.c_int*1027)();self.lib.encrypt949(27,RULES.index(rule),arr(sum(pt,[])),arr(w[:6]+[1,0]),out);return split([h[x]for x in out])
 def decode(self,ct,w,h,rule):
  inv=[h.index(x)for x in range(83)];out=(C.c_int*1027)();depth=(C.c_int*9)();ok=self.lib.decode949(27,RULES.index(rule),arr([inv[x]for x in sum(ct,[])]),arr(w[:6]+[1,0]),out,depth);return(split(list(out))if ok else None,list(depth))
class Engine:
 def __init__(self):
  self.lib=C.CDLL(str(G/'engine.dylib'));P=C.c_void_p;self.current=None
  self.lib.init932.argtypes=[C.c_int,C.c_int];self.lib.labels898.argtypes=[P,P,P,P];self.lib.search932.argtypes=[P,P,C.c_int,P,C.c_int,P,C.c_int,C.c_uint64,C.c_uint64,C.c_double,CALL,P];self.lib.depth951_get.argtypes=[P]
 def init(self,rule):
  if self.current!=rule:self.lib.init932(27,RULES.index(rule));self.current=rule
 def labels(self,canonical,rule):
  self.init(rule);out=(C.c_int*(720*3))();st=(C.c_uint64*3)();n=self.lib.labels898(arr(sum(canonical,[])),None,out,st)
  return[list(out[3*i:3*i+3])for i in range(n)]
 def one(self,canonical,labels,rule,fixed,domain=27,cap=30,lo=0,hi=None):
  self.init(rule);total=words(domain,labels,fixed);hi=total if hi is None else min(total,hi);st=(C.c_uint64*10)();hits=[];errors=[]
  def emit(w,m,o,p,eq):
   try:hits.append(dict(word=list(C.cast(w,C.POINTER(C.c_int))[:6]),plaintext=split(list(C.cast(p,C.POINTER(C.c_int))[:1027]))))
   except BaseException as x:errors.append(repr(x))
  cb=CALL(emit);start=time.monotonic();self.lib.search932(arr(sum(canonical,[])),arr(sum(labels,[])),len(labels),arr(fixed),domain,None,0,lo,hi,cap,cb,st);secs=time.monotonic()-start;depth=(C.c_int*9)();self.lib.depth951_get(depth)
  assert not errors,errors
  stats=dict(zip(['tested','rejected','pruned','legal','unused4','letters','calls','capped','nodes','unused9'],map(int,st)));assert stats['capped']or stats['tested']==hi-lo,(stats,total)
  return dict(total=total,lo=lo,hi=hi,seconds=secs,stats=stats,hits=hits,body_depths=list(depth))
 def search(self,ct,rule,family,fixed=None,cap=30,domain=27):
  fixed=fixed or[-1]*6;start=time.monotonic();hits=[];rows=[];maxdepth=[0]*9;total=0;fulltotal=0;covered=0;capped=False;labelcount=0;menu=read(G/f'menu_{family}.json')
  # Materialize every fixed-h warmup census before timed whole-key search, charge all setup.
  entries=[]
  for n in menu:
   h=n['map'];inv=[h.index(x)for x in range(83)];canonical=[[inv[x]for x in b]for b in ct];labels=self.labels(canonical,rule);nwords=words(domain,labels,fixed);full=words(domain,labels,[-1]*6);entries.append((n,canonical,labels,nwords));total+=nwords;fulltotal+=full;labelcount+=len(labels)
  census_secs=time.monotonic()-start
  for n,canonical,labels,nwords in entries:
   remaining=cap-(time.monotonic()-start)
   if remaining<=0:capped=True;break
   if not nwords:continue
   result=self.one(canonical,labels,rule,fixed,domain=domain,cap=remaining);covered+=result['stats']['tested'];maxdepth=[max(a,b)for a,b in zip(maxdepth,result['body_depths'])]
   rows.append(dict(parameter=n['parameter'],labels=len(labels),total=nwords,stats=result['stats'],seconds=result['seconds']))
   for h in result['hits']:h.update(parameter=n['parameter'],map=n['map']);hits.append(h)
   if result['stats']['capped']:capped=True;break
  return dict(census=[dict(parameter=n['parameter'],routes=[r for r,m,o in labels],total=nwords)for n,canonical,labels,nwords in entries if labels],seconds=time.monotonic()-start,census_seconds=census_secs,total=total,fulltotal=fulltotal,covered=covered,labels=labelcount,namings=len(menu),completed_namings=len(menu)if not capped else None,capped=capped,hits=hits,body_depths=maxdepth,entries=rows)
class Free:
 def __init__(self):
  self.lib=C.CDLL(str(G/'free.dylib'));P=C.c_void_p
  self.lib.free951.argtypes=[C.c_int,C.c_int,C.c_int,C.c_int,P,P,P,C.c_double,C.c_uint64,C.c_int,P,P,P,P,P];self.lib.warm951.argtypes=[C.c_int,C.c_int,P,P];self.lib.invariants951.argtypes=[C.c_int,C.c_int,C.c_uint64,P]
 def run(self,ct,rule,cap=2,nodes=200000,domain=27,allowed=None,stop=True):
  w=(C.c_int*6)();q=(C.c_int*83)();pt=(C.c_int*1027)();st=(C.c_uint64*3)();depth=(C.c_int*9)();t=time.monotonic();status=self.lib.free951(RULES.index(rule),27,domain,9,arr(L),arr(sum(ct,[])),arr(sum(allowed,[]))if allowed else None,cap,nodes,int(stop),w,q,pt,st,depth)
  result=dict(status=['EMPTY','LEGAL','UNKNOWN'][status],nodes=int(st[0]),leaves=int(st[1]),capped=bool(st[2]),seconds=time.monotonic()-t,body_depths=list(depth))
  if st[1]:result.update(word=list(w),q=list(q),plaintext=split(list(pt)))
  return result
 def warm(self,ct):return bool(self.lib.warm951(27,9,arr(L),arr(sum(ct,[]))))
def naming_from_q(w,q):
 columns=sorted(range(6),key=lambda j:(w[j],j));route=[p for j in columns for p in range(j,83,6)];h=[-1]*83
 for c,site in enumerate(q):h[route[site]]=c
 assert sorted(h)==list(range(83));return h
