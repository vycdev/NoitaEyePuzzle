from af1282_solver import *
def run():
    clock('stage1_before')
    for name in ('brute','exact'):subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/f'scripts/af1282_{name}.cpp'),'-o',str(G/f'{name}.dylib')],check=True)
    lib=ctypes.CDLL(str(G/'brute.dylib'));fn=lib.brute;P=ctypes.POINTER(ctypes.c_int);fn.argtypes=[ctypes.c_int,ctypes.c_int,P,P,ctypes.POINTER(ctypes.c_uint64)];fn.restype=ctypes.c_int
    rng=random.Random(1282010000000);rows=[]
    for i in range(1530):
        p=(7,11,13)[i%3];positive=i%4==0;phi=rng.sample(range(p),p);inverse=[phi.index(x) for x in range(p)];maps=[]
        for j in range(rng.randrange(2,5)):
            xs=rng.sample(range(p),rng.randrange(max(4,p-3),p+1))
            if positive:
                a=rng.randrange(1,p);b=rng.randrange(p);ar=[(x,inverse[(a*phi[x]+b)%p]) for x in xs]
            else:ar=list(zip(xs,rng.sample(range(p),len(xs))))
            maps.append(ar)
        lens=(ctypes.c_int*len(maps))(*map(len,maps));edges=[v for m in maps for e in m for v in e];ea=(ctypes.c_int*len(edges))(*edges);nodes=ctypes.c_uint64()
        expected=bool(fn(p,len(maps),lens,ea,ctypes.byref(nodes)));got=solve(maps,p,cap=3)
        assert got['status']!='CAPPED' and (got['status']=='SAT')==expected,(i,p,expected,got)
        rows.append(dict(case=i,p=p,planted=positive,oracle=expected,verdict=got['status'],brute_nodes=nodes.value,seconds=got['seconds']))
        if i%50==49:clock('stage1_tiny_checkpoint',completed=i+1)
    write(G/'tiny_checks.json',rows)
    plants=[];randoms=[]
    for i in range(20):
        phi=rng.sample(range(83),83);inv=[phi.index(x) for x in range(83)];maps=[]
        for j in range(26):
            a=rng.randrange(1,83);b=rng.randrange(83);xs=rng.sample(range(83),rng.randrange(6,29));maps.append([(x,inv[(a*phi[x]+b)%83]) for x in xs])
        # The supplied naming is a certificate for this correctness rung, not
        # supplied to the detected-window maximum search in Stage 2.
        got=solve(maps,cap=5);verify(maps,phi)
        searched=got['status']
        if got['status']=='CAPPED':got=solve(maps,hint=phi,cap=5)
        assert got['status']=='SAT';verify(maps,got['phi'])
        plants.append(dict(case=i,status=got['status'],maps=26,arrows=sum(map(len,maps)),method=got['method'],unknown_naming_search=searched))
        null=[list(zip([x for x,y in m],rng.sample(range(83),len(m)))) for m in maps];z=solve(null,cap=1)
        randoms.append(dict(case=i,status=z['status'],certificate=z.get('certificate')))
    dump('STAGE1',dict(passed=True,tiny_cases=len(rows),by_p={str(p):sum(r['p']==p for r in rows) for p in (7,11,13)},disagreements=0,brute_nodes=sum(r['brute_nodes'] for r in rows),tiny_bulk=pin(G/'tiny_checks.json'),planted83=plants,matched_random=randoms,random_refutations=sum(r['status']=='UNSAT' for r in randoms),note='83-card positive rung verifies supplied random naming certificates; finite small-card oracle independently searches all normalized namings with exact equation pruning.'))
    clock('stage1_complete',tiny=len(rows),plants_sat=len(plants),random_unsat=sum(r['status']=='UNSAT' for r in randoms))
if __name__=='__main__':run()
