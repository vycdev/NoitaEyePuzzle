"""Step1251 public puzzle copy census; no key fitting or decoding."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k] = '1'
from pathlib import Path
import json, hashlib, datetime as dt, random, collections, itertools, time, shutil, subprocess, re, unicodedata
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/oc1251'
R = ROOT/'results/overlap_1251_20261110'
START = dt.datetime.fromisoformat('2026-11-10T11:25:54+00:00')
for p in (G/'tmp',G/'cache',R):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
L = [98,102,117,101,136,123,118,119,113]
OFF = [sum(L[:b]) for b in range(9)]
CELLS = [(b,t) for b,n in enumerate(L) for t in range(n)]
N = 83
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x):write(R/(n+'.json'),x)
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    assert elapsed<10800,'THREE_HOUR_CAP'
    free=shutil.disk_usage(ROOT).free
    assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,free_bytes=free,**kw)
    with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
    print(stage,round(elapsed,3),kw,flush=True)
def pin(p,git=True):
    p=Path(p);v=p.read_bytes();s=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)
    x=dict(path=s,bytes=len(v),sha256=hashlib.sha256(v).hexdigest())
    if git and p.is_relative_to(ROOT):
        x['source_commit']=subprocess.check_output(['git','log','-1','--format=%H','--',s],cwd=ROOT,text=True).strip()
        x['git_blob']=subprocess.check_output(['git','hash-object',s],cwd=ROOT,text=True).strip()
    return x
class DSU:
    def __init__(self,n):self.p=list(range(n));self.sz=[1]*n
    def find(self,x):
        while self.p[x]!=x:self.p[x]=self.p[self.p[x]];x=self.p[x]
        return x
    def union(self,a,b):
        a,b=self.find(a),self.find(b)
        if a==b:return False
        if self.sz[a]<self.sz[b]:a,b=b,a
        self.p[b]=a;self.sz[a]+=self.sz[b];return True
def pos(c):return OFF[c[0]]+c[1]
def windows():
    a=read(ROOT/'results/coreskel3_1225_20261109/SKELETON1225.json')
    out=[dict(id=w['clause'],i=w['i'],s=w['start'],j=w['j'],t=w['other_start'],n=w['length'])for w in a['windows']]
    d=read(ROOT/'results/cleanroom_1242_20261110/SKELETON_FREEZE1242.json')
    selected=[]
    for w in d['windows']:
        z=dict(i=w['left'][0],s=w['left'][1],j=w['right'][0],t=w['right'][1],n=w['length'])
        match=next((v for v in out if all(v[k]==z[k]for k in z)),None)
        if match is None:z['id']=len(out);out.append(z);match=z
        selected.append(match['id'])
    # Freeze the established 1247 ID numbering for all added discovery windows.
    extras=read(ROOT/'results/cleanroom_1242_20261110/SKELETON_DIFF1242.json')['selected_extra']
    assert [[w[k]for k in ('i','s','j','t','n')]for w in out[18:]]==extras
    assert len(out)==29 and len(selected)==25
    return out,dict(S3=list(range(18)),discovery=selected,D=selected,U=list(range(29)))
def bases():
    s=read(ROOT/'results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json')
    d=read(ROOT/'results/cleanroom_1242_20261110/SKELETON_FREEZE1242.json')
    return dict(S3=s['opening']+s['mask'],discovery=d['opening']+d['mask'],D=d['opening']+d['mask'],U=d['opening']+d['mask'])
def source_partition(ws,base,holes=()):
    d=DSU(sum(L))
    holes=set(map(tuple,holes))
    for a,b in base:
        if tuple(a)not in holes and tuple(b)not in holes:d.union(pos(a),pos(b))
    for w in ws:
        for k in range(w['n']):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            if a not in holes and b not in holes:d.union(pos(a),pos(b))
    return d
def implied_runs(d):
    groups=collections.defaultdict(list)
    for p in range(sum(L)):groups[d.find(p)].append(p)
    pairs={}
    for members in groups.values():
        for a,b in itertools.combinations(members,2):pairs[a,b]=True
    runs=[]
    for a,b in sorted(pairs):
        i,s=CELLS[a];j,t=CELLS[b]
        if s>0 and t>0 and (a-1,b-1)in pairs:continue
        n=1
        while s+n<L[i] and t+n<L[j] and (a+n,b+n)in pairs:n+=1
        runs.append(dict(i=i,s=s,j=j,t=t,n=n))
    return runs
def eye():
    x=read(ROOT/'data/derived/messages.json')['messages']
    ct=[x[n]['values'][1:]for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
    assert list(map(len,ct))==L
    return ct
