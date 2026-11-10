"""WIDTHSPEC1262: public puzzle return counts; no Eye key fitting or decoding."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, datetime as dt, functools, hashlib, itertools, json, math
import random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/ws1262'
R = ROOT/'results/widthspec_1262_20261110'
for p in (G/'tmp', G/'cache', R): p.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1', PYTHONPYCACHEPREFIX=str(G/'cache'))
import numpy as np
from scipy import stats
START = dt.datetime.fromisoformat('2026-11-10T16:18:55+00:00')
N, A = 83, 27
L = [98,102,117,101,136,123,118,119,113]
READERS = [3*a for a in range(A)]
TREE = [(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
OPEN = [[0]*9 for _ in range(9)]
for i,j,n in TREE: OPEN[i][j] = OPEN[j][i] = n
REP = [[min([b]+[i for i in range(b) if t<OPEN[i][b]]) for t in range(n)] for b,n in enumerate(L)]
MASK = [np.array([r==b for r in row]) for b,row in enumerate(REP)]
BANDS = [(2,3),(4,8),(9,20),(21,40)]
SOURCES = {'en':'results/near_class_replication_20261025/generated/sources/pg1400.txt', 'fi':'results/near_class_replication_20261025/generated/sources/pg11940.txt'}
CORPORA = {}
KINDS = ['L1249'] + [f'W{s}' for s in (3,4,5,6,8,10,12,16,24,32)] + ['C0nd']
SENS = ['Q4','Q8','Q16']
FACTOR = 2*(len(KINDS)+len(SENS))
def read(p): return json.loads(Path(p).read_text())
def write(p,x): Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p); b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def clock(stage, **kw):
    now=dt.datetime.now(dt.timezone.utc); elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,free_bytes=shutil.disk_usage(ROOT).free,**kw)
    with (R/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    print(stage,round(elapsed,3),kw,flush=True)
    assert elapsed<9000,'2.5_HOUR_LIMIT'
    return row
def defs(name,names,namespace):
    p=G/'frozen'/name
    nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),namespace)
# Load pure definitions only. Historical runtime modules are never imported.
defs('rs1248_common.py', ['corpus','source','metrics','inverse','eye'],globals())
return_encode = {}
defs('rs1248_common.py',['encode','physical'],return_encode := dict(globals()))
encode_returns,physical_returns = return_encode['encode'],return_encode['physical']
defs('kc1152_models.py',['readers','banks','encode','decode'],globals())
defs('tc2_1165_models.py',['defect','endpoint','canonical_tape','legal','pulls','physical','uniform_key'],globals())
defs('wd1259_model.py',['wide_local','wide_legal','wide_key'],globals())
KEPT = read(ROOT/'results/retspec_1248_20261110/PILOT.json')['kept']
ACTIVE = [k for k in KEPT if k!='G1']
def reference_path(lang):
    owned=G/'reference'/f'{lang}_C0nd.npz'
    return owned if owned.exists() else ROOT/f'generated/rs1248/{lang}_C0nd.npz'
def key(kind,seed):
    """Exact lane draws; row rejections count only the no-double predicate."""
    if kind=='L1249':
        k=uniform_key(seed); T=k['T']; U=pulls(T); q=k['q']; tries=k['rejection_attempts']; step=1
    elif kind.startswith('W'):
        k=wide_key(seed,int(kind[1:])); T=k['T']; U=pulls(T); q=k['q']; tries=k['rejection_attempts']; step=1
    else:
        rng=random.Random(seed); step=1; step_tries=0; tries=[]; U=[]; T=[]
        if kind.startswith('Q'):
            while True:
                step_tries+=1; step=rng.randrange(1,N)
                if all((r+step)%N!=0 for r in READERS):break
            T=[list(range(N))]; U=[[(r+step)%N for r in range(N)]]
        for a in range(len(U),A):
            count=0
            while True:
                count+=1; t=list(range(N))
                if kind=='C0nd':rng.shuffle(t); u=t[:]
                else:
                    sites=sorted(rng.sample(range(N),int(kind[1:]))); image=sites[:]
                    while True:
                        rng.shuffle(image)
                        if all(x!=y for x,y in zip(sites,image)):break
                    for x,y in zip(sites,image):t[x]=y
                    u=[(x+step)%N for x in t]
                if all(u[r]!=READERS[a] for r in READERS):break
            U.append(u); T.append(t); tries.append(count)
        q=list(range(N)); rng.shuffle(q)
    assert all(sorted(u)==list(range(N)) for u in U)
    assert all(U[a][r]!=READERS[a] for a in range(A) for r in READERS)
    mix=collections.Counter('identity' if defect(t)==0 else 'three_cycle' if sum(i!=x for i,x in enumerate(t))==3 else 'two_swaps' if defect(t)==2 else 'other' for t in T) if kind=='L1249' else {}
    return q,U,dict(row_accepted=len(tries),row_attempted=sum(tries),row_attempts=tries,step=step,step_attempts=locals().get('step_tries',0),mixture=dict(mix))
def packet(kind,lang,index,phase):
    pid={'check':0,'pilot':1,'train':2,'cal':3,'sensitivity_train':4,'sensitivity_cal':5}[phase]
    seed=1262000000000+pid*1000000000+100000000*(lang=='fi')+index
    pt,offsets=source(lang,seed)
    q,U,meta=key(kind,seed+10000000*((KINDS+SENS).index(kind)+1))
    ct=encode(pt,U,q)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    return metrics(ct),dict(seed=seed,offsets=offsets,**meta),pt,q,U,ct
def array(rows,names=ACTIVE):return np.asarray([[r['metrics'][k] for k in names] for r in rows],dtype=float)
def maxstat(tr,cal,points):
    mu=tr.mean(axis=0); sd=np.maximum(tr.std(axis=0,ddof=1),1e-9)
    maxima=np.max(abs((cal-mu)/sd),axis=1)
    z=abs((points-mu)/sd); scores=z.max(axis=1)
    p=np.array([(1+int(np.count_nonzero(maxima>=v)))/(len(maxima)+1) for v in scores])
    return p,scores,z,mu,sd,maxima
def independent(ct):
    gap=[0]*40; first=[0]*40; risk=[0]*40; hist=[0]*N
    for b,row in enumerate(ct):
        pos=collections.defaultdict(list)
        for t,y in enumerate(row):
            pos[y].append(t)
            if REP[b][t]==b:hist[y]+=1
        for pp in pos.values():
            for t,j in itertools.combinations(pp,2):
                if j-t<=40 and REP[b][j]==b:gap[j-t-1]+=1
            for t,j in zip(pp,pp[1:]):
                if j-t<=40 and REP[b][j]==b:first[j-t-1]+=1
        for t,y in enumerate(row):
            for k in range(1,min(40,len(row)-t-1)+1):
                j=t+k
                if REP[b][j]==b and y not in row[t+1:j]:risk[k-1]+=1
    m={f'G{k}':v for k,v in enumerate(gap,1)}
    for lo,hi in BANDS:
        m[f'B{lo}_{hi}']=sum(gap[lo-1:hi]);den=sum(risk[lo-1:hi])
        m[f'H{lo}_{hi}']=sum(first[lo-1:hi])/den if den else 0.0
    for hi in (3,8,20,40):m[f'F_le{hi}']=sum(first[:hi])
    mean=sum(hist)/N;m['chi2']=sum((v-mean)**2/mean for v in hist)
    return m
