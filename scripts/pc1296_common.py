"""PHASECOV1296: copied PHASEPOS statistics; ciphertext-only puzzle statistics and synthetic controls."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k] = '1'
import ast, collections, datetime as dt, hashlib, html, itertools, json, math, random, re, subprocess, time, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/pc1296'
R = ROOT/'results/phasecov_1296_20261111'
START = dt.datetime.fromisoformat('2026-11-11T02:30:10+00:00')
for p in (G, G/'tmp', G/'cache', G/'books', R): p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
import numpy as np
N,A = 83,27
L = [98,102,117,101,136,123,118,119,113]
READERS = [3*j for j in range(A)]
NODES = [(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
def read(p): return json.loads(Path(p).read_text())
def write(p,x): Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed))+'\n')
    print(stage,round(elapsed,2),flush=True)
    assert elapsed<9000,'TWO_AND_HALF_HOUR_CAP'
def defs(path,names,ns):
    nodes=[x for x in ast.parse(Path(path).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def inverse(p):
    q=[0]*len(p)
    for i,j in enumerate(p):q[j]=i
    return q
def lcp(a,b):return next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def opening(i,j):
    if i<3:return 24 if j<3 else 2
    if i>=6:return 20
    if i in (4,6,7,8) and j in (4,6,7,8):return 9
    return 5
PAIRS=[(i,j,opening(i,j)) for i in range(9) for j in range(i+1,9)]
defs(ROOT/'scripts/eg1279_common.py',{'Union','partition'},globals())
def geometry():return read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')
defs(ROOT/'scripts/eg1279_generator.py',{'tree_source','source'},globals())
base=dict(random=random,inverse=inverse)
defs(ROOT/'scripts/tq1283_common.py',{'defect','readers','legal','keygen','encrypt','decrypt'},base)

def draw_key(seed,law='L1249',generic=False):
    rng=random.Random(seed+700000000000000)
    rs=READERS[:];reader_tries=1
    if generic:
        # Identity letter zero and the universal no-double prior require this.
        while True:
            rs=rng.sample(range(N),A)
            if (rs[0]-1)%N not in rs:break
            reader_tries+=1
    ns=dict(base);ns['readers']=lambda n,a=27:rs
    for name in ('legal','keygen'):
        f=base[name];ns[name]=type(f)(f.__code__,ns,name,f.__defaults__)
    if law in ('L1249','C0nd'):
        key,attempts=ns['keygen'](seed,N,law=law)
    elif law=='ADVANCE':key=dict(q=rng.sample(range(N),N),T=[list(range(N)) for _ in range(A)]);attempts=[]
    else:
        s=int(law[1:]);T=[list(range(N))];attempts=[]
        for a in range(1,A):
            tries=0
            while True:
                tries+=1;sites=sorted(rng.sample(range(N),s));images=sites[:]
                while True:
                    rng.shuffle(images)
                    if all(x!=y for x,y in zip(sites,images)):break
                row=list(range(N))
                for x,y in zip(sites,images):row[x]=y
                if all((row[r]+1)%N!=rs[a] for r in rs):break
            T.append(row);attempts.append(tries)
        key=dict(q=rng.sample(range(N),N),T=T)
    moves=[[(x+1)%N for x in row] for row in key['T']]
    assert all(moves[a][r]!=rs[a] for a in range(A) for r in rs)
    return key,rs,moves,dict(reader_attempts=reader_tries,row_attempts=attempts)

def encode(pt,key,rs,moves):
    out=[]
    for row in pt:
        deck=key['q'][:];ct=[]
        for a in row:ct.append(deck[rs[a]]);deck=[deck[x] for x in moves[a]]
        out.append(ct)
    return out
def decode(ct,key,rs,moves):
    pushes=[inverse(u) for u in moves];lookup={r:a for a,r in enumerate(rs)};out=[]
    for row in ct:
        positions=inverse(key['q']);text=[]
        for y in row:
            a=lookup[positions[y]];text.append(a);positions=[pushes[a][p] for p in positions]
        out.append(text)
    return out
def check(ct,pt,key,rs,moves):
    assert decode(ct,key,rs,moves)==pt
    assert encode(pt,key,rs,moves)==ct
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    assert all(lcp(ct[i],ct[j])==d for i,j,d in PAIRS)

def node_cells():
    # A node is the complete path ending in its emitted glyph. Collapse only
    # the prescribed common opening, never later accidental aligned matches.
    edges=[[[i,t],[j,t]] for i,j,d in PAIRS for t in range(d)]
    return [tuple(min(v)) for v in partition(L,edges)]
CELLS=node_cells()
TIMES=np.array([t for b,t in CELLS]);BODIES=np.array([b for b,t in CELLS])
WINDOWS=[24,48,136]
FEATURES=[f'w{w}:mod{m}' for w in WINDOWS for m in range(2,8)]+[f'w{w}:fourier{k}' for w in WINDOWS for k in range(1,42)]+[f'w{w}:fourier_max' for w in WINDOWS]

def statistics(ct):
    glyphs=np.array([ct[b][t] for b,t in CELLS]);mods=[];powers=[];maxes=[]
    for w in WINDOWS:
        use=TIMES<w;t=TIMES[use];y=glyphs[use];ng=np.bincount(y,minlength=N);present=ng>0
        for m in range(2,8):
            exposure=np.bincount(t%m,minlength=m)/len(t)
            obs=np.bincount(y*m+t%m,minlength=N*m).reshape(N,m)
            expected=ng[:,None]*exposure
            mods.append(float(np.sum((obs[present]-expected[present])**2/expected[present])))
        obs=np.bincount(y*N+t%N,minlength=N*N).reshape(N,N)
        z=np.fft.rfft(obs,axis=1)[:,1:42]
        exposure=np.bincount(t%N,minlength=N)/len(t);mu=np.fft.rfft(exposure)[1:42]
        z-=ng[:,None]*mu
        pow=np.sum(abs(z[present])**2/ng[present,None],axis=0)/(1-abs(mu)**2)
        powers.extend(map(float,pow));maxes.append(float(max(pow)))
    return np.array(mods+powers+maxes)

def corpora():
    out=collections.defaultdict(list)
    for b in read(ROOT/'results/phasepos_1293_20261111/SOURCES.json')['books']:
        assert pin(ROOT/b['body']['path'])==b['body']
        s=unicodedata.normalize('NFKD',(ROOT/b['body']['path']).read_text().lower()).encode('ascii','ignore').decode()
        s=' '.join(re.sub('[^a-z]+',' ',s).split())
        out[b['language']].append((b['id'],[26 if c==' ' else ord(c)-97 for c in s]))
    return out
def plant(corpus,lang,model,law,seed,index=0):
    book,body=corpus[lang][index%len(corpus[lang])];pt,provenance=source(body,seed,model)
    key,rs,moves,meta=draw_key(seed+10**13,law='L1249' if law=='GENERIC' else law,generic=law=='GENERIC')
    ct=encode(pt,key,rs,moves)
    check(ct,pt,key,rs,moves)
    weights=collections.Counter(sum(pt,[]));support=[sum(x!=i for i,x in enumerate(row)) for row in key['T']]
    rate=sum(weights[a]*support[a]/N for a in range(A))/sum(L)
    return ct,dict(seed=seed,book=book,language=lang,model=model,law=law,mean_card_disturbance_rate=rate,reader_set=rs,key_metadata=meta),dict(plaintext=pt,key=key,moves=moves)

def shuffle_positions(ct,seed):
    # Each suffix multiset and the complete opening tree are preserved exactly.
    rng=random.Random(seed);out=[row[:] for row in ct];tries=[]
    for b,row in enumerate(ct):
        cut=max(d for i,j,d in PAIRS if b in (i,j))+1
        suffix=row[cut:];n=0
        while True:
            n+=1;rng.shuffle(suffix);cand=row[:cut]+suffix
            if all(x!=y for x,y in zip(cand,cand[1:])):break
            assert n<1000000,'SHUFFLE_LIMIT'
        out[b]=cand;tries.append(n)
    assert all(lcp(out[i],out[j])==d for i,j,d in PAIRS)
    assert all(collections.Counter(a)==collections.Counter(b) for a,b in zip(out,ct))
    return out,tries
