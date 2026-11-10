"""COMMUTEBB1252: public puzzle map facts; no Eye decoder or puzzle key fit."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
from pathlib import Path
import json, hashlib, datetime as dt, random, collections, itertools, time, shutil, subprocess, re, unicodedata, math, ast
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/cb1252'
R=ROOT/'results/commute_backbone_1252_20261110'
START=dt.datetime.fromisoformat('2026-11-10T11:54:48+00:00')
for p in (G/'tmp',G/'cache',R):p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
N=83
L=[98,102,117,101,136,123,118,119,113]
OFF=[sum(L[:b])for b in range(9)]
CELLS=[(b,t)for b,n in enumerate(L)for t in range(n)]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(name,x):write(R/(name+'.json'),x)
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();free=shutil.disk_usage(ROOT).free
    assert elapsed<10800,'THREE_HOUR_CAP'
    assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,free_bytes=free,**kw)
    with (R/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(row)+'\n')
    print(stage,round(elapsed,3),kw,flush=True)
def pin(p,git=True):
    p=Path(p);b=p.read_bytes();rel=str(p.relative_to(ROOT))if p.is_relative_to(ROOT)else str(p)
    z=dict(path=rel,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
    if git and p.is_relative_to(ROOT):
        z['source_commit']=subprocess.check_output(['git','log','-1','--format=%H','--',rel],cwd=ROOT,text=True).strip()
        z['git_blob']=subprocess.check_output(['git','hash-object',rel],cwd=ROOT,text=True).strip()
    return z
def load_defs(path,names):
    # Import selected pure functions only: old modules write their own paths.
    s=(ROOT/path).read_text();t=ast.parse(s)
    nodes=[x for x in t.body if isinstance(x,(ast.ClassDef,ast.FunctionDef))and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),globals())
load_defs('scripts/oc1251_common.py',{'DSU','pos','source_partition','implied_runs'})
def inverse(f):return {y:x for x,y in f.items()}
def compose(f,g):return {x:f[y]for x,y in g.items()if y in f}
def permutation_inverse(p):
    q=[0]*len(p)
    for x,y in enumerate(p):q[y]=x
    return q
def permutation_compose(p,q):return [p[x]for x in q]
def power(p,e):
    out=list(range(len(p)))
    while e:
        if e&1:out=permutation_compose(out,p)
        p=permutation_compose(p,p);e//=2
    return out
def shape(f):
    assert len(set(f.values()))==len(f)
    vertices=set(f)|set(f.values());seen=set();chains=[];cycles=[]
    for x in sorted(set(f)-set(f.values())):
        path=[x];seen.add(x)
        while path[-1]in f:path.append(f[path[-1]]);seen.add(path[-1])
        chains.append(path)
    for x in sorted(vertices-seen):
        if x in seen:continue
        path=[];y=x
        while y not in seen:seen.add(y);path.append(y);y=f[y]
        assert y==x;cycles.append(path)
    lengths=sorted(map(len,cycles));cl=sorted(len(p)-1 for p in chains)
    div=math.lcm(*lengths)if lengths else 1
    bound=max(div,max(cl,default=0)+1)
    return dict(arrows=len(f),cycles=cycles,cycle_lengths=lengths,chains=chains,chain_lengths=cl,
        fixed=sum(x==y for x,y in f.items()),order_divisor=div,order_lower_bound=div*math.ceil(bound/div))
def geometry():
    w=read(ROOT/'results/overlap_1251_20261110/WINDOWS.json')
    c=read(ROOT/'results/overlap_1251_20261110/REBUILT_CONTRACT.json')
    return w['windows'],c['selections']
def survivors():
    # Regenerate every maximal survivor from committed monotone clauses. No
    # generated dependency is required to reproduce the upstream census list.
    from pysat.solvers import Minisat22
    ws,contract=geometry();out={}
    for tag in ('S3','U'):
        ids=list(range(18 if tag=='S3'else 29));clauses=[r['not_all']for r in contract[tag]['copy_flag_clauses']]
        def valid(s):return not any(set(c)<=s for c in clauses)
        mss=[]
        with Minisat22(bootstrap_with=[[-i-1 for i in c]for c in clauses])as solver:
            while solver.solve():
                model=solver.get_model();s={i for i in ids if i+1 in model}
                for i in ids:
                    if i not in s and valid(s|{i}):s.add(i)
                mss.append(sorted(s));solver.add_clause([i+1 for i in ids if i not in s])
        out[tag]=sorted(mss)
        upstream=read(ROOT/f'results/overlap_1251_20261110/CENSUS_{tag}.json')
        assert len(mss)==upstream['summary']['maximal_survivor_count']
        p=ROOT/upstream['full_receipt']['path']
        if p.exists():
            assert pin(p,False)['sha256']==upstream['full_receipt']['sha256']
            assert sorted(read(p)['maximal_surviving_sets'])==out[tag]
    return out
def selections():
    m=read(R/'SURVIVORS.json')['maximal_surviving_sets'];_,c=geometry()
    out=[dict(name='S3_'+str(i).zfill(2),tag='S3',flags=s)for i,s in enumerate(m['S3'])]
    out.append(dict(name='U_backbone',tag='U',flags=c['U']['literal_compatible_backbone']))
    return out
def eye():
    x=read(ROOT/'data/derived/messages.json')['messages']
    return [x[k]['values'][1:]for k in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]

def closed_maps(ct,ws,base):
    """Least inverse-chart closure, then close each constant alignment class.

    Source equality closure and all n+1 before/after states are from1251.
    A class is a maximal touching interval at fixed (body,body,offset).
    Each new inferred arrow is re-posted at every state in its class; chart
    paths therefore compose only at identical (body,clock,glyph) nodes.
    """
    runs=implied_runs(source_partition(ws,base));groups=collections.defaultdict(list)
    for w in runs:groups[w['i'],w['j'],w['t']-w['s']].append(w)
    classes=[]
    for (i,j,delta),rr in sorted(groups.items()):
        chunks=[]
        for w in sorted(rr,key=lambda x:x['s']):
            if chunks and w['s']<=chunks[-1][1]:chunks[-1][1]=max(chunks[-1][1],w['s']+w['n']);chunks[-1][2].append(w)
            else:chunks.append([w['s'],w['s']+w['n'],[w]])
        for s,end,ww in chunks:
            arrows=collections.defaultdict(list)
            for w in ww:
                for k in range(w['n']):arrows[ct[i][w['s']+k],ct[j][w['t']+k]].append([[i,w['s']+k],[j,w['t']+k]])
            classes.append(dict(id=len(classes),i=i,j=j,s=s,t=s+delta,n=end-s,
                arrows=arrows,f={},states=[((i,k),(j,k+delta))for k in range(s,end+1)],source_runs=ww))
    states=sorted({(b,0)for b in range(9)}|{q for c in classes for ab in c['states']for q in ab})
    si={q:k for k,q in enumerate(states)};d=DSU(len(states)*N)
    def node(q,g):return si[q]*N+g
    for b in range(1,9):
        for g in range(N):d.union(node((0,0),g),node((b,0),g))
    def add(c,x,y):
        if x in c['f'] and c['f'][x]!=y:return False
        if y in c['f'].values()and c['f'].get(x)!=y:return False
        c['f'][x]=y
        for a,b in c['states']:d.union(node(a,x),node(b,y))
        return True
    for c in classes:
        for x,y in c['arrows']:
            if not add(c,x,y):return dict(survives=False,reason='direct_nonbijection',classes=[])
    rounds=0
    while True:
        rounds+=1;added=0
        charts={}
        for q in states:
            row={}
            for g in range(N):
                root=d.find(node(q,g))
                if root in row:return dict(survives=False,reason='chart_collision',row=q,glyphs=[row[root],g],classes=[])
                row[root]=g
            charts[q]=row
        for c in classes:
            new=set()
            for a,b in c['states']:
                ra,rb=charts[a],charts[b]
                new.update((ra[r],rb[r])for r in ra.keys()&rb.keys())
            for x,y in sorted(new):
                if c['f'].get(x)==y:continue
                if not add(c,x,y):return dict(survives=False,reason='closed_nonbijection',classes=[])
                added+=1
        if not added:break
    out=[]
    for c in classes:
        origins=[dict(x=x,y=y,coordinates=v)for (x,y),v in sorted(c['arrows'].items())]
        out.append(dict(id=c['id'],i=c['i'],s=c['s'],j=c['j'],t=c['t'],n=c['n'],
            arrows=sorted(map(list,c['f'].items())),observed=origins,source_runs=c['source_runs'],shape=shape(c['f'])))
    return dict(survives=True,runs=runs,classes=out,rounds=rounds,chart_states=len(states))
def squares(maps):
    rows=[];defined=0
    for a,b in itertools.combinations(maps,2):
        f=dict(a['arrows']);g=dict(b['arrows']);fg=compose(f,g);gf=compose(g,f)
        for x in sorted(fg.keys()&gf.keys()):
            defined+=1
            if fg[x]==gf[x]:continue
            rows.append(dict(maps=[a['id'],b['id']],x=x,fg=fg[x],gf=gf[x],failed=True,
                arrows=[[a['id'],x,f[x]],[b['id'],f[x],gf[x]],[b['id'],x,g[x]],[a['id'],g[x],fg[x]]]))
    return dict(defined=defined,failed=len(rows),failures=rows)
