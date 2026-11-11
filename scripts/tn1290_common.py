"""TCNAMECORE: task-owned clocks, immutable source loading and child receipts."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/tn1290'
R = ROOT/'results/tcnamecore_1290_20261111'
START = '2026-11-11T00:09:18+00:00'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
for d in ('tmp','cache','frozen','books','inputs','outputs','evaluation'):
    (G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, datetime as dt, functools, hashlib, itertools, json, math, random, re, shutil, subprocess, time, types, unicodedata
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_name(p.name+'.tmp');tmp.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n');os.replace(tmp,p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=sha(b))
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,disk=False):
    elapsed=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(START)).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,elapsed_seconds=elapsed,free_bytes=free));assert elapsed<12600,'3.5_HOUR_LIMIT'
    if disk:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage,**kw): dump('CHECKPOINT_'+stage,dict(utc=utc(),elapsed_seconds=clock('checkpoint_'+stage),**kw))
def blob(path,rev): return subprocess.check_output(['git','show',rev+':'+path],cwd=ROOT)
def defs(path,names,ns):
    path=G/'frozen'/Path(path).name
    nodes=[n for n in ast.parse(path.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def module(name,source=None,namespace=None):
    m=types.ModuleType(name);m.__file__=str(G/'frozen'/(name+'.py'));sys.modules[name]=m
    if namespace:m.__dict__.update(namespace)
    if source is not None:exec(compile(source,m.__file__,'exec'),m.__dict__)
    return m
def base():
    for row in read(R/'PINS.json')['files']:assert pin(ROOT/row['snapshot']['path'])==row['snapshot']
    module('tc1245_common',namespace={k:v for k,v in globals().copy().items() if not k.startswith('__')})
    model=module('tc1245_model',(G/'frozen/tc1245_model.py').read_text())
    @functools.lru_cache(None)
    def corpus(lang,role):
        out=[]
        for b in read(R/'SOURCES.json')['books']:
            if b['language']!=lang or b['role']!=role:continue
            bp=ROOT/b['body']['path'];assert pin(bp)==b['body'];ps=[]
            for para in read(bp):
                s=unicodedata.normalize('NFKD',para.lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
                if len(s)>=140:ps.append(s)
            assert ps;out.append((b['id'],ps))
        assert len(out)==2;return out
    model.corpus=corpus
    return model
def plant(model,lang,seed,cap=600):
    p,a=model.plant(lang,seed,role='pilot',kind='S3')
    p.update(crib=a['plaintext'],fixed_actions={'0':a['T'][0]},cap=cap,engine='matrix',fold_words=True)
    return p,a
def early(p):
    return sorted(range(p.get('n',83)),key=lambda y:(min((t for row in p['ciphertext'] for t,v in enumerate(row) if v==y),default=10**9),y))
def independent(p,key):
    """Separate deck-array encoder; no historical encoding or swap factorization."""
    n=p.get('n',83);a=p.get('a',27);rs=list(range(0,81,3)) if(n,a)==(83,27)else[n*i//a for i in range(a)]
    T=key['T'];q=key['q'];text=key['plaintext'];assert sorted(q)==list(range(n)) and len(T)==a
    for j,row in enumerate(T):
        assert sorted(row)==list(range(n));moved=[r for r,v in enumerate(row)if r!=v]
        assert len(moved)in(0,3,4) and (j!=0 or not moved)
        if len(moved)==4:assert all(row[row[r]]==r for r in moved)
        assert all((row[r]+1)%n!=rs[j]for r in rs)
    inv=[q.index(r)for r in range(n)];ct=[]
    for row in text:
        deck=inv[:];out=[]
        for x in row:
            out.append(deck[rs[x]]);rot=deck[1:]+deck[:1];deck=[rot[v]for v in T[x]]
        ct.append(out)
    assert ct==p['ciphertext'];assert text==p['crib']
    for g,v in p.get('fixed_names',{}).items():assert q[int(g)]==v
    if p.get('fixed_q')is not None:assert q==p['fixed_q']
    for j,row in p.get('fixed_actions',{}).items():assert T[int(j)]==row
    event('REPLAY',dict(characters=sum(map(len,text)),messages=len(text),key_sha256=sha(json.dumps(key,sort_keys=True).encode()),passed=True))
    return True
