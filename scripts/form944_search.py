"""Exact grouped union search and independent warmup/physical recount helpers."""
from form944_common import *
from form944_menu import group_menu
import form944_physical as physical
def search_menu(native,cipher,A,rule,entries,cap=120):
 start=time.monotonic();groups=group_menu(entries);results=[];entry_map={e['id']:e for e in entries};admitted=[]
 encoded={e['id']:[(b,sequence(p,A)) for b,p in enumerate(e['prefixes']) if p is not None] for e in entries}
 for gi,group in enumerate(groups):
  z=native.search(cipher,A,rule,group['known'],cap);z['group']=gi;z['entry_ids']=group['entries'];matches=[]
  match_cache={}
  for hit in z['hits']:
   text=hit['plaintext'];signature=tuple(sum(text,[]))
   if signature not in match_cache:
    match_cache[signature]=[eid for eid in group['entries'] if all(text[b][:len(s)]==s for b,s in encoded[eid])]
   for eid in match_cache[signature]:
    admitted.append(dict(entry_id=eid,**hit));matches.append(eid)
  z['matching_entry_ids']=matches;results.append(z)
 return dict(groups=results,admitted=admitted,entry_count=len(entries),group_count=len(groups),caps=sum(z['capped'] for z in results),tested_words=sum(z['tested_words'] for z in results),superset_keys=sum(z['count'] for z in results),admitted_keys=len(admitted),seconds=time.monotonic()-start,native_seconds=sum(z['seconds'] for z in results))

class Counter:
 def __init__(self):
  self.lib=C.CDLL(str(G/'counter.dylib'));P=C.c_void_p;self.lib.warmcheck919.argtypes=[P,P,C.c_int,P];self.lib.initind923.argtypes=[C.c_int,C.c_int];self.lib.countind923.argtypes=[P,P,P,C.c_int,C.c_int,C.c_double,P];self.current=None
 def warm(self,cipher,A,kn):
  ca=arr(sum(cipher,[]));ka=arr(kn);out=np.empty(720*6806*3,np.int32);n=self.lib.warmcheck919(ptr(ca),ptr(ka),A,ptr(out));return out[:3*n].reshape(-1,3).tolist()
 def count(self,cipher,A,rule,kn,labels,cap=120,domain=None):
  if self.current!=(A,rule):self.lib.initind923(A,RULES.index(rule));self.current=(A,rule)
  ca=arr(sum(cipher,[]));ka=arr(kn);la=arr(labels);st=np.zeros(4,np.uint64);rc=self.lib.countind923(ptr(ca),ptr(ka),ptr(la),len(labels),domain or A,cap,ptr(st));return dict(keys=int(st[1]),tested_words=int(st[0]),capped=bool(st[2]),raw_leaves=int(st[3]))

def subset_controls():
 """Exercise arbitrary per-body cribs including negative/missing positions."""
 clock('stage3_union_controls_before');t=time.monotonic();n=Native();counter=Counter();rows=[]
 for ri,rule in enumerate(RULES):
  for A in [27,30]:
   k=dict(A=A,w=[0,1,0,1,1,0],mul=2,off=1);rng=random.Random(944120000+ri*100+A);pt=[[rng.randrange(A) for _ in range(n0)] for n0 in L];cipher=physical.physical(pt,k,rule);kn=[-1]*1027
   for b in [0,1,4,8]:kn[OFF[b]:OFF[b]+12]=pt[b][:12]
   assert n.evaluate(cipher,k,rule,kn)==pt
   prod=[];ind=[]
   for w in itertools.product(range(2),repeat=6):
    for mul in [1,2]:
     for off in [0,1]:
      kk=dict(A=A,w=list(w),mul=mul,off=off);p=n.evaluate(cipher,kk,rule,kn);q=physical.decode(cipher,kk,rule,kn);assert p==q
      if p is not None:prod.append(kk)
      if q is not None:ind.append(kk)
   assert prod==ind and k in prod
   labels,_=n.labels(cipher,A,rule,kn);ls=counter.warm(cipher,A,kn);assert labels.tolist()==ls
   # Count full reduced-word catalogue under the warmup labels, not only
   # the multiplier/offset subset above; both counters keep the same domain.
   cc=counter.count(cipher,A,rule,kn,ls,domain=2);expected=0
   for r,m,o in ls:
    for w in itertools.product(range(2),repeat=6):
     if tuple(sorted(range(6),key=lambda j:(w[j],j)))==ROUTES[r]:
      expected+=physical.decode(cipher,dict(A=A,w=list(w),mul=m,off=o),rule,kn) is not None
   assert not cc['capped'] and cc['keys']==expected
   rows.append(dict(rule=rule,A=A,complete_catalogue=256,keys=len(prod),warmup_labels=len(ls),counter=cc,passed=True))
 write(R/'UNION_CONTROLS.json',dict(passed=True,rows=rows));charge('stage3_union_independent_controls',time.monotonic()-t);clock('stage3_union_controls_complete',checks=len(rows))
if __name__=='__main__':subset_controls()
