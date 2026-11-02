from b2_repair941_common import *
import ctypes as C
P=C.c_void_p
CALLBACK=C.CFUNCTYPE(None,P,C.c_int,C.c_int,P,C.c_double)
class Repair:
 def __init__(self,e,mode):
  self.e=e;self.mode=mode;self.n=e.Native();old=self.n.lib
  self.n.lib=C.CDLL(str(G/f'{mode}.dylib'));self.n.current=None
  for name in ['init898','labels898','search898','eval898','limitsearch898','wordmodel904','wordstats904']:getattr(self.n.lib,name).argtypes=getattr(old,name).argtypes
  self.n.lib.receiver_set918.argtypes=[P];self.n.init(27)
 def ceiling(self,ceiling):
  e=self.e;m=e.models(27);ws=list(m['counts']);lengths=arr(e,[len(w) for w in ws]);starts=arr(e,[0]+list(e.np.cumsum(lengths))[:-1]);chars=arr(e,[e.alphabet(27).index(c) for w in ws for c in w]);cost=arr(e,[math.log((m['total']+.1*(m['V']+1))/(m['counts'][w]+.1)) for w in ws],e.np.float64)
  self.n.lib.wordmodel904(ptr(chars),ptr(starts),ptr(lengths),ptr(cost),len(ws),m['unknown_cost'],2.,ceiling)
 def search(self,cipher,fixed,labels=None,floor=None,ceiling=None,strict=True):
  e=self.e;n=self.n;base=e.read(e.D917/'generated/pins/904/CALIBRATION.json')['rules']['27']
  floor=base['ngram_floor'] if floor is None else floor;ceiling=base['word_ceiling'] if ceiling is None else ceiling
  self.ceiling(ceiling);labels=n.labels(cipher,27)[0] if labels is None else arr(e,labels)
  c=arr(e,sum(cipher,[]));f=arr(e,fixed);lp=e.models(27)['lp'];best=arr(e,[-1]*8);plain=arr(e,[-1]*1027);score=C.c_double();mc=C.c_int();stats=e.np.zeros(4,e.np.uint64)
  keys={};texts={};decisions={};errors=[];calls=0;self.last_legal={}
  def receive(w,m,o,p,sc):
   nonlocal calls
   try:
    calls+=1;k=tuple(C.cast(w,C.POINTER(C.c_int))[:6])+(int(m),int(o));raw=C.string_at(p,1027*4);h=hashlib.sha256(raw).hexdigest()
    self.last_legal[k]=h
    if h not in decisions:
     pt=packet(C.cast(p,C.POINTER(C.c_int))[:1027]);ff=e.features_v3(pt,27)
     decisions[h]=e.accepts_v3(ff,e.RULE,27) if strict else ff['score']>=floor and ff['unigram_cost']+2*ff['oov_chars']<=ceiling
    if decisions[h]:keys[k]=h;texts[h]=raw
   except BaseException as err:errors.append(repr(err))
  cb=CALLBACK(receive);n.lib.receiver_set918(cb);n.lib.limitsearch898(1200.);t=time.monotonic()
  try:n.lib.search898(ptr(c),None,ptr(f),ptr(labels),len(labels),ptr(lp),-1e300 if self.mode=='R_OFF' else floor,ptr(best),ptr(plain),C.byref(score),ptr(stats),C.byref(mc))
  finally:n.lib.receiver_set918(None)
  assert not errors,errors;assert not stats[3],'SEARCH_CAPPED'
  return keys,texts,dict(seconds=time.monotonic()-t,tested_words=int(stats[0]),legal_survivors=int(stats[1]),callbacks=calls,capped=bool(stats[3]))
 def evaluate(self,cipher,k,floor,ceiling):
  e=self.e;self.ceiling(ceiling);c=arr(e,sum(cipher,[]));w=arr(e,k[:6]);lp=e.models(27)['lp'];plain=e.np.full(1027,-1,e.np.int32);score=C.c_double();matched=C.c_int()
  ok=self.n.lib.eval898(ptr(c),None,ptr(w),k[6],k[7],ptr(lp),-1e300 if self.mode=='R_OFF' else floor,ptr(plain),C.byref(score),C.byref(matched))
  return bool(ok),packet(plain.tolist()) if ok else None,dict(score=score.value,matched=matched.value)
