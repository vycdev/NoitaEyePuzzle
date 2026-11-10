"""EDITCELLS1267: necessary copy constraints for the Noita newspaper-style puzzle.

No Eye key fitting, text guessing or decoding. All task writes stay owned.
"""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[k] = '1'
from pathlib import Path
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/ec1267'
R = ROOT/'results/editcells_1267_20261110'
START = dt.datetime.fromisoformat('2026-11-10T17:56:52+00:00')
for p in (G/'tmp',G/'cache',G/'frozen',R): p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
L = [98,102,117,101,136,123,118,119,113]
N = 83
OFF = [sum(L[:b]) for b in range(9)]
CELLS = [(b,t) for b,n in enumerate(L) for t in range(n)]
def read(p): return json.loads(Path(p).read_text())
def write(p,x): Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x): write(R/(n+'.json'),x)
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc); elapsed=(now-START).total_seconds()
    x=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,free_bytes=shutil.disk_usage(ROOT).free,**kw)
    with (R/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(x)+'\n')
    print(stage,round(elapsed,3),kw,flush=True)
    assert elapsed<10800,'THREE_HOUR_CAP'
    assert x['free_bytes']>=6*2**30,'DISK_BELOW_6_GIB'
    return x
def pin(p):
    p=Path(p); data=p.read_bytes(); rel=str(p.relative_to(ROOT))
    return dict(path=rel,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),source_commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],text=True).strip(),git_blob=subprocess.check_output(['git','hash-object',rel],text=True).strip())
def geometry():
    return read(ROOT/'results/overlap_1251_20261110/WINDOWS.json')['windows'],read(ROOT/'results/overlap_1251_20261110/REBUILT_CONTRACT.json')['selections']
def eye():
    x=read(ROOT/'data/derived/messages.json')['messages']
    return [x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)

def independent(ct,ws,base,edits=(),detail=False,n=83):
    """Independent flood-fill source/chart closure; no native proof machinery."""
    lens=list(map(len,ct)); off=[sum(lens[:b]) for b in range(len(ct))]
    cells=[(b,t) for b,nn in enumerate(lens) for t in range(nn)]
    def pos(c): return off[c[0]]+c[1]
    holes=set(map(tuple,edits)); graph=[set() for _ in cells]
    edges=list(base)
    for w in ws:
        for k in range(w['n']):
            a=(w['i'],w['s']+k); b=(w['j'],w['t']+k)
            if a not in holes and b not in holes: edges.append((a,b))
    for a,b in edges: graph[pos(a)].add(pos(b)); graph[pos(b)].add(pos(a))
    labels=[-1]*len(cells); groups=[]
    for v in range(len(cells)):
        if labels[v]>=0: continue
        group=[]; stack=[v]; labels[v]=len(groups)
        while stack:
            x=stack.pop(); group.append(x)
            for y in graph[x]:
                if labels[y]<0: labels[y]=labels[v]; stack.append(y)
        groups.append(group)
    pairs={tuple(sorted(p)) for g in groups for p in itertools.combinations(g,2)}
    runs=[]; chart=collections.defaultdict(set)
    def tie(a,b): chart[a].add(b); chart[b].add(a)
    for b in range(1,len(ct)):
        for g in range(n): tie((0,0,g),(b,0,g))
    for a,b in sorted(pairs):
        i,s=cells[a]; j,t=cells[b]
        if s and t and (a-1,b-1) in pairs: continue
        nn=1
        while s+nn<lens[i] and t+nn<lens[j] and (a+nn,b+nn) in pairs: nn+=1
        arrows=sorted({(ct[i][s+k],ct[j][t+k]) for k in range(nn)})
        runs.append(dict(i=i,s=s,j=j,t=t,n=nn,arrows=arrows))
        for k in range(nn+1):
            for x,y in arrows: tie((i,s+k,x),(j,t+k,y))
    seen=set(); colliding=set(); component={}; comp=0
    for v in list(chart):
        if v in seen: continue
        stack=[v];seen.add(v); rows={}
        while stack:
            x=stack.pop(); component[x]=comp; row=x[:2]
            if row in rows and rows[row]!=x[2]: colliding.add(row)
            rows[row]=x[2]
            for y in chart[x]:
                if y not in seen: seen.add(y);stack.append(y)
        comp+=1
    result=dict(survives=not colliding,colliding_rows=len(colliding))
    if detail:
        for r in runs:
            left={component.get((r['i'],r['s'],x),('l',x)):x for x in range(n)}
            r['arrows']=[[left[component[(r['j'],r['t'],y)]],y] for y in range(n) if (r['j'],r['t'],y) in component and component[(r['j'],r['t'],y)] in left]
        result.update(runs=runs,source_classes=groups)
    return result
