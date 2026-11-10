"""Step 1248: public Eye card-return measurements, never a puzzle decoder."""
import os, sys
sys.dont_write_bytecode = True
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k] = '1'
from pathlib import Path
import json, datetime as dt, hashlib, random, math, collections, itertools, re, unicodedata, time
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/rs1248'
R = ROOT/'results/retspec_1248_20261110'
for _p in (G/'tmp',G/'cache',R): _p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',PYTHONPYCACHEPREFIX=str(G/'cache/pyc'))
import numpy as np
from scipy import stats
START = dt.datetime.fromisoformat('2026-11-10T10:32:39+00:00')
N,A = 83,27
L = [98,102,117,101,136,123,118,119,113]
READERS = [3*a for a in range(A)]
# Step 1019's public opening trie; no copy/mask/source-word assertions.
TREE = [(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]
OPEN = [[0]*9 for _ in range(9)]
for _i,_j,_n in TREE: OPEN[_i][_j] = OPEN[_j][_i] = _n
REP = [[min([b]+[i for i in range(b) if t<OPEN[i][b]]) for t in range(n)] for b,n in enumerate(L)]
MASK = [np.array([r==b for r in row]) for b,row in enumerate(REP)]
assert sum(int(x.sum()) for x in MASK)==918
BANDS = [(2,3),(4,8),(9,20),(21,40)]
KINDS = ['C0','C0nd','depth40','bottom82','rot_swap1','rot_swap2','support5','support10','cycle83','cycle83nd','fixed_dest40','fixed_dest82']
SOURCES = {'en':'results/near_class_replication_20261025/generated/sources/pg1400.txt',
           'fi':'results/near_class_replication_20261025/generated/sources/pg11940.txt'}
def write(p,x):
    Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x): write(R/(n+'.json'),x)
def read(p): return json.loads(Path(p).read_text())
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    assert elapsed<10800,'THREE_HOUR_CAP'
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,**kw)
    with (R/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    print(stage,round(elapsed,3),kw,flush=True)
    return row
def inverse(u):
    v=[0]*len(u)
    for x,y in enumerate(u):v[y]=x
    return v
def corpus(lang):
    p=ROOT/SOURCES[lang]
    s=p.read_text(encoding='utf-8-sig')
    a=s.find('*** START OF');b=s.find('*** END OF')
    if a>=0:s=s[s.find('\n',a)+1:b if b>a else None]
    # Both languages use A27; Finnish diacritics are explicitly transliterated.
    s=unicodedata.normalize('NFKD',s.lower())
    s=''.join(c for c in s if not unicodedata.combining(c))
    s=re.sub('[^a-z]+',' ',s)
    return [26 if c==' ' else ord(c)-97 for c in s]
CORPORA={}
def source(lang,seed):
    if lang not in CORPORA:CORPORA[lang]=corpus(lang)
    base=CORPORA[lang];rng=random.Random(seed);out=[];offsets=[]
    for b,n in enumerate(L):
        for _ in range(10000):
            s=rng.randrange(len(base)-n);row=base[s:s+n]
            # Distinct outgoing source letters make the declared fork exact.
            # This is source conditioning, never ciphertext/key selection.
            if all(REP[b][OPEN[i][b]]!=b or row[OPEN[i][b]]!=out[i][OPEN[i][b]] for i in range(b)):
                break
        else:raise RuntimeError('SOURCE_FORK_REJECTION_CAP')
        offsets.append(s);out.append(row)
        for t in range(n):
            if REP[b][t]!=b:row[t]=out[REP[b][t]][t]
    # Earliest representative supplies shared openings, as in 1247. No other
    # passage projection is made; suffixes remain consecutive natural prose.
    for b,row in enumerate(out):
        for t in range(len(row)):
            if REP[b][t]!=b:row[t]=out[REP[b][t]][t]
    for i,j,n in TREE:assert out[i][:n]==out[j][:n] and out[i][n]!=out[j][n]
    return out,offsets
def key(kind,seed):
    rng=random.Random(seed);deck=list(range(N));rng.shuffle(deck);actions=[]
    for a in range(A):
        while True:
            u=list(range(N))
            if kind in ('C0','C0nd'):rng.shuffle(u)
            elif kind.startswith('fixed_dest'):
                rng.shuffle(u);q=int(kind[len('fixed_dest'):]);s=u.index(READERS[a])
                u[q],u[s]=u[s],u[q]
            elif kind in ('depth40','bottom82'):
                # Physical remove-the-read-card and insert at the stated index.
                card=u.pop(READERS[a]);u.insert(40 if kind=='depth40' else 82,card)
            elif kind.startswith('rot_swap'):
                k=int(kind[len('rot_swap'):]);sites=rng.sample(range(N),2*k)
                for x,y in zip(sites[::2],sites[1::2]):u[x],u[y]=u[y],u[x]
                u=[(x+1)%N for x in u]  # U = R o T in pull convention.
            elif kind.startswith('support'):
                k=int(kind[7:]);sites=rng.sample(range(N),k)
                while True:
                    image=sites[:];rng.shuffle(image)
                    if all(x!=y for x,y in zip(sites,image)):break
                for x,y in zip(sites,image):u[x]=y
            elif kind in ('cycle83','cycle83nd'):
                k=rng.randrange(N);u=[(x+k)%N for x in range(N)]
            else:raise ValueError(kind)
            nd=all(u[r]!=READERS[a] for r in READERS)
            if kind in ('C0nd','rot_swap1','rot_swap2','cycle83nd') and not nd:continue
            break
        assert sorted(u)==list(range(N))
        actions.append(u)
    if kind in ('C0nd','depth40','bottom82','rot_swap1','rot_swap2','cycle83nd','fixed_dest40','fixed_dest82'):
        assert all(actions[a][r]!=READERS[a] for a in range(A) for r in READERS)
    return deck,actions
def encode(text,deck,actions,readers=READERS,convention='pre'):
    # Copy of 1247's pull/gather encoder, without its import-time bookkeeping.
    ac=np.asarray(actions,dtype=np.int16);out=[]
    for row in text:
        d=np.asarray(deck,dtype=np.int16);ct=[]
        for a in row:
            if convention=='post':d=d[ac[a]]
            ct.append(int(d[readers[a]]))
            if convention=='pre':d=d[ac[a]]
        out.append(ct)
    return out
def physical(text,deck,actions,readers=READERS,convention='pre'):
    pushes=[inverse(u) for u in actions];out=[]
    for row in text:
        loc=inverse(deck);ct=[]
        for a in row:
            if convention=='post':loc=[pushes[a][x] for x in loc]
            ct.append(loc.index(readers[a]))
            if convention=='pre':loc=[pushes[a][x] for x in loc]
        out.append(ct)
    return out
def metrics(ct,detail=False):
    gap=np.zeros(40,dtype=np.int64);exposure=gap.copy();first=gap.copy();risk=gap.copy()
    hist=np.zeros(N,dtype=np.int64);perbody=[];perglyph=[]
    for b,row0 in enumerate(ct):
        row=np.asarray(row0);mask=MASK[b];n=len(row)
        h=np.bincount(row[mask],minlength=N);hist+=h
        g=[];e=[];f=[];r=[]
        # Distance to next emission of the same glyph, including right censoring.
        nxt=np.full(n,n+100,dtype=int);last={}
        for t in range(n-1,-1,-1):
            if int(row[t]) in last:nxt[t]=last[int(row[t])]
            last[int(row[t])]=t
        for k in range(1,41):
            m=mask[k:];same=row[:-k]==row[k:]
            gi=int(np.count_nonzero(same&m));ei=int(m.sum())
            ri=int(np.count_nonzero((nxt[:-k]>=np.arange(k,n))&m))
            fi=int(np.count_nonzero((nxt[:-k]==np.arange(k,n))&m))
            gap[k-1]+=gi;exposure[k-1]+=ei;first[k-1]+=fi;risk[k-1]+=ri
            g.append(gi);e.append(ei);f.append(fi);r.append(ri)
        if detail:
            perbody.append(dict(body=b,gap=g,exposure=e,first=f,risk=r,histogram=h.tolist(),raw_histogram=np.bincount(row,minlength=N).tolist(),raw_gap=[sum(row0[t]==row0[t+k] for t in range(n-k)) for k in range(1,41)]))
            by=collections.defaultdict(list)
            for t in range(n):
                j=int(nxt[t])
                if j<n:
                    if mask[j]:by[int(row[t])].append(dict(start=t,end=j,gap=j-t))
                else:by[int(row[t])].append(dict(start=t,censored_after=n-1-t))
            perglyph.append(dict(body=b,glyphs=dict(by)))
    bands={f'{lo}_{hi}':int(gap[lo-1:hi].sum()) for lo,hi in BANDS}
    chi=float(np.sum((hist-hist.sum()/N)**2/(hist.sum()/N)))
    values={f'G{k}':int(x) for k,x in enumerate(gap,1)}
    values.update({f'B{k}':v for k,v in bands.items()})
    values['chi2']=chi
    for hi in (3,8,20,40):values[f'F_le{hi}']=int(first[:hi].sum())
    for lo,hi in BANDS:
        den=int(risk[lo-1:hi].sum())
        values[f'H{lo}_{hi}']=float(first[lo-1:hi].sum()/den) if den else 0.0
    if not detail:return values
    return dict(metrics=values,pooled_gap=gap.tolist(),pooled_exposure=exposure.tolist(),first=first.tolist(),risk=risk.tolist(),
                bands={k:dict(count=v,exposure=int(exposure[lo-1:hi].sum())) for (lo,hi),(k,v) in zip(BANDS,bands.items())},
                histogram=hist.tolist(),histogram_emissions=int(hist.sum()),per_body=perbody,per_glyph_first_returns=perglyph)
def packet(kind,lang,index,phase):
    phase_id={'pilot':1,'train':2,'test':3,'verify':4}[phase]
    # All kinds paired on text. All keys independent by kind. No output filtering.
    seed=124800000000+phase_id*1000000000+100000000*(lang=='fi')+index
    text,offsets=source(lang,seed);deck,actions=key(kind,seed+10000000*(KINDS.index(kind)+1))
    ct=encode(text,deck,actions)
    return metrics(ct),dict(seed=seed,offsets=offsets),text,deck,actions,ct
def eye():
    x=read(ROOT/'data/derived/messages.json')['messages']
    names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    ct=[x[n]['values'][1:] for n in names]
    assert list(map(len,ct))==L
    for i,j,n in TREE:assert ct[i][:n]==ct[j][:n] and ct[i][n]!=ct[j][n]
    return ct
