"""Local, bounded bookkeeping for the Eye repeat-map experiment (step 1247)."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[_k] = '1'
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import json, hashlib, datetime, time, random, collections, itertools, math
from functools import lru_cache
ROOT = Path(__file__).resolve().parents[1]
BASE_R = ROOT/'results/eyefacts_1247_20261110'
COHORT = os.environ.get('EF1247_COHORT','poetry_diagnostic')
assert COHORT in ('poetry_diagnostic','prose')
G = ROOT/'generated/ef1247'
R = BASE_R
if COHORT=='prose':G=G/'prose';R=R/'prose'
SEED_SHIFT = 10000000000 if COHORT=='prose' else 0
REPLAY_TAG=os.environ.get('EF1247_REPLAY_TAG','')
if REPLAY_TAG:
    assert len(REPLAY_TAG)<=80 and all(c.isalnum() or c=='_' for c in REPLAY_TAG)
    G=G/'replays'/REPLAY_TAG;R=G/'receipts'
for _p in (G, G/'tmp', G/'cache', R):
    _p.mkdir(parents=True, exist_ok=True)
START = datetime.datetime.fromisoformat('2026-11-10T09:36:49+00:00')
if REPLAY_TAG:
    START=(datetime.datetime.fromisoformat(json.loads((R/'CLOCK.json').read_text())['start_utc']) if (R/'CLOCK.json').exists() else datetime.datetime.now(datetime.timezone.utc))
if (COHORT=='prose' or REPLAY_TAG) and not (R/'CLOCK.json').exists():
    (R/'CLOCK.json').write_text(json.dumps(dict(start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(hours=3)).isoformat(),cohort='corrected natural-prose control cohort; historical diagnostics retained',checkpoints=[]),indent=2)+'\n')
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'))
LENGTHS = [98,102,117,101,136,123,118,119,113]
N = 83
def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()
@lru_cache(maxsize=16)
def read(p):
    return json.loads((ROOT/p).read_text())
def write(p,x):
    p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def dump(name,x):
    write(R/(name+'.json'), x)
def checkpoint(stage, **kw):
    now = datetime.datetime.now(datetime.timezone.utc)
    elapsed = (now-START).total_seconds()
    assert elapsed < 10800, 'Three-hour hard deadline reached'
    p=R/'CLOCK.json';x=json.loads(p.read_text())
    x['checkpoints'].append(dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw))
    write(p,x)
    print(stage, round(elapsed,3), kw, flush=True)
def pin(p):
    b=(ROOT/p).read_bytes()
    return dict(path=p,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
@lru_cache(maxsize=1)
def geometry():
    s=read('results/coreskel3_1225_20261109/SKELETON1225.json')
    a=[dict(id=w['clause'],i=w['i'],s=w['start'],j=w['j'],t=w['other_start'],n=w['length']) for w in s['windows']]
    d=read('results/cleanroom_1242_20261110/SKELETON_DIFF1242.json')
    b=[dict(w) for w in a if d['windows'][w['id']]['in_independent_selected']]
    for i,z in enumerate(d['selected_extra']):
        p,s0,q,t,n=z;b.append(dict(id=18+i,i=p,s=s0,j=q,t=t,n=n))
    assert len(a)==18 and len(b)==25
    return {'S3':a,'D1242':b}
@lru_cache(maxsize=1)
def eye():
    p='data/derived/messages.json'
    x=read(p)['messages']
    names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    ct=[x[n]['values'][1:] for n in names]
    assert list(map(len,ct))==LENGTHS
    return ct
class DSU:
    def __init__(self,n): self.p=list(range(n))
    def find(self,a):
        while self.p[a]!=a:
            self.p[a]=self.p[self.p[a]];a=self.p[a]
        return a
    def union(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.p[max(a,b)]=min(a,b)
@lru_cache(maxsize=1)
def prose():
    # Public reference already present, reused openly; no held-out source claim.
    p=ROOT/('results/near_class_replication_20261025/generated/sources/pg1400.txt' if COHORT=='prose' else 'data/reference_texts/kalevala_english_pg5186.txt')
    if COHORT=='prose':assert hashlib.sha256(p.read_bytes()).hexdigest()=='9a637118af8e953e9764ec603d9b0a032883384d465acac2e27966a80cf1c6f8'
    s=p.read_text(encoding='utf-8-sig')
    import re, unicodedata
    a=s.find('*** START OF');b=s.find('*** END OF')
    if a>=0:s=s[s.find('\n',a)+1:b if b>a else None]
    s=unicodedata.normalize('NFKD',s.lower())
    s=re.sub('[^a-z]+',' ',s)
    return [26 if c==' ' else ord(c)-97 for c in s]
def source(windows,rng,noise=2,mask='S3'):
    base=prose();offsets=[];off=0
    for n in LENGTHS: offsets.append(off);off+=n
    raw=[]
    for n in LENGTHS:
        s=rng.randrange(len(base)-n);raw.extend(base[s:s+n])
    d=DSU(off)
    # Imposed copy coordinates, plus the same public opening and mask classes.
    # Opening/mask ties are reconstructed directly from their ciphertext equality
    # up to clock 49, matching the two frozen source contracts.
    ct=eye()
    for i,j in itertools.combinations(range(9),2):
        k=0
        while k<min(LENGTHS[i],LENGTHS[j]) and ct[i][k]==ct[j][k]:
            d.union(offsets[i]+k,offsets[j]+k);k+=1
    for k in range(49):
        pairs=[(0,1)]
        for i,j in pairs:
            if ct[i][k]==ct[j][k]:d.union(offsets[i]+k,offsets[j]+k)
    if mask=='D1242':
        for (i,k),(j,l) in read('results/cleanroom_1242_20261110/SKELETON_DIFF1242.json')['extra_mask_basis']:
            d.union(offsets[i]+k,offsets[j]+l)
    for w in windows:
        for k in range(w['n']):d.union(offsets[w['i']]+w['s']+k,offsets[w['j']]+w['t']+k)
    assert off-len({d.find(i) for i in range(off)})==({'S3':378,'D1242':404}[mask])
    if mask=='S3':
        for group in read('results/coreskel3_1225_20261109/SKELETON1225.json')['classes']:
            assert len({d.find(offsets[i]+k) for i,k in group})==1
    patched=[raw[d.find(i)] for i in range(off)]
    out=[patched[s:s+n] for s,n in zip(offsets,LENGTHS)]
    eligible=sorted({(w['j'],w['t']+k) for w in windows for k in range(w['n'])})
    edits=rng.sample(eligible,noise)
    for i,k in edits:
        old=out[i][k];new=rng.randrange(26);out[i][k]=new+(new>=old)
    return out,dict(edits=edits,changed_cells=noise,eligible_cells=len(eligible),projection='earliest source character per imposed equality class; then independent different-letter edits')
