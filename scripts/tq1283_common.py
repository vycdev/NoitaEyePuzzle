"""TCLADDER synthetic deck-puzzle bookkeeping; no Eye input access."""
import os, sys
sys.dont_write_bytecode = True
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k] = '1'
import ast, collections, datetime as dt, hashlib, html, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/tq1283'
R = ROOT/'results/tcladder_1283_20261110'
START = dt.datetime.fromisoformat('2026-11-10T21:41:44+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
NODES = [(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for _d in ('tmp','cache','books','inputs','answers','outputs'):
    (G/_d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    temp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest())
    temp.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n');os.replace(temp,p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,solver=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<14400,'FOUR_HOUR_LIMIT'
    if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def normalize(s):
    s=unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
    return ' '.join(re.sub('[^a-z]+',' ',s).split())
def readers(n,a=27):return [3*j for j in range(a)] if (n,a)==(83,27) else [n*j//a for j in range(a)]
def inverse(p):
    q=[0]*len(p)
    for i,j in enumerate(p):q[j]=i
    return q
def defect(p):
    unseen=set(range(len(p)));cycles=0
    while unseen:
        j=next(iter(unseen));cycles+=1
        while j in unseen:unseen.remove(j);j=p[j]
    return len(p)-cycles
def legal(key,n,a=27,law='L1249'):
    rs=readers(n,a);q=key['q'];T=key['T']
    if sorted(q)!=list(range(n)) or len(T)!=a:return False
    if law=='L1249' and T[0]!=list(range(n)):return False
    for j,t in enumerate(T):
        if sorted(t)!=list(range(n)):return False
        if law=='L1249' and (defect(t)>2 or defect(t)%2):return False
        if any((t[r]+1)%n==rs[j] for r in rs):return False
    return True
def keygen(seed,n,a=27,law='L1249'):
    rng=random.Random(seed);rs=readers(n,a)
    # Stirling-number recurrence samples endpoint permutations uniformly.
    dp=[[0,0,0] for _ in range(n)];dp[0][0]=1
    for j in range(1,n):
        dp[j]=[dp[j-1][d]+(j*dp[j-1][d-1] if d else 0) for d in range(3)]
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
            if all((p[r]+1)%n!=rs[x] for r in rs):break
            assert x or law=='C0nd','reader bank incompatible with identity first move'
        T.append(p);attempts.append(tries)
    q=list(range(n));rng.shuffle(q)
    out=dict(q=q,T=T);assert legal(out,n,a,law)
    return out,attempts
def encrypt(pt,key,n,a=27):
    rs=readers(n,a);out=[]
    for row in pt:
        deck=key['q'][:];ct=[]
        for x in row:
            ct.append(deck[rs[x]])
            deck=[deck[(v+1)%n] for v in key['T'][x]]
        out.append(ct)
    return out
def decrypt(ct,key,n,a=27):
    # Independent physical location update (push, rather than pull).
    lookup={r:j for j,r in enumerate(readers(n,a))}
    pushes=[inverse([(v+1)%n for v in t]) for t in key['T']];out=[]
    for row in ct:
        positions=inverse(key['q']);text=[]
        for y in row:
            if positions[y] not in lookup:return None
            x=lookup[positions[y]];text.append(x);positions=[pushes[x][v] for v in positions]
        out.append(text)
    return out
def certificate(packet,key,text):
    n=packet['n'];a=packet.get('a',27)
    return legal(key,n,a) and decrypt(packet['ciphertext'],key,n,a)==text and encrypt(text,key,n,a)==packet['ciphertext'] and all(x is None or x==v for rr,tt in zip(packet['crib'],text) for x,v in zip(rr,tt))
def checkpoint(label):
    clock('checkpoint_'+label)
    paths=['scripts/tq1283*','results/tcladder_1283_20261110','.gitignore']
    if (ROOT/'notes/TCLADDER_20261110.md').exists():paths+=['notes/TCLADDER_20261110.md']
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        subprocess.run(['git','-c','pack.threads=1','commit','-m','TCLADDER1283: '+label],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_FAILED')
