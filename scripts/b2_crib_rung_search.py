"""Input-only exhaustive solver. No source generation or answer-file reads."""
from b2_crib_rung_common import *
import itertools,functools
CALLBACK=C.CFUNCTYPE(None,C.POINTER(C.c_int),C.POINTER(C.c_int))
class Native:
 def __init__(self):
  self.lib=C.CDLL(str(G/'search919.dylib'));self.current=None;P=C.c_void_p
  for n,args in [('init898',[C.c_int]),('labels919',[P,P,P,P]),('search919',[P,P,P,C.c_int,P,C.c_int,C.c_double,CALLBACK,P]),('eval919',[P,P,P,C.c_int,P,C.c_int,C.c_int,P])]:getattr(self.lib,n).argtypes=args
 def init(self,A):
  if A!=self.current:self.lib.init898(A);self.current=A
 def search(self,cipher,A,known=None,offsetword=None,cap=120.):
  self.init(A);c=arr(sum(cipher,[]));kn=arr(known) if known is not None else None;ow=arr(offsetword) if offsetword is not None else None
  out=np.empty(720*6806*3,np.int32);st=np.zeros(3,np.uint64);t=time.monotonic();nl=self.lib.labels919(ptr(c),ptr(kn),ptr(out),ptr(st));labels=out[:3*nl].reshape(-1,3).copy();lt=time.monotonic()-t;hits=[]
  @CALLBACK
  def emit(k,p):hits.append(dict(key=dict(A=A,w=list(k[:6]),mul=k[6],off=k[7]),plaintext=split(list(p[:1027]))))
  stats=np.zeros(3,np.uint64);self.lib.search919(ptr(c),ptr(kn),ptr(ow),len(ow) if ow is not None else 0,ptr(labels),nl,max(0.,cap-lt),emit,ptr(stats));secs=time.monotonic()-t
  expected=sum(routewords(A,int(r)) for r,_,_ in labels);assert bool(stats[2]) or int(stats[0])==expected
  return dict(A=A,seconds=secs,label_seconds=lt,labels=labels.tolist(),label_stats=st.tolist(),expected_words=expected,tested_words=int(stats[0]),capped=bool(stats[2]),count=len(hits),hits=hits)
ROUTES=list(itertools.permutations(range(6)))
@functools.lru_cache(None)
def routewords(A,r):return math.comb(A+5-sum(a>b for a,b in zip(ROUTES[r],ROUTES[r][1:])),6)
def known(crib,shape='OPEN',length=None):
 n=len(crib) if length is None else length;out=[-1]*1027
 bodies=[0] if shape=='OPEN' else [b for b in range(9) if b==0 or n<= (24 if b<3 else 2)]
 for b in bodies:out[OFF[b]:OFF[b]+n]=crib[:n]
 return out

def run(stage):
 checkpoint(stage+'_search_before');t=time.monotonic();manifest=read(G/f'{stage}_INPUTS.json');native=Native();sealed=[]
 for row in manifest:
  op=G/f'{stage}_outputs/{row["case"]}.json'
  assert not op.exists(),'Never overwrite sealed outputs'
  q=read(G/row['path']);out=[]
  for h in q['searches']:
   # Prefix nesting: a completed six-character search certifies every longer
   # prefix exactly by filtering its exhaustive full-key/full-decode hit list.
   if used()+time.monotonic()-t>2470:raise RuntimeError('GLOBAL_MACHINE_RESERVE')
   result=native.search(q['ciphertext'],h.get('A',q['A']),known=h.get('known'),offsetword=h.get('offsetword'),cap=h.get('cap',120.))
   result.update(id=h['id'],input_sha256=digest(h));out.append(result)
   print(q['case'],h['id'],'keys',result['count'],'words',result['tested_words'],'seconds',round(result['seconds'],3),'capped',result['capped'],flush=True)
  obj=dict(case=q['case'],input_sha256=sha(G/row['path']),searches=out);write(op,obj);sealed.append(dict(case=q['case'],sha256=sha(op),search_count=len(out)))
  write(R/f'{stage.upper()}_PROGRESS.json',dict(sealed=sealed,partial=True))
 write(R/f'{stage.upper()}_SEAL.json',dict(outputs=sealed,manifest_sha256=sha(G/f'{stage}_INPUTS.json'),all_outputs_sealed_before_answers=True,seconds=time.monotonic()-t))
 charge(stage+'_input_only_search',time.monotonic()-t);checkpoint(stage+'_outputs_sealed',records=len(sealed))
if __name__=='__main__':run(sys.argv[1])
