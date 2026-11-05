"""Build exact projection consumers; compare with complete reduced word/key sets."""
import sys; sys.dont_write_bytecode = True
from m80_1049_model import *
clock('stage2_build_start')
pushed(R/'PROPOSALS1049.json')
build=[]
for name,src in [('paths1049.dylib',['scripts/m80_1049_paths.cpp']),
                 ('null_938_943.dylib',['scripts/cl1030_null_kernel.cpp','scripts/cl1030_null_detect.cpp'])]:
    start=time.monotonic()
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*[str(ROOT/s) for s in src],'-o',str(G/name)],check=True)
    build.append(dict(binary=pin(G/name),sources=[pin(ROOT/s) for s in src],seconds=time.monotonic()-start))
write(R/'BUILD1049.json',dict(status='BUILT',rows=build,threads=1))
clock('stage2_controls_start')
rng=random.Random(1049200000);sets=[];faults={};projection_checks=0;full_keys=0
for case in range(12):
    n=4+case%2;a=2;text=[[rng.randrange(a) for _ in range(3+case%3)] for _ in range(2)]
    q=list(range(n));rng.shuffle(q);truew=[rng.randrange(a),rng.randrange(a),0,0]
    rs,moves=tables(n,a,truew);ct=enc(text,q,rs,moves)
    details=[]
    for x,k in itertools.product(range(a),repeat=2):
        w=[x,k,0,0];rs,moves=tables(n,a,w)
        keys=brute_keys(ct,n,a,rs,moves);full_keys+=len(keys)
        ok,domains,info=run_one(ct,n,a,rs,moves)
        exactdom=[]
        for y in range(n):
            actual,_=run_card(ct,n,a,rs,moves,y)
            exact={p[0] for p in brute_projection(ct,n,a,rs,moves,(y,))}
            assert actual==exact,('ONE_DOMAIN_MISMATCH',case,w,y,actual,exact)
            assert actual=={p[0] for p in scalar_projection(ct,n,a,rs,moves,(y,))}
            exactdom.extend(int(p in actual) for p in range(n));projection_checks+=1
            for fault in [1,2]:
                bad,_=run_card(ct,n,a,rs,moves,y,fault)
                key='card_fault'+str(fault)
                if key not in faults and bad!=exact:
                    faults[key]=dict(code_path='one-card predecessor',fault=fault,case=case,w=w,label=y,
                      n=n,a=a,ct=ct,expected=sorted(exact),mutant=sorted(bad),oracle='complete words AND independent forward sets')
        hall=any(all(exactdom[y*n+key[y]] for y in range(n)) for key in itertools.permutations(range(n)))
        assert bool(library().hall1049(n,bytearr(exactdom),0))==hall
        assert ok==hall,('ONE_HALL_MISMATCH',case,w)
        assert not keys or ok,('FALSE_NEGATIVE_FULL_KEY',case,w)
        pairlive=True;paircounts=[]
        for y,z in itertools.combinations(range(n),2):
            good,actual,pi=run_pair(ct,n,a,rs,moves,y,z)
            exact=brute_projection(ct,n,a,rs,moves,(y,z))
            assert actual==exact,('PAIR_DOMAIN_MISMATCH',case,w,y,z,actual,exact)
            assert actual==scalar_projection(ct,n,a,rs,moves,(y,z))
            assert all((key[y],key[z]) in actual for key in keys)
            paircounts.append(len(actual));projection_checks+=1
            for fault in [1,2]:
                _,bad,_=run_pair(ct,n,a,rs,moves,y,z,fault=fault)
                key='pair_fault'+str(fault)
                if key not in faults and bad!=exact:
                    faults[key]=dict(code_path='coupled two-card predecessor',fault=fault,case=case,w=w,
                      n=n,a=a,ct=ct,labels=[y,z],expected=sorted(exact),mutant=sorted(bad),oracle='complete words AND independent forward sets')
        if ok:
            for y,z in selected_pairs(ct,n):
                good,relation,_=run_pair(ct,n,a,rs,moves,y,z,domains)
                pairlive &= good
        else:pairlive=False
        assert not keys or pairlive,('PAIR_FALSE_NEGATIVE_FULL_KEY',case,w)
        if w==truew:assert ok and pairlive
        details.append(dict(w=w,complete_keys=len(keys),one_survives=ok,twin_survives=pairlive,pair_relation_sizes=paircounts))
    sets.append(dict(case=case,n=n,a=a,ct=ct,truew=truew,q=q,all_keywords=4,
                     full_namings_per_keyword=math.factorial(n),rows=details))

# Brute-selected Hall faults exercise the actual matching consumer, including
# an augmenting path which a greedy non-repairing assignment misses.
for fault in [1,2]:
    for attempt in range(10000):
        n=4;dom=[int(rng.random()<.45) for _ in range(n*n)]
        if not all(any(dom[y*n:(y+1)*n]) for y in range(n)):continue
        exact=any(all(dom[y*n+p[y]] for y in range(n)) for p in itertools.permutations(range(n)))
        good=bool(library().hall1049(n,bytearr(dom),0));bad=bool(library().hall1049(n,bytearr(dom),fault))
        assert good==exact
        if bad!=exact:
            faults['hall_fault'+str(fault)]=dict(code_path='initial-site Hall matching',fault=fault,attempt=attempt,
              n=n,domains=dom,oracle=exact,mutant=bad,oracle_kind='all24complete assignments');break
    else:raise AssertionError(('NO_SENSITIVE_HALL_FAULT',fault))
assert len(faults)==6, ('MISSING_SENSITIVE_FAULT',list(faults))

physical={};definitions(ROOT/'scripts/hy1019_physical.py',{'physical_key','encrypt','decode'},physical)
supplied=[]
for i in range(4):
    n,a=83,27;w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(n));rng.shuffle(q)
    text=[[rng.randrange(a) for _ in range(length)] for length in L]
    rs,moves=tables(n,a,w);ct=enc(text,q,rs,moves)
    assert physical['encrypt']('M61_A4',w,q,text,a)==ct
    assert physical['decode']('M61_A4',w,q,ct,a)==text
    ok,domains,info=run_one(ct,n,a,rs,moves)
    assert ok and all(domains[y*n+q[y]] for y in range(n))
    for y,z in selected_pairs(ct,n):
        alive,relation,info=run_pair(ct,n,a,rs,moves,y,z,domains)
        assert alive and (q[y],q[z]) in relation
    supplied.append(dict(case=i,characters=sum(L),one_survives=True,twin_survives=True,physical_reencrypts=True))
write(R/'CONTROLS1049.json',dict(status='PASS',candidate_status={'PINPATH':'PASS','TWINPATH':'PASS'},
  complete_reduced_sets_per_candidate=12,complete_root_cases=48,projection_sets_compared=projection_checks,
  complete_legal_key_instances=full_keys,sets=sets,faults=list(faults.values()),supplied=supplied,
  scope='Exact abstract projection sets equal complete-word enumeration and independent forward sets; full physical-key answer sets are SUBSETS of projection constraints. False positives are expected and disclosed. No claim that projection conjunction is complete-key satisfiability.',
  sensitive_faults_per_new_acceptance_path=2))
clock('stage2_controls_complete',sets_per_candidate=12,projection_checks=projection_checks,faults=6,supplied=4)
checkpoint('stage2 exact tiny word/key controls and sensitive faults pass')
