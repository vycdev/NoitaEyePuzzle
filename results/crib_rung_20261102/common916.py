"""Task-local paths, measured clocks, hashes and serial numerical accounting."""
import os,sys
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import datetime,time,json,hashlib,random,importlib.util,subprocess,collections
START=datetime.datetime.fromisoformat('2026-11-02T15:36:22+00:00')
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i]) for i in range(9)];ABC='abcdefghijklmnopqrstuvwxyz '
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
OPEN=[max(f for i,j,f in TREE if b in (i,j)) for b in range(9)]
LEVELS=['CR_HEADER','CR_HEADER_MAP','CR_HALF','CR_ALL']
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def pin(p):p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
KEY=load('key867',D/'pins/sampler867.py');ENC=load('enc788',D/'pins/encoder788.py');PH=load('physical867',D/'pins/physical867.py')
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);s=(now-START).total_seconds();x=dict(stage=stage,utc=now.isoformat(),awake_seconds=s,**kw)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(x)+'\n')
 print(canon(x),flush=True);assert s<12600,'3.5-hour awake limit';return x

def charge(stage,seconds,**kw):
 p=D/'MACHINE.jsonl';used=sum(json.loads(x)['seconds'] for x in p.read_text().splitlines()) if p.exists() else 0
 with p.open('a') as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=used+seconds,**kw))+'\n')
 assert used+seconds<6000,'100 machine minute limit';return used+seconds

def maps(key):
 out=[]
 for row in key['swaps']:
  t=list(range(key['N']))
  for x,y in row:t[x],t[y]=t[y],t[x]
  out+=t
 return out

def form():
 passages=read(D/'pins/PASSAGE_POSITIONS.json')['passages'];header=[list(range(n)) for n in OPEN];hm=[set(x) for x in header]
 parent=list(range(1027))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def union(x,y):
  x,y=root(x),root(y);parent[max(x,y)]=min(x,y)
 for i,j,f in TREE:
  for t in range(f):union(OFF[i]+t,OFF[j]+t)
 for h in passages:
  for b,s in [(h['i'],h['start']),(h['j'],h['other_start'])]:hm[b].update(range(s,s+h['length']))
  for t in range(h['length']):union(OFF[h['i']]+h['start']+t,OFF[h['j']]+h['other_start']+t)
 groups=collections.defaultdict(list)
 for q in range(1027):groups[root(q)].append(q)
 groups=list(groups.values());ids=[0]*1027
 for k,vs in enumerate(groups):
  for q in vs:ids[q]=k
 def runs(xs):
  out=[]
  for t in sorted(xs):
   if out and out[-1][1]==t:out[-1][1]=t+1
   else:out.append([t,t+1])
  return out
 variable=[runs(set(range(n))-hm[b]) for b,n in enumerate(L)]
 # Observation nodes are shared only along identical reset opening paths.
 obs=[];nextid=0
 for b,n in enumerate(L):
  row=[]
  for t in range(n):
   old=next((obs[j][t] for j in range(b) if t<next(f for i,k,f in TREE if i==j and k==b)),None)
   if old is None:old=nextid;nextid+=1
   row.append(old)
  obs.append(row)
 def counts(ms):return dict(per_body=list(map(len,ms)),characters=sum(map(len,ms)),distinct_observation_nodes=len({obs[b][t] for b,ts in enumerate(ms) for t in ts}))
 return dict(lengths=L,openings=OPEN,tree=TREE,passages=passages,header=header,header_map=[sorted(x) for x in hm],variable_fields=variable,groups=groups,ids=ids,observation_nodes=obs,total_nodes=nextid,counts={ 'CR_HEADER':counts(header),'CR_HEADER_MAP':counts(hm),'CR_ALL':counts([range(n) for n in L])},half_targets=[sum((hi-lo)//2 for lo,hi in fs) for fs in variable])
if __name__=='__main__':
 f=form();write(D/'FORM.json',f);print({k:v for k,v in f['counts'].items()});print('variable',f['variable_fields'],'halftarget',f['half_targets'])
