"""Fresh controls, independent physical finite catalogue, and closeout recount."""
from h3_fullkey926_native import *
import h3_fullkey926_physical as physical
def encrypt(pt,k):
 out=[]
 for text in pt:
  deck=k['deck'][:];body=[]
  for t,a in enumerate(text):
   body.append(deck[k['read'][(a+sum(x+1 for x in text[max(0,t-3):t]))%27]])
   pull=k['S'] if t<3 else k['actions'][text[t-3]];deck=[deck[p] for p in pull]
  out.append(body)
 return out
def finalize(cipher,candidate):
 k=candidate['key'];pt=candidate['plaintext']
 legal=k['A']==27 and len(k['w'])==6 and all(0<=x<27 for x in k['w']) and 1<=k['mul']<83 and 0<=k['off']<83
 exact=legal and physical.physical(pt,k,'H3')==cipher and physical.decode(cipher,k,'H3')==pt
 f=features_v3(pt,27)
 return dict(legal_physical=exact,readable=exact and accepts_v3(f,RULE,27),features=f)
class Counter:
 def __init__(self):
  self.lib=C.CDLL(str(G/'counter926.dylib'));self.lib.initind923.argtypes=[C.c_int,C.c_int];self.lib.initind923(27,2)
  self.cbtype=C.CFUNCTYPE(None,P,C.c_int,C.c_int,P);self.lib.count926.argtypes=[P,P,C.c_int,C.c_int,P,self.cbtype,P];self.lib.warmcheck919.argtypes=[P,P,C.c_int,P]
 def labels(self,cipher):
  ca=arr(sum(cipher,[]));out=np.empty(720*6806*3,np.int32);n=self.lib.warmcheck919(ptr(ca),None,27,ptr(out));return out[:3*n].reshape(-1,3).copy()
 def count(self,cipher,labels,fixed,domain):
  c=arr(sum(cipher,[]));ls=arr(labels).reshape(-1,3);f=arr(fixed);st=np.zeros(2,np.uint64);hits=[]
  def emit(w,m,o,pt):
   word=np.ctypeslib.as_array(C.cast(w,C.POINTER(C.c_int)),shape=(6,)).tolist();body=split(np.ctypeslib.as_array(C.cast(pt,C.POINTER(C.c_int)),shape=(1027,)).tolist());hits.append(dict(key=dict(A=27,w=word,mul=m,off=o),plaintext=body))
  self.lib.count926(ptr(c),ptr(ls),len(ls),domain,ptr(f),self.cbtype(emit),ptr(st));hits.sort(key=lambda x:(x['key']['w'],x['key']['mul'],x['key']['off']))
  return dict(tested_words=int(st[0]),hits=hits)
def signature(hits):return [dict(key=h['key'],plaintext_sha256=digest(h['plaintext']),decision=accepts_v3(features_v3(h['plaintext'],27),RULE,27)) for h in hits]
def controls():
 checkpoint('stage1_controls_before');t=time.monotonic();native=Native(False)
 # Load pure original expansion with its utilities mapped to owned paths.
 m=types.ModuleType('common896');m.__dict__.update(globals());sys.modules['common896']=m;ref=load('h3_reference926',ROOT/'results/marathon53_20261102/small896.py')
 rng=random.Random(926010000);rows=[]
 for i in range(16):
  k=key(926011000+i);pt=[[rng.randrange(27) for _ in range(n)] for n in L];params=dict(A=27,law='H3',word=k['w'],label_multiplier=k['mul'],label_offset=k['off'],counter=0,table=[])
  a=ref.expand(params);b=native.expand(k);d=physical.expand(k,'H3');assert all(a[f]==b[f]==d[f] for f in b)
  c=encrypt(pt,a);assert c==physical.physical(pt,k,'H3') and native.evaluate(c,k)==pt and physical.decode(c,k,'H3')==pt
  rows.append(dict(index=i,key_sha256=digest(k),plaintext_sha256=digest(pt),ciphertext_sha256=digest(c),characters=1027,passed=True))
 write(R/'CONTROLS.json',dict(label='PASS',fresh_keys=16,characters=16*1027,rows=rows));charge('stage1_controls',time.monotonic()-t);checkpoint('stage1_complete',controls=16)
def enumeration():
 checkpoint('stage2_before');t=time.monotonic();n=Native(False);counter=Counter();rng=random.Random(926020000)
 pt=[[rng.randrange(27) for _ in range(z)] for z in L];k=dict(A=27,w=[0,1,0,1,1,0],mul=2,off=1);c=physical.physical(pt,k,'H3');labels=arr([(r,m,o) for r in range(720) for m in [1,2] for o in range(3)])
 prod=n.search(c,[-1]*6,labels,domain=2);ind=counter.count(c,labels,[-1]*6,2);brute=[]
 for w in itertools.product(range(2),repeat=6):
  for m in [1,2]:
   for off in range(3):
    kk=dict(A=27,w=list(w),mul=m,off=off);p=physical.decode(c,kk,'H3')
    if p is not None:brute.append(dict(key=kk,plaintext=p))
 assert prod['tested_words']==ind['tested_words']==384 and signature(prod['hits'])==signature(ind['hits'])==signature(brute)
 assert any(h['key']==k and h['plaintext']==pt for h in prod['hits'])
 allcounts=[]
 for d in [2,3,4,27]:
  counts=[routecount(d,r,tuple([-1]*6)) for r in range(720)];assert sum(counts)==d**6
  assert all(counts[r]==math.comb(d+5-sum(a>b for a,b in zip(ROUTES[r],ROUTES[r][1:])),6) if d+5-sum(a>b for a,b in zip(ROUTES[r],ROUTES[r][1:]))>=6 else counts[r]==0 for r in range(720))
  if d<5:
   direct=collections.Counter(tuple(sorted(range(6),key=lambda j:(w[j],j))) for w in itertools.product(range(d),repeat=6));assert [direct[r] for r in ROUTES]==counts
  allcounts.append(dict(domain=d,words=sum(counts),counts_sha256=digest(counts)))
 # Full-width target API on a small label shard: all6 symbols unknown. Compare
 # independent physical enumerator at D2; target width27 exercised by stage3.
 r=ROUTES.index(tuple(sorted(range(6),key=lambda j:(k['w'][j],j))));ls=arr([[r,2,1]])
 p=n.search(c,[-1]*6,ls,domain=2);q=counter.count(c,ls,[-1]*6,2);assert p['tested_words']==q['tested_words'] and signature(p['hits'])==signature(q['hits'])
 # These faults go through the same finalizer used for real candidate grading.
 faults=[]
 altered=[x[:] for x in c];altered[0][6]=(altered[0][6]+1)%83
 shifted=physical.expand(k,'H3');shifted['read']=[(x+1)%83 for x in shifted['read']]
 wrong=physical.expand(k,'H2')
 for name,cipher in [('altered_ciphertext',altered),('off_by_one_reader',encrypt(pt,shifted)),('wrong_H3_expansion',encrypt(pt,wrong))]:
  f=finalize(cipher,dict(key=k,plaintext=pt));assert not f['legal_physical'] and not f['readable']
  pp=n.search(cipher,[-1]*6,labels,domain=2);qq=counter.count(cipher,labels,[-1]*6,2);assert signature(pp['hits'])==signature(qq['hits']) and pp['tested_words']==qq['tested_words']==384
  faults.append(dict(name=name,finalizer_detected_inconsistency=True,other_keys=len(pp['hits']),all_other_decisions_match=True,complete=True))
 out=dict(passed=True,reduced_nominal_keys=384,production_tested=prod['tested_words'],independent_tested=ind['tested_words'],python_cartesian_tested=384,key_candidate_decisions=signature(prod['hits']),catalogues=allcounts,small_shard_words=p['tested_words'],small_shard_sets_equal=True,faults=faults)
 write(R/'ENUMERATION.json',out);charge('stage2_enumeration',time.monotonic()-t);checkpoint('stage2_complete',passed=True)
if __name__=='__main__':
 if len(sys.argv)<2 or sys.argv[1]=='controls':controls()
 else:enumeration()
