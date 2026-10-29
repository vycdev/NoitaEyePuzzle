#!/usr/bin/env python3
import itertools, json, random, time, sys, hashlib, pathlib
K=(-5,1,2,8)
def components(maps):
    arrows=[(i,int(x),int(y)) for i,m in enumerate(maps) for x,y in m.items()]
    vertices=sorted({x for i,x,y in arrows}); adj={x:[] for x in vertices}
    for a,(i,x,z) in enumerate(arrows):
        for j,y,w in arrows[a+1:]:
            if z==w:
                delta=K[j]-K[i]
                adj[y].append((x,delta)); adj[x].append((y,-delta))
    out=[]; seen=set()
    for root in vertices:
        if root in seen: continue
        pot={root:0}; stack=[root]; seen.add(root)
        while stack:
            v=stack.pop()
            for w,delta in adj[v]:
                if w not in pot: pot[w]=pot[v]+delta; seen.add(w); stack.append(w)
        out.append((pot,adj,[(i,x,z) for i,x,z in arrows if x in pot]))
    return out

def admissible(maps,n):
    result=[]
    for pot,adj,arrows in components(maps):
        good=[]
        for d in range(1,n+1):
            if any((pot[v]+t-pot[w])%d for v in pot for w,t in adj[v]): continue
            if len({v%d for v in pot.values()})!=len(pot): continue
            if any(((z==w)!=((pot[x]+K[i]-pot[y]-K[j])%d==0)) for a,(i,x,z) in enumerate(arrows) for j,y,w in arrows[a+1:]): continue
            good.append(d)
        result.append((sorted(pot),good))
    return result

def physical(h,g):
    n=len(g); inv=[0]*n
    for x,y in enumerate(g): inv[y]=x
    def advance(x,k):
        for _ in range(abs(k)): x=(g if k>=0 else inv)[x]
        return x
    return [{x:h[advance(x,k)] for x in range(n)} for k in K]
def verdict(m,n):
    c=admissible(m,n); return any(not ds for _,ds in c),any(n not in ds for _,ds in c)
def run_barrier():
    start=time.monotonic(); counts={}; tuples={}
    for n in (3,4):
        perms=list(itertools.permutations(range(n))); false=0; full=0; multi=0
        feasible=set()
        for h in perms:
            for g in perms:
                maps=physical(h,g); feasible.add(tuple(tuple(m[x] for x in range(n)) for m in maps))
                partial=[{x:y for x,y in m.items() if (i+x)%n!=0} for i,m in enumerate(maps)]
                a,b=verdict(partial,n); false+=a
                x=0; visited=set()
                while x not in visited: visited.add(x); x=g[x]
                if len(visited)==n: full+=1; assert not b
                else: multi+=1
        counts[str(n)]={'pairs':len(perms)**2,'false_general':false,'full_cycle':full,'multi_cycle':multi}
        assert false==0
        if n==3:
            for rows in itertools.product(perms,repeat=4):
                predicted=not verdict([dict(enumerate(row)) for row in rows],n)[0]; truth=rows in feasible
                key=('feasible' if truth else 'infeasible')+('_unrejected' if predicted else '_rejected'); tuples[key]=tuples.get(key,0)+1
            assert tuples=={'feasible_unrejected':36,'infeasible_rejected':1260}
    rng=random.Random(222000000); false=detect=0; base=[(0,1,2),(0,2,1),(0,1,2),(0,2,1)]
    for _ in range(32):
        n=83; h=list(range(n)); g=h.copy(); rng.shuffle(h);rng.shuffle(g); maps=physical(h,g)
        maps=[{x:m[x] for x in rng.sample(range(n),size)} for m,size in zip(maps,(20,21,22,20))]
        false+=verdict(maps,n)[0]
        p=list(range(3)); q=p.copy(); rng.shuffle(p);rng.shuffle(q)
        effect=[{p[x]:q[row[x]] for x in range(3)} for row in base]
        detect+=verdict(effect,3)[0]
    assert false==0 and detect==32
    print(json.dumps({'pair_controls':counts,'tuple_confusion':tuples,'pilot':{'false_rejections':false,'strict_detections':detect,'each':32},'seconds':time.monotonic()-start},indent=2))
if __name__=='__main__': run_barrier()

def check_certificate(maps,n,cert):
    # A certificate explicitly assigns each site an integer potential and supplies
    # tree arrows (source map, source site, destination map, destination site).
    comps=components(maps); expected={frozenset(p) for p,_,_ in comps}
    assert len(cert)==len(expected) and {frozenset(c['pot']) for c in cert}==expected
    for c in cert:
        p=c['pot']; root=c['root']; assert root in p and p[root]==0
        reached={root}; pending=list(c['tree'])
        while pending:
            old=len(pending); remain=[]
            for i,x,j,y in pending:
                assert x in maps[i] and y in maps[j] and maps[i][x]==maps[j][y]
                assert x in p and y in p and p[x]-p[y]==K[j]-K[i]
                if x in reached or y in reached: reached.update((x,y))
                else: remain.append((i,x,j,y))
            assert len(remain)<old
            pending=remain
        assert reached==set(p) and len(c['tree'])==len(p)-1
        actual=dict(admissible(maps,n))[tuple()] if False else next(ds for sites,ds in admissible(maps,n) if set(sites)==set(p))
        assert sorted(c['survivors'])==actual
        assert sorted(c['eliminated'])==[d for d in range(1,n+1) if d not in actual]
    return True

def finalizer(path,expected):
    try:
        obj=json.loads(pathlib.Path(path).read_text()); maps=[{int(x):y for x,y in m.items()} for m in obj['maps']]; n=obj['n']
        c=obj['certificate']
        for part in c: part['pot']={int(x):y for x,y in part['pot'].items()}
        check_certificate(maps,n,c)
        actual=verdict(maps,n); claimed=tuple(obj['status'])
        return 'PASS' if actual==claimed==tuple(expected) else 'DISCREPANCY'
    except FileNotFoundError: return 'STOP'
    except (ValueError,KeyError,TypeError,AssertionError): return 'STOP'

def barrier_extra():
    import copy,tempfile
    maps=[{0:0,1:1,2:2},{0:0,1:2,2:1},{0:0,1:1,2:2},{0:0,1:2,2:1}]
    # Explicit tree with valid arrow provenance and signed potentials.
    cert=[{'root':0,'pot':{0:0},'tree':[],'survivors':[1,2,3],'eliminated':[]},
          {'root':1,'pot':{1:0,2:6},'tree':[(0,2,1,1)],'survivors':[],'eliminated':[1,2,3]}]
    # Singleton 0 also has loop constraints, so derive its actual partition.
    for c in cert:
        ds=next(ds for sites,ds in admissible(maps,3) if set(sites)==set(c['pot']))
        c['survivors']=ds;c['eliminated']=[d for d in range(1,4) if d not in ds]
    check_certificate(maps,3,cert)
    mutations=[]
    def mut(f):
        v=copy.deepcopy(cert); f(v)
        try: check_certificate(maps,3,v); return False
        except (AssertionError,StopIteration,KeyError): return True
    mutations.append(mut(lambda v:v[1]['tree'].__setitem__(0,(0,1,1,1))))
    mutations.append(mut(lambda v:v[1]['tree'].__setitem__(0,(0,1,1,2))))
    mutations.append(mut(lambda v:v[1]['pot'].__setitem__(2,-6)))
    mutations.append(mut(lambda v:v[1].__setitem__('root',2)))
    mutations.append(mut(lambda v:v[1]['pot'].pop(2)))
    mutations.append(mut(lambda v:v[1]['eliminated'].remove(1)))
    mutations.append(mut(lambda v:v[1]['survivors'].append(1)))
    assert all(mutations)
    assert admissible([{}, {}, {}, {}],3)==[]
    path=pathlib.Path('results/finite_cycle_certificate_redteam_20261029/generated/finalizer_test.json')
    path.write_text(json.dumps({'maps':maps,'n':3,'certificate':cert,'status':verdict(maps,3)}))
    outcomes={'PASS':finalizer(path,verdict(maps,3)),'DISCREPANCY':finalizer(path,(False,False)), 'missing':finalizer(path.with_name('absent222.json'),(False,False))}
    path.write_text('{');outcomes['corrupt']=finalizer(path,(False,False)); path.unlink()
    assert outcomes=={'PASS':'PASS','DISCREPANCY':'DISCREPANCY','missing':'STOP','corrupt':'STOP'}
    print(json.dumps({'mutations_rejected':len(mutations),'finalizer':outcomes,'empty_map':'pass'}))

def modular(maps,n):
    arrows=[(i,x,z) for i,m in enumerate(maps) for x,z in m.items()]; sites={x for i,x,z in arrows}
    links=[(y,x,K[j]-K[i]) for i,x,z in arrows for j,y,w in arrows if z==w]
    partitions=[]
    while sites:
        root=min(sites); comp={root}
        while True:
            new=comp|{v for a,b,t in links if a in comp or b in comp for v in (a,b)}
            if new==comp: break
            comp=new
        sites-=comp; good=[]
        for d in range(1,n+1):
            residues={root:0}
            while True:
                old=len(residues)
                for a,b,t in links:
                    if a in residues and b in comp and b not in residues: residues[b]=(residues[a]+t)%d
                if len(residues)==old: break
            if len(residues)!=len(comp) or any((residues[b]-residues[a]-t)%d for a,b,t in links if a in comp): continue
            if len(set(residues.values()))!=len(comp):continue
            bypos={}; byout={}; valid=True
            for i,x,z in arrows:
                if x not in comp: continue
                pos=(residues[x]+K[i])%d
                if (pos in bypos and bypos[pos]!=z) or (z in byout and byout[z]!=pos): valid=False;break
                bypos[pos]=z;byout[z]=pos
            if valid:good.append(d)
        partitions.append((sorted(comp),good))
    return partitions

def additional():
    rng=random.Random(222000000); t=time.monotonic(); cases=[]
    for _ in range(32):
        n=83; h=list(range(n));g=h.copy();rng.shuffle(h);rng.shuffle(g);m=physical(h,g)
        m=[{x:z for x,z in row.items() if x in rng.sample(range(n),size)} for row,size in zip(m,(20,21,22,20))]
        cases.append((m,n))
        p=list(range(3));q=p.copy();rng.shuffle(p);rng.shuffle(q)
        cases.append(([{p[x]:q[row[x]] for x in range(3)} for row in [(0,1,2),(0,2,1),(0,1,2),(0,2,1)]],3))
    for m,n in cases: assert admissible(m,n)==modular(m,n)
    elapsed=time.monotonic()-t
    print(json.dumps({'independent_solver_agreements':len(cases),'seconds':elapsed,'conservative_448_case_forecast_seconds':elapsed*7*5,'reserve_seconds':1200}))

def edge_cases():
    h=(1,0,2,3);g=(1,2,3,0); assert tuple(h[g[x]] for x in range(4))!=tuple(g[h[x]] for x in range(4))
    full=physical(h,g); assert verdict(full,4)==(False,False)
    shared=[{0:0},{},{2:2},{}];assert len(components(shared))==2 and 4 in admissible(shared,4)[0][1] and 4 in admissible(shared,4)[1][1]
    tests=[full,shared,[{0:0},{1:0},{},{}],[{0:0},{0:1},{},{}],[{0:0},{},{0:0},{}],[{0:0},{1:1},{2:2},{}],[{},{},{},{}]]
    for m in tests: assert admissible(m,4)==modular(m,4)
    print(json.dumps({'explicit_cases':len(tests),'noncommuting':'pass','shared_cycle_components':'pass','loops_periodic_collision_sign_empty':'pass'}))

def finalizer_barrier():
    import copy
    path=pathlib.Path('results/finite_cycle_certificate_redteam_20261029/generated/finalizer_test.json')
    empty={'maps':[{}, {}, {}, {}], 'n':3,'certificate':[],'status':[False,False]}
    path.write_text(json.dumps(empty)); assert finalizer(path,(False,False))=='PASS'
    unresolved='UNRESOLVED' if finalizer(path,(False,False))=='PASS' and not any(empty['status']) else 'DISCREPANCY'
    bad=copy.deepcopy(empty);bad['status']=[True,False];path.write_text(json.dumps(bad)); assert finalizer(path,(False,False))=='DISCREPANCY'
    path.write_text('invalid');assert finalizer(path,(False,False))=='STOP';path.unlink();assert finalizer(path,(False,False))=='STOP'
    print(json.dumps({'PASS':'PASS','UNRESOLVED':unresolved,'false_status':'DISCREPANCY','corrupt':'STOP','missing':'STOP'}))
