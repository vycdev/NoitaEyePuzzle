from pathlib import Path
import datetime as dt,hashlib,json,os,time,random,copy
O=Path(__file__).resolve().parent;R=O.parents[1];G=O/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-10-29T22:30:59+00:00');LIMIT=12600

def save(name,x):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
 row=dict(stage=stage,utc=now.isoformat(),charged_seconds=elapsed,remaining_seconds=LIMIT-elapsed,basis='UTC elapsed on owner-declared never-sleeping Mac')
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True);assert elapsed<LIMIT;return row
ENV=os.environ.copy()
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):ENV[x]='1'
ENV.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def inverse(p):
 q=[0]*len(p)
 for i,j in enumerate(p):q[j]=i
 return q
def distance(p):
 seen=set();cycles=0
 for i in range(len(p)):
  if i in seen:continue
  cycles+=1
  while i not in seen:seen.add(i);i=p[i]
 return len(p)-cycles

def encrypt(k,pt):
 d=k['D'][:];out=[]
 for a in pt:
  out.append(d[k['r'][a]]);d=[d[x] for x in k['U'][a]]
 return out

def full_key(seed,A=27,uniform=True,m=8,lengths=(98,102,117)):
 rng=random.Random(seed);n=83;order=list(range(n));rng.shuffle(order);S=[0]*n
 for x,y in zip(order,order[1:]+order[:1]):S[x]=y
 readers=order[::2][:A]
 if not uniform:readers=rng.sample(range(n),A);rng.shuffle(S)
 U=[]
 for a in range(A):
  for tries in range(100000):
   u=S[:]
   for _ in range(m):
    x,y=rng.sample(range(n),2);u[x],u[y]=u[y],u[x]
   if all(u[b]!=readers[a] for b in readers):break
  else:raise RuntimeError('plant generation exhausted')
  U.append(u)
 k=dict(D=list(range(n)),r=readers,S=S,U=U)
 known=[]
 for L in lengths:
  pt=[rng.randrange(A) for _ in range(L)];known.append(dict(pt=pt,ct=encrypt(k,pt)))
 p=dict(N=n,A=A,m=8,cell='uniform-m8' if uniform else 'generic-m8',known=known,seed=seed,source='uniform random known tokens; no language recovery claim')
 return p,k

def signature(k):return ''.join(str(x)+',' for x in k['r'])+'|'+''.join(str(x)+',' for x in k['S'])+'|'+''.join(''.join(str(x)+',' for x in u)+';' for u in k['U'])
