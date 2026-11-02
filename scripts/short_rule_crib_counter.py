"""Independent literal-deck full-key re-counter for stage5, no word-count shortcut."""
from short_rule_crib_common import *
import short_rule_crib_check as physical
class Counter:
 def __init__(self):
  self.lib=C.CDLL(str(G/'counter923.dylib'));self.current=None;P=C.c_void_p
  self.lib.initind923.argtypes=[C.c_int,C.c_int];self.lib.warmcheck919.argtypes=[P,P,C.c_int,P];self.lib.countind923.argtypes=[P,P,P,C.c_int,C.c_int,C.c_double,P]
 def init(self,A,rule):
  if self.current!=(A,rule):self.lib.initind923(A,RULES.index(rule));self.current=(A,rule)
 def labels(self,cipher,A,crib):
  out=np.empty(720*6806*3,np.int32);ca=arr(sum(cipher,[]));ka=arr(known(crib));n=self.lib.warmcheck919(ptr(ca),ptr(ka),A,ptr(out));return out[:3*n].reshape(-1,3).copy()
 def count(self,cipher,A,rule,kn,labels,domain=None,cap=120):
  self.init(A,rule);ca=arr(sum(cipher,[]));ka=arr(kn);ls=arr(labels).reshape(-1,3);stats=np.zeros(4,np.uint64);t=time.monotonic();n=self.lib.countind923(ptr(ca),ptr(ka),ptr(ls),len(ls),domain or A,cap,ptr(stats));expected=sum(routewords(domain or A,int(r))for r,_,_ in ls);assert bool(stats[2])or int(stats[0])==expected
  return dict(independent_label_count=len(ls),independent_keys=int(stats[1]),expected_words=expected,tested_words=int(stats[0]),exhaustive=not bool(stats[2]),seconds=time.monotonic()-t,implementation='Independent physical deck updates and rule expansion; sorted-value enumeration plus explicit stable-order check')
 def zero(self,cipher,A,rule,crib):
  ls=self.labels(cipher,A,crib);r=self.count(cipher,A,rule,known(crib),ls);assert r['exhaustive']and r['independent_keys']==0;return r

def precheck():
 checkpoint('independent_counter_precheck_before');t=time.monotonic();counter=Counter();build=read(R/'BUILD.json');rows=[]
 labels=arr([(r,m,o)for r in range(720)for m in range(1,3)for o in range(3)])
 for rule in RULES:
  if build[rule]['build']!='PASS':continue
  for A in[27,30]:
   rng=random.Random(923002000+A+RULES.index(rule)*100);pt=[[rng.randrange(A)for _ in range(n)]for n in L];k=dict(A=A,w=[0,1,0,1,1,0],mul=2,off=1);cipher=physical.physical(pt,k,rule);r=counter.count(cipher,A,rule,known(pt[0][:6]),labels,domain=2);expected=next(r for r in build[rule]['toys']if r['A']==A);assert r['independent_keys']==len(expected['independent_keys'])and r['tested_words']==384 and r['exhaustive'];rows.append(dict(rule=rule,A=A,**r))
 write(R/'INDEPENDENT_COUNTER_PRECHECK.json',dict(passed=True,rows=rows,total_tuples=sum(r['tested_words']for r in rows),separate_from_production=True));charge('independent_counter_build_and_precheck',time.monotonic()-t+3,compile_allowance_seconds=3);checkpoint('independent_counter_precheck_complete',passed=True)
if __name__=='__main__':precheck()
