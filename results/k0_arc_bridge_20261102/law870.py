from conditional870 import *
from decoder870 import decode
import ctypes as ct
def codec(k,body):
 dll=ct.CDLL(str(G/'codec870.dylib'));fn=dll.encode870;fn.argtypes=[ct.c_void_p,ct.c_int]+[ct.c_void_p]*4+[ct.c_int]*5+[ct.c_void_p]*2
 def ints(v):return (ct.c_int*len(v))(*v)
 out=(ct.c_int*len(body))();ng=ct.c_int()
 code=fn(ints(body),len(body),ints(k['deck']),ints(k['read']),ints(sum(k['actions'],[])),ints(k['S']),len(k['read']),k['d'],int(k['kind']=='IRREG'),int(k['guard']),k['spare'],out,ct.byref(ng));assert code==0,code
 return list(out),ng.value
@lru_cache(None)
def counter(A):
 with(G/f'conditional_{A}.pickle').open('rb') as f:state=pickle.load(f)
 c=Conditional.__new__(Conditional);c.__dict__.update(state);return c
def drawframe(A,t):
 c=counter(A)
 rng=random.Random(870100000000+t);z=c.draw(rng);deck=list(range(83));rng.shuffle(deck)
 z.update(deck=deck,favorites=[deck[p] for p in z['regionF']],trial=t,family='near_class');return z
def keybatch(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);src=folder/'jobs.json';dst=folder/'keys.jsonl';write(src,jobs)
 assert not dst.exists()
 with(folder/'node.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'keys870.cjs'),str(src),str(dst)],stdout=f,stderr=subprocess.STDOUT,check=True,timeout=600)
 return list(map(json.loads,dst.open()))
def geometry(k):
 z=k['dial'];cyc=z['cycles'][0];ix=[cyc.index(p) for p in z['WF']];span=max(ix)-min(ix)
 return dict(WF=len(z['WF']),WN=len(z['WN']),P=len(z['P']),span=span,cycle_length=len(cyc),attempts=k['core_attempts'])
def audit(k):
 assert not k.get('not_built'),'cap';z=k['dial'];assert not z['outcome_selected'],'outcome support'
 R=set(k['read']);F=set(k['regionF']);N=set(k['regionN']);P={p for p in R if k['S'][p] in R}
 assert R<=F and P<=set(z['WF']),'P outside W'
 assert set(z['WF'])<=F and set(z['WN'])<=N and min(len(z['WF']),len(z['WN']))>=2
 if z['law']=='K0Q':
  assert condition(k,14),'Q condition';p=0;walk=[];nf=0
  while nf<14:assert p not in walk;walk.append(p);nf+=p in F;p=k['S'][p]
  assert z['WF']==[p for p in walk if p in F],'Q unbroken'
 else:
  walk=z['order'];take=set(P)
  for p in walk:
   if p in F and len(take)<max(len(P),14):take.add(p)
  assert z['WF']==[p for p in walk if p in take],'P padding order'
 assert z['WN']==[p for p in z['order'] if p in N][:13],'N prefix'
 W=set(z['WF']+z['WN'])
 for a,(ps,U,cs) in enumerate(zip(k['tapes'],k['actions'],z['crosses'])):
  assert len(ps)==8 and len(cs)==8 and 1<=k['core_attempts'][a]<=100000
  T=list(range(83))
  for (x,y),c in zip(ps,cs):
   assert x!=y and x in W and y in W and ((x in z['WF'])!=(y in z['WF']))==c
   T[x],T[y]=T[y],T[x]
  assert U==[k['S'][p] for p in T]
  assert not any(U[p] in R for p in R) if k['kind']=='IRREG' else not any(U[p]==k['read'][a] for p in R)
 assert k['guard'] and k['d'] in [0,3]
 return True
def run():
 checkpoint('law_keys_before');assert read(D/'SAMPLER_VALIDATION.json')['passed']
 jobs=[dict(trial=870000000+i,index=i,A=27 if i%2==0 else 30,q_only=True,frame=drawframe(27 if i%2==0 else 30,870000000+i)) for i in range(128)]
 kk=keybatch(jobs,G/'law_keys');caps=[];gg=[];chars=guards=0;rng=random.Random(870006000)
 for q in kk:
  k=q['keys']['K0Q_FIXED']
  if k.get('not_built'):caps.append(k);continue
  audit(k);gg.append(dict(trial=q['trial'],language='en' if q['index']%2==0 else 'fi',**geometry(k)))
  for n in [98,102,117,101,136,123,118,119,113]:
   body=[rng.randrange(len(k['read'])) for _ in range(n)];cipher,g=codec(k,body);back,dg=decode(cipher,k)
   assert back==body and g==dg==0 and all(x!=y for x,y in zip(cipher,cipher[1:]));chars+=n;guards+=g
 write(G/'law_geometry.json',gg);write(D/'LAW.json',dict(keys=128,built=128-len(caps),cap_hits=len(caps),not_built=len(caps)/128>.02,cap_witnesses=caps,characters=chars,guards=guards,round_trips=True,zero_doubles=True,geometry=gg))
 checkpoint('law_keys_complete',built=128-len(caps),caps=len(caps),characters=chars)
if __name__=='__main__':run()
