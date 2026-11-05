"""Independent rebuilding. No import of1057,1058 or1061 scientific code."""
from rt1065_common import *
import ctypes, numpy as np

def build():
    env=dict(os.environ,TMPDIR=str(G),TMP=str(G),TEMP=str(G))
    for src,dst in [(ROOT/'scripts/rt1065_native.cpp',G/'independent.dylib'),(ROOT/'scripts/m61_core751.cpp',G/'frozen751.dylib')]:
        subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(src),'-o',str(dst)],check=True,env=env)
def independent_detect(packet):
    arr=np.array(sum(packet,[]),dtype=np.int32);length=np.array(list(map(len,packet)),dtype=np.int32)
    out=np.zeros((8192,10),dtype=np.int32);maps=np.zeros((8192,83),dtype=np.int32)
    lib=ctypes.CDLL(str(G/'independent.dylib'));fn=lib.detect1065;fn.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int]
    n=fn(arr.ctypes.data,length.ctypes.data,out.ctypes.data,maps.ctypes.data,8192);assert n>=0
    return [dict(zip(['i','j','s','t','u','v','d','n','rich','literal'],map(int,r)),arrows=[[x,int(y)] for x,y in enumerate(f) if y>=0]) for r,f in zip(out[:n],maps[:n])]
def frozen_detect(packet):
    class Hit(ctypes.Structure):_fields_=[(k,ctypes.c_int) for k in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',ctypes.c_int*83)]
    arr=np.array(sum(packet,[]),dtype=np.int32);out=(Hit*8192)();fn=ctypes.CDLL(str(G/'frozen751.dylib')).discover
    fn.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int];n=fn(arr.ctypes.data,out,8192);assert n>=0
    return [dict({k:getattr(h,k) for k in ['i','j','s','t','u','v','d','n','rich','literal']},arrows=[[x,y] for x,y in enumerate(h.f) if y>=0]) for h in out[:n]]
def getmaps(hits):return [dict(h['arrows']) for h in hits]
def components(maps,n=83):
    roots=list(range(n))
    def root(a):
        while roots[a]!=a:roots[a]=roots[roots[a]];a=roots[a]
        return a
    for f in maps:
        for a,b in f.items():roots[root(a)]=root(b)
    groups=collections.defaultdict(list)
    for a in range(n):groups[root(a)].append(a)
    return sorted(groups.values(),key=lambda p:(-len(p),p))
def paths(f):
    incoming=set(f.values());seen=set();opened=[];closed=[]
    for a in sorted(set(f)-incoming):
        path=[a]
        while path[-1] in f:path.append(f[path[-1]])
        seen.update(path);opened.append(path)
    for a in sorted(set(f)-seen):
        if a in seen:continue
        cycle=[a];b=f[a]
        while b!=a:cycle.append(b);b=f[b]
        seen.update(cycle);closed.append(cycle)
    return dict(domain=len(f),fixed=sorted(a for a in f if f[a]==a),open_paths=opened,closed_cycles=closed)
def closure(hits):
    edges=collections.defaultdict(list)
    for k,h in enumerate(hits):
        edges[h['i']].append((h['j'],h['s'],h['t'],h['d'],2*k))
        edges[h['j']].append((h['i'],h['u'],h['v'],-h['d'],2*k+1))
    cycles=set()
    def visit(root,v,vertices,delta,lo,hi,w):
        for b,s,t,d,k in edges[v]:
            if w and k==(w[-1]^1):continue
            left=max(lo,s-delta);right=min(hi,t-delta)
            if left>=right:continue
            nw=w+(k,)
            if b==root and len(nw)>=2 and delta+d==0:
                inv=tuple(x^1 for x in nw[::-1]);cycles.add(min([nw[j:]+nw[:j] for j in range(len(nw))]+[inv[j:]+inv[:j] for j in range(len(inv))]))
            elif b not in vertices and len(nw)<8:visit(root,b,vertices|{b},delta+d,left,right,nw)
    for a in range(9):visit(a,a,{a},0,-100000,100000,())
    return dict(total=len(cycles),by_depth=dict(sorted(collections.Counter(map(len,cycles)).items())),words=[list(w) for w in sorted(cycles)])
def merged(hits):
    groups=[]
    for key in sorted({(h['i'],h['j'],h['d']) for h in hits}):
        current=[]
        for idx,h in sorted(enumerate(hits),key=lambda z:z[1]['s']):
            if (h['i'],h['j'],h['d'])!=key:continue
            if current and h['s']>max(x[1]['t'] for x in current):groups.append(current);current=[]
            current.append((idx,h))
        if current:groups.append(current)
    out=[];conflicts=[]
    for group in groups:
        idx,h=group[0];start=min(z['s'] for _,z in group);end=max(z['t'] for _,z in group)
        z=dict(h,s=start,t=end,u=start+h['d'],v=end+h['d'],n=end-start,members=[k for k,_ in group]);out.append(z)
        f=collections.defaultdict(set);g=collections.defaultdict(set)
        for _,q in group:
            for a,b in q['arrows']:f[a].add(b);g[b].add(a)
        bad=dict(domain={str(a):sorted(bs) for a,bs in f.items() if len(bs)>1},range={str(b):sorted(as_) for b,as_ in g.items() if len(as_)>1})
        if bad['domain'] or bad['range']:conflicts.append(dict(members=z['members'],**bad))
    return dict(windows=out,conflicts=conflicts,closures=closure(out))
def commutation(hits,legacy=False):
    named={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
    defined=bad=0
    for a,b in itertools.combinations(hits,2):
        if legacy and all((h['i'],h['j'],h['s'],h['u'],h['n']) in named for h in [a,b]):continue
        f,g=getmaps([a,b])
        for x in f.keys()&g.keys():
            if g[x] in f and f[x] in g:defined+=1;bad+=f[g[x]]!=g[f[x]]
    return dict(defined=defined,noncommuting=bad)
def word(maps,bound,active=None):
    active=active if active is not None else list(range(83))
    arr=np.array([[f.get(x,-1) for x in range(83)] for f in maps],dtype=np.int32)
    act=np.array([x in active for x in range(83)],dtype=np.int32);w=np.zeros(4,dtype=np.int32);image=np.zeros(83,dtype=np.int32)
    fn=ctypes.CDLL(str(G/'independent.dylib')).word1065;fn.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
    n=fn(arr.ctypes.data,len(maps),act.ctypes.data,bound,w.ctypes.data,image.ctypes.data)
    if not n:return None
    codes=list(map(int,w[:n]));result={x:x for x in range(83)}
    for c in codes:
        f=maps[c//2] if c%2==0 else {b:a for a,b in maps[c//2].items()}
        result={x:f[y] for x,y in result.items() if y in f}
    assert result=={x:int(y) for x,y in enumerate(image) if y>=0}
    fixed=[x for x,y in result.items() if x==y and x in active];moved=[[x,y] for x,y in result.items() if x!=y]
    assert len(fixed)>bound and moved
    return dict(word=codes,fixed_active=fixed,moved=moved,arrows=sorted(result.items()),bound=bound)

def partition(maps,b,seconds=30):
    """Reduce transported unordered-pair equivalences BEFORE building SAT.
    e_xy means x,y belong to the same size-b block. Map bijections identify
    e_xy=e_f(x)f(y); row sums and transitivity exactly characterize partitions.
    """
    from ortools.sat.python import cp_model
    forced=sorted({x for f in maps for a,c in f.items() if a!=c for x in [a,c]})
    if len(forced)>81:return dict(status='INFEASIBLE',reason='More than81 forced active labels')
    inactive_options=list(itertools.combinations(sorted(set(range(83))-set(forced)),83-81))
    # Choosing the two fixed singleton labels is part of arbitrary labelling.
    results=[]
    for inactive in inactive_options:
        active=sorted(set(range(83))-set(inactive));pairs=list(itertools.combinations(active,2));index={p:k for k,p in enumerate(pairs)};parent=list(range(len(pairs)))
        def root(x):
            while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
            return x
        def pair(a,c):return index[(min(a,c),max(a,c))]
        for f in maps:
            if any((a in inactive or c in inactive) and a!=c for a,c in f.items()):raise AssertionError('inactive moved')
            dom=sorted(set(f)&set(active))
            for a,c in itertools.combinations(dom,2):
                u,v=root(pair(a,c)),root(pair(f[a],f[c]));parent[u]=v
        ids={r:k for k,r in enumerate(sorted({root(i) for i in range(len(pairs))}))};cls={p:ids[root(i)] for p,i in index.items()}
        rows=[collections.Counter(cls[(min(a,c),max(a,c))] for c in active if a!=c) for a in active]
        false={k for row in rows for k,w in row.items() if w>b-1}
        # A deterministic contradiction is an exact certificate, independent of CP.
        if any(sum(w for k,w in row.items() if k not in false)<b-1 for row in rows):
            results.append(dict(status='INFEASIBLE',inactive=list(inactive),pair_classes=len(ids),forced_false=sorted(false),reason='row capacity below block degree',row_capacity=[sum(w for k,w in row.items() if k not in false) for row in rows]));continue
        model=cp_model.CpModel();var=[model.new_bool_var('p'+str(k)) for k in range(len(ids))]
        for k in false:model.add(var[k]==0)
        for row in rows:model.add(sum(w*var[k] for k,w in row.items())==b-1)
        clauses=set()
        for a,c,d in itertools.combinations(active,3):
            x,y,z=[cls[(min(i,j),max(i,j))] for i,j in [(a,c),(a,d),(c,d)]]
            for p,q,r in [(x,y,z),(x,z,y),(y,z,x)]:
                if r in (p,q) or p in false or q in false:continue
                clauses.add((min(p,q),max(p,q),r))
        for p,q,r in clauses:model.add_bool_or([var[p].Not(),var[q].Not(),var[r]])
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=seconds;solver.parameters.random_seed=1065000011
        status=solver.solve(model);res=dict(status=solver.status_name(status),inactive=list(inactive),pair_classes=len(ids),clauses=len(clauses),seconds=solver.wall_time)
        if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
            blocks=[];used=set()
            for a in active:
                if a in used:continue
                block=[a]+[c for c in active if c!=a and solver.value(var[cls[(min(a,c),max(a,c))]])];assert len(block)==b;used.update(block);blocks.append(sorted(block))
            lookup={a:k for k,block in enumerate(blocks) for a in block}
            assert len(used)==81 and all((lookup[a]==lookup[c])==(lookup[f[a]]==lookup[f[c]]) for f in maps for a,c in itertools.combinations(sorted(set(f)&set(active)),2))
            res['blocks']=blocks;return res
        results.append(res)
    status='INFEASIBLE' if all(r['status']=='INFEASIBLE' for r in results) else 'UNKNOWN'
    return dict(status=status,choices=results)

MACHINES=['AQ82','AT82','ABIT82','AQ41','DTRI','S3C7C41','W13C5','SD_TRIT','FOLDMOB','RAILRING','SD_TRIPLE','WALL9']
def predicates(hits,blocks=True):
    maps=getmaps(hits);cc=components(maps);active=sorted(x for c in cc if len(c)>1 for x in c)
    affine=word(maps,1);affine81=word(maps,1,active);projective=word(maps,2,active)
    # On an even ring a nonidentity half-turn has no fixed points either.
    # A global fixed singleton is never counted as an active fixed point.
    dihedral=[]
    for k,f in enumerate(maps):
        fixed=[a for a in f if f[a]==a and a in active]
        path=next(([a,f[a],f[f[a]]] for a in f if f[a]!=a and f[a] in f and f[f[a]]!=a),None)
        if fixed and path:dihedral.append(dict(map=k,fixed=fixed,path=path))
    out={m:dict(refuted=bool(affine),certificate=affine,method='affine_word') for m in MACHINES[:4]}
    # D83 is an affine subgroup, so the independent affine word is a sound fallback.
    out['DTRI']=dict(refuted=bool(dihedral or affine),certificate=dihedral[0] if dihedral else affine,method='dihedral_path' if dihedral else 'affine_subgroup_word')
    out['SD_TRIT']=dict(refuted=bool(affine81),certificate=affine81,method='affine81_forced_active_word')
    out['FOLDMOB']=dict(refuted=bool(projective),certificate=projective,method='projective_forced_active_word')
    out['RAILRING']=dict(refuted=bool(dihedral),certificate=dihedral[0] if dihedral else None,method='dihedral82_active_path')
    for m,limit in [('S3C7C41',42),('W13C5',78)]:out[m]=dict(refuted=len(cc[0])>limit,method='orbit',largest=len(cc[0]),limit=limit,component=cc[0])
    if blocks:
        for m,b in [('SD_TRIPLE',3),('WALL9',9)]:
            p=partition(maps,b);out[m]=dict(refuted=p['status']=='INFEASIBLE',method='partition',partition=p)
    return out

def rebuild():
    clock('stage1_start');build()
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    source=json.loads(raw)['messages'];packet=[source[n]['values'][1:] for n in NAMES]
    canonical=(json.dumps(dict(ciphertext=packet),sort_keys=True,indent=2)+'\n').encode();assert hashlib.sha256(canonical).hexdigest()==PACKET_SHA
    write(G/'packet1065.json',dict(ciphertext=packet));hits=independent_detect(packet);old=frozen_detect(packet);assert hits==old
    historical=read(ROOT/'results/nonabelian_1058_20261105/MAPS1058.json');assert hits==historical
    write(R/'MAPS1065.json',hits)
    maps=getmaps(hits);stats=dict(components=components(maps),maps=[paths(f) for f in maps],closure=closure(hits),merged=merged(hits),noncommuting=commutation(hits),legacy_noncommuting=commutation(hits,True),packet_sha256=PACKET_SHA)
    prior=read(ROOT/'results/nonabelian_1058_20261105/INVARIANTS1058.json')['raw']
    assert stats['components']==prior['union_components'];assert stats['closure']['total']==prior['closures']['total']
    assert stats['legacy_noncommuting']==dict(defined=prior['defined_commutations'],noncommuting=prior['noncommuting'])
    write(R/'REBUILD1065.json',stats)
    verdict=predicates(hits)
    for m,r in verdict.items():r['verdict']='AGREES' if r['refuted'] else 'DISAGREES';print(m,r['verdict'],r['method'],flush=True)
    write(R/'REFUTATIONS1065.json',verdict)
    clock('stage1_rebuild_checkpoint',passages=len(hits),agrees=sum(r['refuted'] for r in verdict.values()))
if __name__=='__main__':rebuild()
