"""Input-only H3 enumerator. There is no opening/crib parameter."""
from h3_fullkey926_common import *
CALLBACK=C.CFUNCTYPE(None,P,C.c_int,C.c_int,P,C.c_double)
class Native:
 def __init__(self,pruned=True):
  self.pruned=pruned;self.lib=C.CDLL(str(G/'search926.dylib'));self.lib.init898.argtypes=[C.c_int];self.lib.init898(27)
  for n,args in [('labels898',[P,P,P,P]),('search898',[P,P,P,P,C.c_int,P,C.c_double,P,P,P,P,P]),('eval898',[P,P,P,C.c_int,C.c_int,P,C.c_double,P,P,P]),('limitsearch898',[C.c_double]),('domain926',[C.c_int]),('wordmodel904',[P,P,P,P,C.c_int,C.c_double,C.c_double,C.c_double]),('wordstats904',[P]),('receiver_set918',[CALLBACK]),('expand926',[P,C.c_int,C.c_int,P,P])]:getattr(self.lib,n).argtypes=args
  m=models(27);ws=list(m['counts']);lengths=arr([len(w) for w in ws]);starts=arr([0]+list(np.cumsum(lengths))[:-1]);chars=arr([alphabet(27).index(c) for w in ws for c in w]);cost=arr([math.log((m['total']+.1*(m['V']+1))/(m['counts'][w]+.1)) for w in ws],np.float64)
  self.lib.wordmodel904(ptr(chars),ptr(starts),ptr(lengths),ptr(cost),len(ws),m['unknown_cost'],2.,BASE['word_ceiling'] if pruned else 1e100)
 def labels(self,cipher):
  c=arr(sum(cipher,[]));out=np.empty(720*6806*3,np.int32);stats=np.zeros(3,np.uint64);t=time.monotonic();n=self.lib.labels898(ptr(c),None,ptr(out),ptr(stats))
  return out[:3*n].reshape(-1,3).copy(),dict(seconds=time.monotonic()-t,label_candidates=n,route_affine_checks=int(stats[0]),bank_probes=int(stats[1]),unique_warmup_tests=int(stats[2]))
 def expand(self,k):
  w=arr(k['w']);deck=np.empty(83,np.int32);actions=np.empty(27*83,np.int32);self.lib.expand926(ptr(w),k['mul'],k['off'],ptr(deck),ptr(actions));return dict(deck=deck.tolist(),read=[83*a//27 for a in range(27)],S=[(p+1)%83 for p in range(83)],actions=actions.reshape(27,83).tolist())
 def evaluate(self,cipher,k):
  c=arr(sum(cipher,[]));w=arr(k['w']);pt=np.full(1027,-1,np.int32);score=C.c_double();matched=C.c_int();lp=models(27)['lp'] if self.pruned else None
  ok=self.lib.eval898(ptr(c),None,ptr(w),k['mul'],k['off'],ptr(lp),BASE['ngram_floor'] if self.pruned else -1e100,ptr(pt),C.byref(score),C.byref(matched))
  return split(pt.tolist()) if ok else None
 def search(self,cipher,fixed,labels=None,domain=27,cap=1200):
  if labels is None:labels,_=self.labels(cipher)
  labels=arr(labels).reshape(-1,3);c=arr(sum(cipher,[]));f=arr(fixed);lp=models(27)['lp'] if self.pruned else None;keyout=np.full(8,-1,np.int32);plain=np.full(1027,-1,np.int32);score=C.c_double();stats=np.zeros(4,np.uint64);mc=C.c_int();hits=[];errors=[]
  def receive(w,mul,off,pt,sc):
   try:
    word=np.ctypeslib.as_array(C.cast(w,C.POINTER(C.c_int)),shape=(6,)).tolist();flat=np.ctypeslib.as_array(C.cast(pt,C.POINTER(C.c_int)),shape=(1027,)).tolist();body=split(flat);features=features_v3(body,27)
    if self.pruned:assert abs(features['score']-sc)<1e-7
    hits.append(dict(key=dict(A=27,w=word,mul=mul,off=off),plaintext=body,score=features['score'],features=features,accepted=accepts_v3(features,RULE,27)))
   except BaseException as e:errors.append(repr(e))
  cb=CALLBACK(receive);self.lib.receiver_set918(cb);self.lib.limitsearch898(cap);self.lib.domain926(domain);t=time.monotonic()
  try:self.lib.search898(ptr(c),None,ptr(f),ptr(labels),len(labels),ptr(lp),BASE['ngram_floor'] if self.pruned else -1e100,ptr(keyout),ptr(plain),C.byref(score),ptr(stats),C.byref(mc))
  finally:self.lib.receiver_set918(CALLBACK())
  if errors:raise RuntimeError(errors)
  elapsed=time.monotonic()-t;extra=np.zeros(2,np.uint64);self.lib.wordstats904(ptr(extra));expected=countwords(labels,fixed,domain)
  assert bool(stats[3]) or int(stats[0])==expected,('INCOMPLETE_ENUMERATION',stats.tolist(),expected)
  hits.sort(key=lambda h:(h['key']['w'],h['key']['mul'],h['key']['off']))
  return dict(tested_words=int(stats[0]),expected_words=expected,capped=bool(stats[3]),base_survivors=int(stats[1]),seconds=elapsed,word_prunes=int(extra[0]),hits=hits)
