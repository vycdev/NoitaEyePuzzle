"""Exact complete reduced key-set oracles, faults, mutant and full replay."""
from m100_1169_named import *

def controls(name):
    tick=time.monotonic();rng=random.Random(1169250000+list(DESIGNS).index(name));kk,iv,_=catalog(name);P=DESIGNS[name];rows=[]
    for case in range(6):
        base=key_draw(name,1169250100+case);restricted=[[k] for k in base]
        for j in range(2):restricted[j]=[list(map(int,kk[i])) for i in rng.sample(range(len(kk)),3)]
        key=[r[0] for r in restricted];pt=[[rng.randrange(27) for _ in range(6)] for b in range(3)];ct=encode(name,key,pt)
        if case%2:
            ct[2][1]=(ct[2][1]+1)%83
        crib=[[None]*6 for _ in range(3)]
        if case in (2,3):crib[0][0]=pt[0][0]
        if case in (4,5):crib=pt
        expected=[]
        for choice in itertools.product(range(3),repeat=2):
            k=[*key];k[0]=restricted[0][choice[0]];k[1]=restricted[1][choice[1]]
            # Literal independent images and known-source equalities for every cell.
            legal=True
            for b,row in enumerate(ct):
                for t,g in enumerate(row):
                    a=crib[b][t];image=[value(name,k[phase(name,b,t)],x) for x in B]
                    if (a is None and g not in image) or (a is not None and image[a]!=g):legal=False
            if legal:expected.append(choice)
        out=consume(name,ct,crib=crib,restricted=restricted,all_domains=True)
        actual=[]
        if out['status']=='SAT':
            domains=[int(d) for d in out['domains']]
            for choice in itertools.product(range(3),repeat=2):
                if all(domains[j]>>class_id(name,restricted[j][choice[j]])&1 for j in range(2)):actual.append(choice)
        assert actual==expected,(name,case,actual,expected)
        rows.append(dict(case=case,enumerated_complete_keys=9,expected_keys=len(expected),actual_keys=len(actual),passed=True))
    fault1=consume(name,[[0],[1]],crib=[[0],[0]])
    fault2=consume(name,[[0],[0]],crib=[[0],[1]])
    assert fault1['status']==fault2['status']=='UNSAT'
    source=read(G/f'admission/{name}_NAT.json');ct=source['ciphertext'];key=source['key'];pt=source['plaintext'];k=consume(name,ct,supplied=key)
    assert k['plaintext']==pt and independent_encode(name,k['key'],pt)==ct
    # Mechanism-off mutant substitutes a forbidden printed site for letter0 at phase0.
    image={value(name,key[0],x) for x in B};outside=next(x for x in range(83) if x not in image)
    mutant=[[outside]];mut=consume(name,mutant,supplied=key);assert mut['status']=='UNSAT'
    extra=cp_controls(name,source)
    return dict(unknown_naming_cp=extra,id=name,status='PASS',seconds=time.monotonic()-tick,complete_reduced_key_sets=rows,proved_faults=[dict(rule='Same named letter and reset phase cannot emit two distinct glyphs',output=fault1),dict(rule='Two distinct named letters cannot share one output under a permutation',output=fault2)],mutant=dict(rule='Disabled phase0 output emits a site outside its supplied legal bank',output=mut),supplied_key=dict(correct=1027,total=1027,exact_reencryption=True,key=k['key'],solved_horizon=1027),source=pin(G/f'admission/{name}_NAT.json'))

def cp_controls(name,source):
    rng=random.Random(1169260000+list(DESIGNS).index(name));kk,_,_=catalog(name);P=DESIGNS[name];rows=[]
    for case in range(3):
        base=key_draw(name,1169260100+case);restricted=[[k] for k in base]
        for j in range(2):restricted[j]=[list(map(int,kk[i])) for i in rng.sample(range(len(kk)),3)]
        sigma0=naming_draw(1169260200+case);sigma1=sigma0.copy();sigma1[0],sigma1[1]=sigma1[1],sigma1[0];sigmas=[sigma0,sigma1]
        key=[r[0] for r in restricted];plain=[[rng.randrange(27) for _ in range(3)] for _ in range(2)];ct=physical(name,key,sigma0,plain)
        if case==1:ct[1][0]=(ct[1][0]+1)%83
        crib=plain if case==2 else None
        expected=set()
        for sidx,sigma in enumerate(sigmas):
            inv={g:x for x,g in enumerate(sigma)}
            for choice in itertools.product(range(3),repeat=2):
                key=[r[0] for r in restricted]
                for j in range(2):key[j]=restricted[j][choice[j]]
                legal=True
                for b,row in enumerate(ct):
                    for t,g in enumerate(row):
                        image=[value(name,key[phase(name,b,t)],x) for x in B];raw=inv[g]
                        if raw not in image or (crib is not None and image[crib[b][t]]!=raw):legal=False
                if legal:expected.add((tuple(sigma),tuple(tuple(k) for k in key)))
        model,Q,K,PT=build(name,ct,crib,restricted=restricted,naming_options=sigmas)
        class All(cp_model.CpSolverSolutionCallback):
            def __init__(self):super().__init__();self.keys=set()
            def on_solution_callback(self):
                q=[self.value(v) for v in Q];sigma=tuple(q.index(x) for x in range(83));self.keys.add((sigma,tuple(tuple(self.value(v) for v in k) for k in K)))
        callback=All();solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=30;solver.parameters.enumerate_all_solutions=True;status=solver.solve(model,callback)
        assert status in (cp_model.OPTIMAL,cp_model.INFEASIBLE),(name,case,solver.status_name(status))
        assert callback.keys==expected,(name,case,len(callback.keys),len(expected))
        rows.append(dict(case=case,complete_paid_keys=18,oracle_keys=len(expected),cp_keys=len(callback.keys),passed=True))
    faults=[solve_once(name,[[0],[1]],[[0],[0]],20),solve_once(name,[[0],[0]],[[0],[1]],20)]
    assert all(x['status']=='UNSAT' for x in faults),faults
    sigma=naming_draw(1169260300);ct=physical(name,source['key'],sigma,source['plaintext'])
    full=solve_once(name,ct,None,80,supplied_sigma=sigma,supplied_key=source['key'])
    assert full['status']=='SAT' and full['plaintext']==source['plaintext'],full
    return dict(complete_reduced_oracles=rows,proved_faults=faults,full_supplied_key=dict(status='SAT',correct=1027,exact_reencryption=True,seconds=full['seconds'],branches=full['branches']))

if __name__=='__main__':write(sys.argv[2],controls(sys.argv[1]))
