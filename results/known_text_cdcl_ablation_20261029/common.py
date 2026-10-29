from pathlib import Path
import datetime as dt,hashlib,json,os,time
O=Path(__file__).resolve().parent;R=O.parents[1];G=O/'generated'
START=dt.datetime.fromisoformat('2026-10-29T19:58:31+00:00')
def save(name,x):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
 row=dict(stage=stage,utc=now.isoformat(),charged_seconds=elapsed,remaining_seconds=14400-elapsed,basis='UTC elapsed; owner-declared never-sleeping Mac')
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True);assert elapsed<14400;return row
ENV=os.environ.copy()
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):ENV[x]='1'
ENV.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def distance(p):
 seen=set();cycles=0
 for i in range(len(p)):
  if i in seen:continue
  cycles+=1
  while i not in seen:seen.add(i);i=p[i]
 return len(p)-cycles
def inverse(p):
 q=[0]*len(p)
 for i,j in enumerate(p):q[j]=i
 return q
def encrypt(k,pt):
 # Independent gather-deck replay, not trajectory variables or SAT clauses.
 d=k['D'][:];ct=[]
 for a in pt:ct.append(d[k['r'][a]]);d=[d[x] for x in k['U'][a]]
 return ct
def legal(k,p):
 n=p['N'];A=p['A'];ident=list(range(n));r=k['r'];s=k['S']
 assert k['D']==ident and sorted(s)==ident and len(r)==A and len(set(r))==A
 assert all(0<=x<n for x in r) and len(k['U'])==A
 si=inverse(s);ds=[]
 for a,u in enumerate(k['U']):
  assert sorted(u)==ident and all(u[b]!=r[a] for b in r)
  d=distance([si[y] for y in u]);assert d<=p['m'] and (p['m']-d)%2==0;ds.append(d)
 if p['cell'].startswith('uniform'):assert distance(s)==n-1 and not set(r)&{s[x] for x in r}
 for b in p['known']:assert encrypt(k,b['pt'])==b['ct']
 return ds
def packet_text(p,cap,enum=False):
 s=f"{p['N']} {p['A']} {p['m']} {int(p['cell'].startswith('uniform'))} {cap} {int(enum)} 2048 {len(p['known'])}\n"
 for b in p['known']:s+=str(len(b['pt']))+'\n'+' '.join(map(str,b['pt']))+'\n'+' '.join(map(str,b['ct']))+'\n'
 return s
def components(i):
 # Streaming controlled projection. Only arrays D,r,S are materialized. The
 # U value is lexically skipped; stop immediately after S, before heldout data.
 path=R/f'results/known_text_deck_rung_20261029/generated/evaluator/pilot_{i}.json'
 selected={}
 with path.open() as f:
  # Exact documented generator schema: {"key":{"D":...,"r":...,"U":...,"S":...
  prefix=''
  while not prefix.endswith('"D":'):prefix+=f.read(1);assert len(prefix)<50
  def array(keep):
   text='';depth=0
   while True:
    c=f.read(1);assert c
    if keep:text+=c
    if c=='[':depth+=1
    elif c==']':
     depth-=1
     if depth==0:break
   return json.loads(text) if keep else None
  D=array(True)
  for name in ('r','U','S'):
   label=''
   while not label.endswith(':'):label+=f.read(1);assert len(label)<20
   assert label==',"'+name+'":'
   value=array(name!='U')
   if name!='U':selected[name]=value
 gi=inverse(D);s=selected['S'];r=selected['r']
 out=dict(S=[D[s[gi[x]]] for x in range(len(D))],r=[D[x] for x in r])
 return out
