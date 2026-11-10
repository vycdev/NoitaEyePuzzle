"""Short-edit relabelling measurements for the Noita puzzle; no text decoding."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/ed1286'; R=ROOT/'results/editdrift_1286_20261111'
START=dt.datetime.fromisoformat('2026-11-10T22:26:51+00:00')
for p in (G/'tmp',G/'cache',G/'books',G/'plants',R):p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
L=[98,102,117,101,136,123,118,119,113]; N=83; A=27
READERS=[3*a for a in range(A)]; OFF=[sum(L[:b]) for b in range(9)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
LAWS=['L1249','W8','W16','C0nd']
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,**kw)
    with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(stage,round(elapsed,2),kw,flush=True)
    assert elapsed<10800,'THREE_HOUR_LIMIT'
    return row
def defs(path,names,ns):
    nodes=[x for x in ast.parse(Path(path).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/eg1279_common.py',{'inverse','compose','Union','partition','Hit','discover'},globals())
exec(compile((ROOT/'scripts/eg1279_priors.py').read_text(),'eg1279_priors.py','exec'))
PAIRS=[(i,j,opening(i,j)) for i in range(9) for j in range(i+1,9)]
def geometry():return read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')
defs(ROOT/'scripts/eg1279_generator.py',{'corpora','tree_source','source','validate_key','packet','roundtrip'},globals())
from pysat.solvers import Minisat22
from pysat.card import ITotalizer
P=ctypes.POINTER(ctypes.c_int)
defs(ROOT/'scripts/eg1279_model.py',{'arr','Instance'},globals())
def contract():return read(ROOT/'results/editcells_1267_20261110/REPAIRED_CONTRACT.json')['selections']
def eye():
    x=read(ROOT/'data/derived/messages.json')['messages']
    return [x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
def intervals(ws,base,edits=()):
    """Union direct equalities, preserving aligned gaps and parent provenance."""
    holes=set(map(tuple,edits));points=collections.defaultdict(lambda:collections.defaultdict(set))
    for a,b in base:
        a,b=sorted((tuple(a),tuple(b)))
        if a[0]!=b[0]:points[a[0],b[0],b[1]-a[1]][a[1]].add('background')
    for w in ws:
        for k in range(w['n']):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            if a not in holes and b not in holes:points[w['i'],w['j'],w['t']-w['s']][w['s']+k].add(w['id'])
    out=[]
    for (i,j,d),pp in sorted(points.items()):
        ordered=sorted(pp);start=last=ordered[0];parents=set(pp[start])
        def emit(s,e,p):out.append(dict(i=i,j=j,s=s,t=s+d,n=e-s,parents=sorted(p,key=str)))
        for t in ordered[1:]:
            if t!=last+1:emit(start,last+1,parents);start=t;parents=set()
            parents.update(pp[t]);last=t
        emit(start,last+1,parents)
    for k,w in enumerate(out):w['run_id']=k
    return out
def partition_lookup(ws,base,edits=()):
    holes=set(map(tuple,edits));edges=list(base)
    for w in ws:
        for k in range(w['n']):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            if a not in holes and b not in holes:edges.append((a,b))
    lookup={tuple(c):z for z,g in enumerate(partition(L,edges)) for c in g}
    return lookup
def arrows(ct,w):
    f={};inv={}
    for k in range(w['n']):
        x=ct[w['i']][w['s']+k];y=ct[w['j']][w['t']+k]
        assert x not in f or f[x]==y,'DIRECT_NONFUNCTION'
        assert y not in inv or inv[y]==x,'DIRECT_NONINJECTIVE'
        f[x]=y;inv[y]=x
    return f
def measure(ct,ws,base,edits=(),agreements=True,closure=False):
    """Frozen primary. A card is a distinct source glyph for each run pair."""
    # Background files encode openings as a spanning tree. All observed shared
    # opening cells are DIRECT arrows even when absent from that storage tree.
    base=list(base)+[[[i,t],[j,t]] for i in range(9) for j in range(i+1,9) for t in range(lcp(ct[i],ct[j]))]
    runs=intervals(ws,base,edits);lookup=partition_lookup(ws,base,edits)
    fs=[arrows(ct,w) for w in runs];pairs=[]
    for a,b in itertools.combinations(range(len(runs)),2):
        x,y=runs[a],runs[b]
        if (x['i'],x['j'],x['t']-x['s'])!=(y['i'],y['j'],y['t']-y['s']):continue
        if x['s']>y['s']:a,b=b,a;x,y=y,x
        end=x['s']+x['n'];assert end<y['s']
        d=x['t']-x['s']
        unknown=[t for t in range(end,y['s']) if lookup[x['i'],t]!=lookup[x['j'],t+d]]
        n=2*len(unknown)
        if not 1<=n<=4:continue
        common=sorted(set(fs[a])&set(fs[b]))
        r=dict(left_run=a,right_run=b,i=x['i'],j=x['j'],offset=d,n=n,gap_clocks=unknown,left=[x['s'],end],right=[y['s'],y['s']+y['n']],common_cards=common,cards=len(common))
        if agreements:
            r['arrows']=[[c,fs[a][c],fs[b][c]] for c in common];r['agreements']=sum(fs[a][c]==fs[b][c] for c in common)
        pairs.append(r)
    out=dict(runs=runs,pairs=pairs,eligible_pairs=len(pairs),informative_pairs=sum(r['cards']>0 for r in pairs),cards=sum(r['cards'] for r in pairs))
    if agreements:
        out['agreements']=sum(r['agreements'] for r in pairs);out['primary']=out['agreements']/out['cards'] if out['cards'] else None
        out['per_n']={str(n):dict(pairs=sum(r['n']==n for r in pairs),agreements=sum(r['agreements'] for r in pairs if r['n']==n),cards=sum(r['cards'] for r in pairs if r['n']==n)) for n in (2,4)}
        if closure:
            result=independent(ct,ws,base,edits,detail=True);assert result['survives']
            ff=[]
            for w in runs:
                rs=[r for r in result['runs'] if (r['i'],r['j'],r['t']-r['s'])==(w['i'],w['j'],w['t']-w['s']) and r['s']<=w['s'] and r['s']+r['n']>=w['s']+w['n']]
                assert rs;assert all(r['arrows']==rs[0]['arrows'] for r in rs);ff.append(dict(rs[0]['arrows']))
            sec=[]
            for p in pairs:
                f,g=ff[p['left_run']],ff[p['right_run']];common=sorted(set(f)&set(g))
                sec.append(dict(left_run=p['left_run'],right_run=p['right_run'],n=p['n'],cards=len(common),agreements=sum(f[c]==g[c] for c in common),arrows=[[c,f[c],g[c]] for c in common]))
            cards=sum(p['cards'] for p in sec);hits=sum(p['agreements'] for p in sec)
            out['closure_secondary']=dict(pairs=sec,cards=cards,agreements=hits,primary=hits/cards if cards else None)
    return out
def sample(m,target,seed):
    bits=[int(x==y) for p in m['pairs'] for _,x,y in p.get('arrows',[])]
    if len(bits)<target:return dict(available=len(bits),sampled=len(bits),value=None,reason='INSUFFICIENT_COMMON_CARDS')
    chosen=random.Random(seed).sample(bits,target)
    return dict(available=len(bits),sampled=target,value=sum(chosen)/target,reason=None)
def spread(v):
    v=sorted(v)
    if not v:return None
    out=[]
    for q in (.05,.5,.95):
        z=(len(v)-1)*q;a=math.floor(z);b=math.ceil(z);out.append(v[a]+(z-a)*(v[b]-v[a]))
    return out
