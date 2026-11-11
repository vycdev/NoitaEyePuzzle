"""TCREADERS synthetic puzzle equations and owned storage. No Eye inputs."""
import os, sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast, collections, datetime as dt, hashlib, html, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/tr1313';R=ROOT/'results/tcreaders_1313_20261111'
START=dt.datetime.fromisoformat('2026-11-11T09:43:57+00:00');LIMIT=10800;CAP=1200
PY='/Users/vycdev/eyeloop/venv/bin/python';ABC='abcdefghijklmnopqrstuvwxyz '
L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for d in ('tmp','cache','books','inputs','answers','outputs'):(G/d).mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n');R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','normalize','readers','inverse','defect'},globals())
def clock(stage,solver=False,**kw):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
 event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw));assert elapsed<LIMIT,'THREE_HOUR_LIMIT'
 if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return elapsed
def legal(key,n,a=27,law='L1249',rs=None,c=1):
 rs=key.get('readers',rs if rs is not None else readers(n,a));q=key['q'];T=key['T']
 if len(rs)!=a or len(set(rs))!=a or any(not 0<=r<n for r in rs):return False
 if sorted(q)!=list(range(n)) or len(T)!=a:return False
 if law=='L1249' and T[0]!=list(range(n)):return False
 for j,t in enumerate(T):
  if sorted(t)!=list(range(n)):return False
  if law=='L1249' and (defect(t)>2 or defect(t)%2):return False
  if any((t[r]+c)%n==rs[j] for r in rs):return False
 return True
def keygen(seed,n,a=27,law='L1249',rs=None,c=1):
 rng=random.Random(seed);rs=rs if rs is not None else readers(n,a)
 assert (rs[0]-c)%n not in rs,'IDENTITY_READER_INCOMPATIBLE'
 dp=[[0,0,0] for _ in range(n)];dp[0][0]=1
 for j in range(1,n):dp[j]=[dp[j-1][d]+(j*dp[j-1][d-1] if d else 0) for d in range(3)]
 T=[];attempts=[]
 for x in range(a):
  tries=0
  while True:
   tries+=1;p=list(range(n))
   if law=='C0nd':rng.shuffle(p)
   elif x:
    d=0 if rng.randrange(dp[-1][0]+dp[-1][2])<dp[-1][0] else 2;tape=[]
    for j in range(n-1,0,-1):
     if d and rng.randrange(dp[j][d])<j*dp[j-1][d-1]:tape.append((rng.randrange(j),j));d-=1
    assert d==0
    for u,v in tape[::-1]:p[u],p[v]=p[v],p[u]
   if all((p[r]+c)%n!=rs[x] for r in rs):break
  T.append(p);attempts.append(tries)
 q=list(range(n));rng.shuffle(q);out=dict(q=q,T=T,readers=rs[:]);assert legal(out,n,a,law,c=c)
 return out,attempts
def encrypt(pt,key,n,a=27,c=1):
 rs=key.get('readers',readers(n,a));out=[]
 for row in pt:
  deck=key['q'][:];ct=[]
  for x in row:
   ct.append(deck[rs[x]]);deck=[deck[(v+c)%n] for v in key['T'][x]]
  out.append(ct)
 return out
def decrypt(ct,key,n,a=27,c=1):
 rs=key.get('readers',readers(n,a));lookup={r:j for j,r in enumerate(rs)}
 pushes=[inverse([(v+c)%n for v in t]) for t in key['T']];out=[]
 for row in ct:
  positions=inverse(key['q']);text=[]
  for y in row:
   if positions[y] not in lookup:return None
   x=lookup[positions[y]];text.append(x);positions=[pushes[x][v] for v in positions]
  out.append(text)
 return out
def certificate(packet,key,text):
 n=packet['n'];a=packet.get('a',27)
 k=dict(key);k.setdefault('readers',packet['readers'])
 return legal(k,n,a) and decrypt(packet['ciphertext'],k,n,a)==text and encrypt(text,k,n,a)==packet['ciphertext'] and all(x is None or x==v for rr,tt in zip(packet['crib'],text) for x,v in zip(rr,tt))
def layout(seed,n):
 rng=random.Random(seed)
 while True:
  rs=rng.sample(range(n),27)
  if (rs[0]-1)%n not in rs:return rs
def rotate_key(key,n,h):
 return dict(readers=[(r+h)%n for r in key['readers']],q=[key['q'][(u-h)%n] for u in range(n)],T=[[(t[(u-h)%n]+h)%n for u in range(n)] for t in key['T']])
def checkpoint(label):
 clock('checkpoint_'+label)
 write(R/'CHECKPOINT.json',dict(utc=utc(),label=label,charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()))
 paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('tr1313*')]+[str(R.relative_to(ROOT))]
 for s in ('notes/TCREADERS_20261111.md','notes/pending/step1313_IDEAS_ROWS.md'):
  if (ROOT/s).exists():paths.append(s)
 subprocess.run(['git','add','--',*paths],check=True)
 subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
 subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode:subprocess.run(['git','-c','pack.threads=1','commit','-m','TCREADERS1313: '+label],check=True)
