"""MAPSHAPE1269: public puzzle map measurements; no Eye decoder/key fitting."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/fx1271'; R=ROOT/'results/fixedpts_1271_20261110'
START=dt.datetime.fromisoformat(os.environ.get('FX1271_START_UTC','2026-11-10T19:15:12+00:00'))
for p in (G/'tmp',G/'cache',G/'frozen',G/'books',R):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
L=[98,102,117,101,136,123,118,119,113]; N=83; A=27; READERS=[3*a for a in range(A)]
OFF=[sum(L[:b]) for b in range(9)]; CELLS=[(b,t) for b,n in enumerate(L) for t in range(n)]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x):write(R/(n+'.json'),x)
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc); elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,free_bytes=shutil.disk_usage(ROOT).free,**kw)
    with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(stage,round(elapsed,3),kw,flush=True)
    assert elapsed<9000,'2.5_HOUR_CAP'
    assert row['free_bytes']>=6*2**30,'DISK_BELOW_6_GIB'
    return row
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def defs(p,names,ns):
    nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def contract():return read(ROOT/'results/editcells_1267_20261110/REPAIRED_CONTRACT.json')['selections']
def eye():
    x=read(ROOT/'data/derived/messages.json')['messages']
    return [x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
def pure():
    ns=dict(globals())
    defs(G/'frozen/oc1251_common.py',{'DSU','pos','source_partition','implied_runs'},ns)
    defs(G/'frozen/oc1251_closure.py',{'closure'},ns)
    defs(G/'frozen/ec1267_common.py',{'independent'},ns)
    return ns
def explicit(ws,edits):
    # Exact ec1267 Instance.explicit_runs, isolated from historical runtimes.
    ns=dict(globals());tree=ast.parse((G/'frozen/ec1267_model.py').read_text())
    cls=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=='Instance')
    nodes=[x for x in cls.body if isinstance(x,ast.FunctionDef) and x.name in ('removed','explicit_runs')]
    ns['__name__']='ms1269_pinned';exec(compile(ast.fix_missing_locations(ast.Module(body=[ast.ClassDef(name='Branch',bases=[],keywords=[],body=nodes,decorator_list=[])],type_ignores=[])),'pinned_builder','exec'),ns)
    b=ns['Branch']();b.ws=ws;b.atoms=[dict(left=(w['i'],w['s']+k),right=(w['j'],w['t']+k)) for w in ws for k in range(w['n'])]
    return b.explicit_runs(edits)
def source_dsu(ws,base,edits):
    ns=pure();return ns['source_partition'](explicit(ws,edits),base)
class Native:
    def __init__(self,ws,base):
        self.ws=ws;self.base=base;self.atoms=[((w['i'],w['s']+k),(w['j'],w['t']+k)) for w in ws for k in range(w['n'])]
        self.lib=ctypes.CDLL(str(G/'oracle.dylib'));self.fn=self.lib.ms1269_oracle
        P=ctypes.POINTER(ctypes.c_int);self.fn.restype=ctypes.c_char_p;self.fn.argtypes=[P,P,ctypes.c_int,ctypes.c_int,P,ctypes.c_int,P,ctypes.c_int,P,ctypes.c_int]
    def run(self,ct,edits):
        arr=lambda xs:(ctypes.c_int*len(xs))(*xs)
        holes=set(map(tuple,edits));active=[int(a not in holes and b not in holes) for a,b in self.atoms]
        edges=arr([OFF[c[0]]+c[1] for ab in self.atoms for c in ab]);base=arr([OFF[c[0]]+c[1] for ab in self.base for c in ab])
        out=json.loads(self.fn(arr(sum(ct,[])),arr(L),9,N,edges,len(self.atoms),base,len(self.base),arr(active),0))
        assert out['close'] and not out['cores'],'COPY_CLOSURE_COLLISION'
        return out['maps']
def inverse(p):
    q=[0]*len(p)
    for i,j in enumerate(p):q[j]=i
    return q
def compose(p,q):return [p[q[i]] for i in range(len(p))]
def shape(arrows):
    f=dict(map(tuple,arrows));assert len(f)==len(arrows) and len(set(f.values()))==len(f)
    fixed=sorted(x for x,y in f.items() if x==y);seen=set(fixed);chains=[];cycles=[]
    for x in sorted(set(f)-set(f.values())):
        path=[x];seen.add(x)
        while path[-1] in f:path.append(f[path[-1]]);seen.add(path[-1])
        chains.append(path)
    for x in sorted(set(f)-seen):
        if x in seen:continue
        path=[];y=x
        while y not in seen:path.append(y);seen.add(y);y=f[y]
        assert y==x;cycles.append(path)
    moved={v for x,y in f.items() if x!=y for v in (x,y)}
    # Every vertex of a nontrivial arrow must move. Closing each path separately
    # attains this support, so the lower bound is exact over full completions.
    completion=list(range(N))
    for x,y in f.items():completion[x]=y
    for path in chains:completion[path[-1]]=path[0]
    assert sorted(completion)==list(range(N)) and sum(x!=y for x,y in enumerate(completion))==len(moved)
    return dict(defined_arrows=len(f),fixed_points=len(fixed),closed_cycles=sorted([1]*len(fixed)+[len(x) for x in cycles]),nontrivial_closed_cycles=len(cycles),open_chains=sorted(len(x)-1 for x in chains),support_floor=len(moved),support_ceiling=N-len(fixed),rank_floor=sum(len(x)-1 for x in cycles)+sum(len(x)-1 for x in chains),cycle_length_floor=max([1]+[len(x) for x in cycles]+[len(x) for x in chains]))
def geometry_rule(r,d):
    i,p,j,q=[r[k] for k in ('i','s','j','t')]
    if i==j:return dict(product_length=abs(q-p),common_prefix=0,common_suffix=0,rule='same-body interval')
    m=0
    while m<min(p,q) and d.find(OFF[i]+m)==d.find(OFF[j]+m):m+=1
    # Equal suffixes of the entrance prefixes cancel directly; the equal prefix
    # is removed by conjugacy. A physical edit is never a reset.
    h=0
    while h<min(p-m,q-m) and d.find(OFF[i]+p-h-1)==d.find(OFF[j]+q-h-1):h+=1
    return dict(product_length=p+q-2*m-2*h,common_prefix=m,common_suffix=h,rule='reset prefix difference; equal ends cancelled')
def census(maps,d):
    out=[]
    for r in maps:
        s=shape(r['arrows']);g=geometry_rule(r,d);n=g['product_length']
        assert n or s['support_floor']==0
        out.append(dict(**{k:r[k] for k in ('i','s','j','t','n')},**g,**s,average_touch_floor=s['support_floor']/n if n else 0,max_move_touch_floor=math.ceil(s['support_floor']/n) if n else 0))
    return out
def summary(rows):
    active=[r for r in rows if r['product_length']]
    return dict(runs=len(rows),defined_arrows=sum(r['defined_arrows'] for r in rows),fixed_points=sum(r['fixed_points'] for r in rows),total_moved_points=sum(r['support_floor'] for r in rows),longest_cycle=max(r['cycle_length_floor'] for r in rows),closed_cycles=sum(len(r['closed_cycles']) for r in rows),nontrivial_closed_cycles=sum(r['nontrivial_closed_cycles'] for r in rows),longest_chain=max([0]+[max([0]+r['open_chains']) for r in rows]),max_support_floor=max(r['support_floor'] for r in rows),max_average_touch_floor=max(r['average_touch_floor'] for r in rows),max_move_touch_floor=max(r['max_move_touch_floor'] for r in rows),fixed_per_nonzero_run=sum(r['fixed_points'] for r in active)/len(active),mean_support_floor=sum(r['support_floor'] for r in active)/len(active))
