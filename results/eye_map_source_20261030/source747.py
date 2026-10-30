from common747 import *
import ctypes,random,subprocess
import numpy as np
I=load(P/'INPUT.json');MAP_EDGES=[tuple(x) for x in I['edges']];MAP_NODES=set(x for e in MAP_EDGES for x in e)
LIB=None;BOOKS=None;MODELS={}
def native():
 global LIB
 if LIB is None:
  LIB=ctypes.CDLL(str(G/'gibbs747.dylib'))
  LIB.sample747.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*4+[ctypes.c_int]*2+[ctypes.c_uint64,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int]
  LIB.sample747.restype=ctypes.c_int
 return LIB
def books():
 global BOOKS
 if BOOKS is None:BOOKS=load(G/'books.json')
 return BOOKS
def model(book):
 key=book['book']
 if key not in MODELS:
  A=len(book['alphabet']);seq=np.array([book['alphabet'].index(a) for a in book['text']],np.int32)
  cnt=[]
  for n in range(1,5):
   code=np.zeros(len(seq)-n+1,dtype=np.int64)
   for j in range(n):code=code*A+seq[j:j+len(code)]
   cnt.append(np.bincount(code,minlength=A**n).reshape((A,)*n))
  p=(cnt[0]+.1)/(cnt[0].sum()+A*.1)
  for n in range(2,5):p=(cnt[n-1]+10*p[np.newaxis,...])/(cnt[n-1].sum(axis=-1,keepdims=True)+10)
  # The lower-order context drops the first letter at each backoff.
  MODELS[key]=dict(logp=np.ascontiguousarray(np.log(p).ravel()),letter=cnt[0]/cnt[0].sum(),pair=cnt[1]/cnt[1].sum(),seq=seq,hash=objsha(dict(book=key,alphabet=book['alphabet'],text=book['text'])))
 return MODELS[key]
def rng(*tags):return random.Random(int.from_bytes(hashlib.sha256(json.dumps([747000000,*tags],separators=(',',':')).encode()).digest()[:8],'little'))
def components(es,run_edges=()):
 u=graph([*es,*run_edges],True);groups=u.groups();gi={p:i for i,g in enumerate(groups) for p in g}
 neq=sorted({tuple(sorted((gi[OFF[i]+fork(i,j)],gi[OFF[j]+fork(i,j)]))) for i,j in itertools.combinations(range(9),2)})
 assert all(a!=b for a,b in neq)
 return groups,gi,neq
def available(es=MAP_EDGES):
 nodes=set(x for e in es for x in e);pairs={}
 for i,j in itertools.combinations(range(9),2):
  eligible=[t for t in range(fork(i,j)+1,min(L[i],L[j])) if t>OPEN[i] and t>OPEN[j] and OFF[i]+t not in nodes and OFF[j]+t not in nodes]
  runs=[]
  for _,gg in itertools.groupby(enumerate(eligible),lambda z:z[1]-z[0]):
   a=[x[1] for x in gg]
   if len(a)>=6:runs.append([a[0],a[-1]+1])
  pairs[i,j]=runs
 return pairs
_CANDIDATES={}
def saturated_plan(trial,placement):
 """Fixed16-sweep two-run weighted geometry updates; no cipher objective.

 Each proposal removes two runs, chooses each replacement body pair with the
 requested weights among legal pairs, then chooses its clock uniformly. The
 second run is feasibility-conditioned. A failed32-proposal update retains
 its old geometry. This is a deterministic finite sampler, not a mixing claim.
 """
 r=rng('saturated-pair-geometry',trial,placement);runs=load(P/'CAPACITY.json')['runs'];runs=[dict(h) for h in runs];av=available();weights={p:(18 if p==(0,1) else 11 if p==(6,8) else 37/34) if placement=='PROPORTIONAL' else 1 for p in av}
 candidates={n:{p:[(t,sum(1<<u for u in range(t,t+n)),sum(1<<u for u in range(max(0,t-1),t+n+1))) for a,b in spans for t in range(a,b-n+1)] for p,spans in av.items()} for n in set(h['length'] for h in runs)}
 def choose(n,masks):
  opts={p:[(t,mask) for t,mask,expanded in vals if not expanded&(masks[p[0]]|masks[p[1]])] for p,vals in candidates[n].items()};opts={p:v for p,v in opts.items() if v}
  if not opts:return None
  x=r.random()*sum(weights[p] for p in opts);pair=next(iter(opts))
  for p in opts:
   x-=weights[p]
   if x<=0:pair=p;break
  t,mask=r.choice(opts[pair]);return dict(i=pair[0],j=pair[1],start=t,length=n),mask
 for sweep in range(16):
  for a in range(len(runs)):
   b=r.randrange(len(runs)-1);b+=b>=a;masks=[0]*9
   for q,h in enumerate(runs):
    if q in (a,b):continue
    mask=sum(1<<t for t in range(h['start'],h['start']+h['length']));masks[h['i']]|=mask;masks[h['j']]|=mask
   for attempt in range(32):
    aa,bb=(a,b) if r.random()<.5 else (b,a);first=choose(runs[aa]['length'],masks)
    if first is None:continue
    h,mask=first;next_masks=masks[:];next_masks[h['i']]|=mask;next_masks[h['j']]|=mask;second=choose(runs[bb]['length'],next_masks)
    if second is None:continue
    runs[aa]=h;runs[bb]=second[0];break
 return runs
def plan(trial,s,placement,es=MAP_EDGES):
 if not s:return []
 if s==200 and es==MAP_EDGES:return saturated_plan(trial,placement)
 r=rng('runs',trial,s,placement,objsha(es));avail=available(es)
 weights={(i,j):(18 if (i,j)==(0,1) else 11 if (i,j)==(6,8) else 37/34) if placement=='PROPORTIONAL' else 1 for i,j in avail}
 # Weighted pair sampling, then uniform legal start and length. Exact total
 # requested; each body site is used at most once. Rejection only sees geometry.
 for attempt in range(32):
  used=set();runs=[];left=s
  while left:
   lengths=[n for n in range(6,min(20,left)+1) if left==n or left-n>=6]
   cachekey=(objsha(es),tuple(lengths))
   if cachekey not in _CANDIDATES:
    _CANDIDATES[cachekey]={(i,j):[(t,n,sum(1<<u for u in range(t,t+n)),sum(1<<u for u in range(max(0,t-1),t+n+1))) for n in lengths for a,b in spans for t in range(a,b-n+1)] for (i,j),spans in avail.items()}
   masks=[sum(1<<t for ii,t in used if ii==i) for i in range(9)]
   opts={p:[(t,n) for t,n,mask,expanded in vals if not expanded&(masks[p[0]]|masks[p[1]])] for p,vals in _CANDIDATES[cachekey].items()}
   opts={p:v for p,v in opts.items() if v}
   if not opts:break
   total=sum(weights[p] for p in opts);x=r.random()*total;pair=next(iter(opts))
   for p in opts:
    x-=weights[p]
    if x<=0:pair=p;break
   t,n=r.choice(opts[pair]);i,j=pair;runs.append(dict(i=i,j=j,start=t,length=n))
   for u in range(t,t+n):used.add((i,u));used.add((j,u))
   left-=n
  if left==0:return runs
 return None
def runedges(runs):return [(OFF[h['i']]+h['start']+t,OFF[h['j']]+h['start']+t) for h in runs for t in range(h['length'])]
def no24_constraints(runs):
 windows=set()
 for h in runs:
  i,j,t,n=h['i'],h['j'],h['start'],h['length']
  for a in range(max(fork(i,j)+1,t-23),min(t+n-1,min(L[i],L[j])-24)+1):windows.add((i,j,a))
 return np.array([[p for k in range(24) for p in (OFF[i]+a+k,OFF[j]+a+k)] for i,j,a in sorted(windows)],np.int32).reshape((-1,48))
def audit(pt,es,runs,nominal):
 assert list(map(len,pt))==L
 for i,j in itertools.combinations(range(9),2):assert next(t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b)==fork(i,j)
 flat=sum(pt,[])
 for a,b in es:assert flat[a]==flat[b]
 used=set()
 for h in runs:
  assert 6<=h['length']<=20
  i,j,t,n=h['i'],h['j'],h['start'],h['length'];assert t>fork(i,j) and t>OPEN[i] and t>OPEN[j]
  for k in range(n):
   assert OFF[i]+t+k not in MAP_NODES and OFF[j]+t+k not in MAP_NODES
   assert (i,t+k) not in used and (j,t+k) not in used;used.add((i,t+k));used.add((j,t+k));assert pt[i][t+k]==pt[j][t+k]
  a=t;b=t+n
  while a>fork(i,j)+1 and pt[i][a-1]==pt[j][a-1]:a-=1
  while b<min(L[i],L[j]) and pt[i][b]==pt[j][b]:b+=1
  if b-a>=24:return False
 assert sum(h['length'] for h in runs)==nominal
 return True
def diagnostics(pt,book):
 m=model(book);A=len(book['alphabet']);v=np.array(sum(pt,[]));letter=np.bincount(v,minlength=A)/len(v)
 pair=np.zeros(A*A)
 for s in pt:pair+=np.bincount(np.array(s[:-1])*A+np.array(s[1:]),minlength=A*A)
 pair/=pair.sum()
 return dict(letter_TV=float(abs(letter-m['letter']).sum()/2),order2_TV=float(abs(pair-m['pair'].ravel()).sum()/2))
def generate(trial,s=0,placement='PROPORTIONAL',variant='FULL',kind='GIBBS',sweeps=32):
 book=books()[trial%9];A=len(book['alphabet']);es=variant_edges(variant);runs=plan(trial,s,placement,MAP_EDGES)
 if runs is None:return dict(status='INFEASIBLE',trial=trial,s=s,placement=placement,variant=variant)
 starts=np.array([OFF[i] for i in range(9) for _ in range(L[i])],np.int32);out=np.empty(1027,np.int32)
 m=model(book);lp=m['logp'] if kind=='GIBBS' else np.zeros(A**4)
 for redraw in range(32):
  if redraw:
   runs=plan(trial+redraw*1000003,s,placement,MAP_EDGES)
   if runs is None:continue
  groups,gi,neq=components(es,runedges(runs));gp=np.array([gi[p] for p in range(1027)],np.int32);ne=np.array(neq,np.int32)
  nocopy=no24_constraints(runs)
  seed=rng('letters',trial,s,placement,variant,kind,redraw).getrandbits(64)
  code=native().sample747(A,1027,len(groups),lp.ctypes.data,gp.ctypes.data,starts.ctypes.data,ne.ctypes.data,len(neq),sweeps,seed,out.ctypes.data,nocopy.ctypes.data,len(nocopy));assert code==0,code
  pt=[out[OFF[i]:OFF[i]+L[i]].tolist() for i in range(9)]
  if audit(pt,es,runs,s):break
 else:raise RuntimeError('32 accidental24 redraw cap')
 return dict(status='PASS',trial=trial,pt=pt,source_hash=objsha(pt),s=s,realized_s=sum(h['length'] for h in runs),runs=runs,placement=placement,variant=variant,kind=kind,redraws=redraw,book=dict(id=book['book'],book=book['book'],language=book['language']),language=book['language'],A=A,diagnostics=diagnostics(pt,book),model_hash=m['hash'])
def variant_edges(variant):
 if variant=='NO_TIES':return []
 if variant=='FULL':return MAP_EDGES
 if variant=='DIRECT':
  # Lexicographic maximal matching of direct alignment edges: every chosen
  # equality is direct and no closure component can have >2 sites.
  used=set();out=[]
  for a,b in MAP_EDGES:
   if a not in used and b not in used:out.append((a,b));used.update((a,b))
  return out
 if variant.startswith('DROP_'):return edges([h for h in I['passages'] if h['id']!=variant[5:]])
 raise ValueError(variant)
def public_windows(trial):
 b=books()[trial%9];r=rng('public-windows',trial);seq=model(b)['seq'];pt=[]
 for n in L:
  t=r.randrange(len(seq)-n);pt.append(seq[t:t+n].tolist())
 # Enforce just the opening tree. A new child retains a fresh natural window
 # from its first fork onward; reject if first-fork letters coincide.
 for attempt in range(1000):
  for i in range(1,9):
   j=max(range(i),key=lambda j:fork(i,j));n=fork(i,j);pt[i][:n]=pt[j][:n]
  if all(next((t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b),0)==fork(i,j) for i,j in itertools.combinations(range(9),2)):break
  for i,n in enumerate(L):
   t=r.randrange(len(seq)-n);pt[i]=seq[t:t+n].tolist()
 else:raise RuntimeError('public opening rejection cap')
 return dict(status='PASS',trial=trial,pt=pt,source_hash=objsha(pt),s=0,realized_s=0,runs=[],placement='PROPORTIONAL',variant='NO_TIES',kind='PUBLIC',redraws=attempt,book=dict(id=b['book'],book=b['book'],language=b['language']),language=b['language'],A=len(b['alphabet']),diagnostics=diagnostics(pt,b),model_hash=model(b)['hash'])
