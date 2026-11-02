"""Step905 stages0-4, synthetic only; one worker, one-thread libraries."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[name]='1'
import sys,json,time,datetime,hashlib,math,random,collections,itertools,ctypes as C,types,copy,subprocess,statistics
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
from counter905 import *
OFF=[sum(L[:i])for i in range(9)]
OPEN=[max(f for i,j,f in TREE if b in (i,j))for b in range(9)]
START=datetime.datetime.fromisoformat('2026-11-02T13:10:08+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def seed(*x):return int(digest([905,*x])[:16],16)
BUILD_ROUND=2 # two bounded construction repairs; final controls use fresh seeds
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),**kw)
 assert r['awake_seconds']<14400,'four hour task cap'
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(r)+'\n')
 write(G/'checkpoint.json',r);print(canon(r),flush=True);return r
PINS={}
def relocate(name,path,common):
 p=ROOT/path;PINS[path]=sha(p);mod=types.ModuleType(name);mod.__file__=str(D/p.name);sys.modules[name]=mod
 for n in ('common878','common879'):sys.modules[n]=common
 exec(compile(p.read_bytes(),str(p),'exec'),mod.__dict__);return mod
def setup():
 global IA,K,DEC,SB,COMMON
 COMMON=types.ModuleType('common905');COMMON.__dict__.update(globals());COMMON.G=G;COMMON.D=D
 for src,out in [('results/threaded_ancestry_20261102/native879.cpp','native879.dylib'),('results/marathon52_20261102/source_native878.cpp','source878.dylib')]:
  PINS[src]=sha(ROOT/src)
  if not (G/out).exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/src),'-o',str(G/out)],check=True)
 IA=relocate('IA905','results/threaded_ancestry_20261102/codec878.py',COMMON)
 K=relocate('K905','results/threaded_ancestry_20261102/laws879.py',COMMON)
 DEC=relocate('DEC905','results/threaded_ancestry_20261102/decoder879.py',COMMON)
 SB=relocate('SB905','results/threaded_ancestry_20261102/sb878.py',COMMON)
 SB.BOOKPATH=ROOT/'results/eye_map_source_20261030/generated/books.json';PINS[str(SB.BOOKPATH.relative_to(ROOT))]=sha(SB.BOOKPATH)
 SB.plan=lambda:SB.PLAN if SB.PLAN is not None else (_ for _ in ()).throw(PermissionError('explicit synthetic plan only'))
 # The source keeps the historical885 seed convention, not an accidental905 alias.
 SB.seed=lambda *tags:int.from_bytes(hashlib.sha256(canon([885,*tags]).encode()).digest()[:8],'little')
 write(D/'INPUT_PINS.json',PINS)
def make_key(machine,A,trial):
 k=IA.make_key(trial,A)
 if machine=='I_ARC':k.update(kind='IRREG',guard=False,window=3,form=0,spare=next(p for p in range(83)if p not in k['read']))
 else:
  rng=random.Random(seed('K-regions',trial,A));extra=[p for p in range(83)if p not in k['read']];rng.shuffle(extra)
  b=dict(deck=k['deck'],read=k['read'],S=k['S'],regionF=k['read']+extra[:41-A],regionN=extra[41-A:],factor='111' if machine=='W_N1' else '110')
  k=K.build(b,rng.randrange(1<<32),b['factor'],'W');assert not k.get('not_built'),k
  k['tape_hash']=digest([k['S'],k['read'],k['actions'],k['tapes']])
  k=K.configure(k,3,3);K.audit(k)
 k['machine']=machine;return k
def encrypt(pt,k,audit=True):
 S=[];guards=0
 for p in pt:
  c,ng,ns=K.encode(k,p);S.append(c);guards+=ng
  if audit:
   assert DEC.decode(c,k)==(p,ng,ns),'full roundtrip'
   if k['machine']=='I_ARC':assert IA.encode(p,k,False)[0]==c,'I_ARC independent committed path'
 assert not any(x==y for b in S for x,y in zip(b,b[1:]))
 return S,guards
PLANROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/k0_redteam_dose_20261102/generated/plans')
PLANPINS={}
def source(A,framing,trial,index):
 if framing=='EYE':
  rel=Path('results/k0_redteam_dose_20261102/generated/plans')/f'REAL_{index%128}.json';p=ROOT/rel
  if not p.exists():p=PLANROOT/p.name
  SB.PLAN=read(p);PLANPINS[str(p)]=sha(p)
  # Generate with the selected language and historical book rotation.
  i=2*index+int(A==30)
  for attempt in range(100):
   s=SB.generate(trial+attempt*1000000,i)
   if not s['reject_no24']:
    assert s['A']==A;return s['pt'],dict(book=s['book'],plan=str(p),attempts=attempt+1)
  raise RuntimeError('public source rejection cap')
 books=SB.books();bs=[b for b in books if b['language']==('en' if A==27 else 'fi')];b=bs[index%len(bs)];rng=random.Random(seed('free',trial,A));lookup={c:i for i,c in enumerate(b['alphabet'])};pt=[]
 for n in L:
  at=rng.randrange(len(b['text'])-n);pt.append([lookup[c]for c in b['text'][at:at+n]])
 return pt,dict(book=b['book'],mode='independent contiguous public-book windows')
def matched_null(framing,trial):
 """Uniform 83-color proper coloring of the prefix-tree forest, forks distinct."""
 rng=random.Random(seed('null',framing,trial));out=[[]for _ in L]
 for t in range(max(L)):
  active=[b for b,n in enumerate(L)if t<n];parent={b:b for b in active}
  def root(b):
   while parent[b]!=b:b=parent[b]
   return b
  if framing=='EYE':
   for i,j,f in TREE:
    if t<f:parent[root(j)]=root(i)
  groups=collections.defaultdict(list)
  for b in active:groups[root(b)].append(b)
  # At a fork, children have a common previous color; draw distinct colors
  # uniformly within each parent family. Other groups draw independently.
  colors={};blocked={g:{out[b][-1]for b in bodies if t}for g,bodies in groups.items()}
  neq=set()
  if framing=='EYE':
   for i,j,f in TREE:
    if t==f:neq.add(tuple(sorted((root(i),root(j)))))
  # Fork constraint graphs are disjoint cliques from the supplied tree.
  for g,bodies in sorted(groups.items()):
   ban=blocked[g]|{colors[h]for h in colors if tuple(sorted((g,h)))in neq}
   c=rng.choice([v for v in range(83)if v not in ban]);colors[g]=c
   for b in bodies:out[b].append(c)
 assert structural(out,83,framing,L) is None
 return out
def true_survives(S,k):
 n=83;times=5 if k['machine']=='I_ARC' else 4;loc={c:p for p,c in enumerate(k['deck'])};R=set(k['read'])
 return all((loc[c]-t)%n in R for b in S for t,c in enumerate(b[:times]))
def summary(rows):
 good=[r for r in rows if not r['zero']]
 def quant(v):
  v=sorted(v);out=[]
  for p in (.05,.5,.95):
   at=(len(v)-1)*p;j=math.floor(at);f=at-j;out.append(v[j]*(1-f)+v[min(j+1,len(v)-1)]*f)
  return out
 return dict(n=len(rows),zero=sum(r['zero']for r in rows),zero_fraction=sum(r['zero']for r in rows)/len(rows),exact=sum(r.get('exact',False)for r in rows),bits_removed_quantiles_bounds=[quant([r['bits_removed'][i]for r in good])for i in (0,1)] if good else None,label_bits_quantiles_bounds=[quant([r['label_bits_removed'][i]for r in good])for i in (0,1)] if good else None,bank_bits_quantiles=quant([r['bank_bits_removed']for r in good])if good else None,origin_bits_removed=0)
def toy_key(N,A,machine,rng):
 banks0=[tuple(i for i in range(N)if b>>i&1)for b in range(1<<N)if b.bit_count()==A and not any(b>>i&1 and b>>((i+1)%N)&1 for i in range(N))]
 read=list(rng.choice(banks0));origin=rng.randrange(A);read=read[origin:]+read[:origin];deck=rng.sample(range(N),N);actions=[]
 for a in range(A):
  for _ in range(10000):
   T=list(range(N))
   if machine=='I_ARC':
    for pool in [read,[p for p in range(N)if p not in read]]:
     x,y=rng.sample(pool,2);T[x],T[y]=T[y],T[x]
   else:
    for j in range(8):x,y=rng.sample(range(N),2);T[x],T[y]=T[y],T[x]
   U=[(p+1)%N for p in T]
   if machine=='I_ARC' or (not(set(U[p]for p in read)&set(read)) if machine=='W_N1' else not any(U[p]==read[a]for p in read)):break
  else:raise RuntimeError('toy action cap')
  actions.append(U)
 return dict(deck=deck,read=read,actions=actions,S=[(p+1)%N for p in range(N)],machine=machine)
def toy_encrypt(pt,k):
 out=[];A=len(k['read']);N=len(k['deck']);spare=next(p for p in range(N)if p not in k['read'])
 for body in pt:
  deck=k['deck'][:];c=[]
  for t,a in enumerate(body):
   shift=sum(x+1 for x in body[max(0,t-3):t]);p=k['read'][(a+shift)%A]
   if k['machine']!='I_ARC' and c and deck[p]==c[-1]:p=spare
   c.append(deck[p]);U=k['S']if t<3 else k['actions'][body[t-3]];deck=[deck[p]for p in U]
  out.append(c)
 return out
