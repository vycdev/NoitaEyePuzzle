"""Task-owned clocks, paths and deterministic source-census I/O."""
import os,sys,json,pathlib,hashlib,datetime,time,collections,statistics,itertools,ctypes
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
START=datetime.datetime(2026,10,31,19,17,25,tzinfo=datetime.timezone.utc)
LANE3=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
L=[98,102,117,101,136,123,118,119,113]; OPEN=[24,24,24,5,9,5,20,20,20]; OFF=[0,98,200,317,418,554,677,795,914]
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='781000000')
sys.path.insert(0,str(D))
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(pathlib.Path(p).read_text())
def save(n,x):
 p=D/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def rows(p):
 with pathlib.Path(p).open() as f:
  for line in f:
   if line.strip():yield json.loads(line)
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);e=(now-START).total_seconds();r=dict(stage=stage,utc=now.isoformat(),awake_seconds=e,own_cpu_seconds=time.process_time(),**kw)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(r)+'\n')
 print(canon(r),flush=True);assert e<14400-(0 if delivery else 1500),'delivery reserve';return r
def seal(s):save('CONTROL_LEDGER.json',s);(D/'CONTROL_LEDGER.sha256').write_text(sha(D/'CONTROL_LEDGER.json')+'\n')
def state():assert sha(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip();return read(D/'CONTROL_LEDGER.json')
def checkpoint(stage,slot,**kw):save(stage.upper()+f'_PART{slot}_CHECKPOINT.json',dict(clock=clock(stage,slot=slot),**kw))
def module751():
 import types
 p=ROOT/'results/flat_arm_redteam_20261030/audit751.py';m=types.ModuleType('saved751');m.__file__=str(LANE3/'results/flat_arm_redteam_20261030/audit751.py')
 exec(compile(p.read_bytes(),str(p),'exec'),m.__dict__);return m
def merged(hs):
 out=[]
 for h in sorted(hs,key=lambda h:(h['i'],h['j'],h['offset'],h['start'],h['end'])):
  if out and (h['i'],h['j'],h['offset'])==(out[-1]['i'],out[-1]['j'],out[-1]['offset']) and h['start']<out[-1]['end']:out[-1]['end']=max(out[-1]['end'],h['end'])
  else:out.append({k:h[k] for k in ['i','j','offset','start','end']})
 return out
def graph(hs):
 p=list(range(1027));sz=[1]*1027
 def root(a):
  while p[a]!=a:p[a]=p[p[a]];a=p[a]
  return a
 for h in hs:
  for t in range(h['start'],h['end']):
   a,b=root(OFF[h['i']]+t),root(OFF[h['j']]+t+h['offset'])
   if a!=b:p[b]=a;sz[a]+=sz[b]
 comps=collections.defaultdict(list)
 for i in range(1027):comps[root(i)].append(i)
 cc=[v for v in comps.values() if len(v)>1];ss=[len(v) for v in cc]
 def body(v):return max(i for i,o in enumerate(OFF) if v>=o)
 groups=[{0,1,2},{6,7,8,4}]
 confined=sum(any(set(map(body,c))<=a for a in groups) for c in cc)
 used=set(body(v) for c in cc for v in c)
 hist=dict(sorted(collections.Counter(ss).items()))
 return dict(R=sum(ss),J=len(ss),M=len(merged(hs)),largest=max(ss,default=1),histogram=hist,confinement=confined/len(cc) if cc else None,bodies_in_no_class=[i for i in range(9) if i not in used],histogram_distance=sum(abs(hist.get(k,0)-v) for k,v in [(2,41),(3,17),(4,35),(5,18)])+sum(n for k,n in hist.items() if k>5))
def slow_census(pt,s):
 hs=[]
 for i,j in itertools.combinations(range(9),2):
  for d in range(1-L[i],L[j]):
   if d==0:continue
   lo=max(0,-d);hi=min(L[i],L[j]-d);start=None
   for t in range(lo,hi+1):
    eq=t<hi and pt[i][t]==pt[j][t+d]
    if eq and start is None:start=t
    if not eq and start is not None:
     if t-start>=24+s:hs.append(dict(i=i,j=j,offset=d,start=start+s,end=t))
     start=None
 return dict(**graph(hs),windows=hs,lengths=[h['end']-h['start'] for h in hs])
LIB=None
def census(pt,s):
 global LIB
 if LIB is None:
  LIB=ctypes.CDLL(str(G/'census781.dylib'));LIB.census781.argtypes=[ctypes.POINTER(ctypes.c_int),ctypes.c_int,ctypes.POINTER(ctypes.c_int),ctypes.c_int]
 a=(ctypes.c_int*1027)(*sum(pt,[]));o=(ctypes.c_int*(4096*5))();n=LIB.census781(a,s,o,4096);assert n>=0
 hs=[dict(zip(['i','j','offset','start','end'],o[z*5:z*5+5])) for z in range(n)]
 return dict(**graph(hs),windows=hs,lengths=[h['end']-h['start'] for h in hs])
def ties(pt):
 bins=[0]*5;bad=[]
 for i,j in itertools.combinations(range(9),2):
  f=next((t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b),min(L[i],L[j]));run=0
  for t in range(f+1,min(L[i],L[j])):
   eq=pt[i][t]==pt[j][t];run=run+1 if eq else 0
   if run==24:bad.append([i,j,t-23])
   g=t-f
   if eq and g<=64:bins[0 if g<=4 else 1 if g<=8 else 2 if g<=16 else 3 if g<=32 else 4]+=1
 return dict(tie_bins=bins,no24=not bad,violations=bad)
