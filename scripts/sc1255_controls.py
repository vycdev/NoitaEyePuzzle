"""Exact control sets and clause audits, before fresh ladder cases."""
from sc1255_solver import *
import sc1255_baseline as baseline


def legal_rows(n):
    # Exactly the inherited support<=2 permutation domain, enumerated directly.
    out=[list(range(n))]
    for x,y in itertools.combinations(range(n),2):
        row=list(range(n));row[x]=y;row[y]=x;out.append(row)
    return out


def sig(T):return tuple(tuple(r) for r in T)


def clause_true(clause,T,n):
    return any((T[(abs(v)-1)//n][(abs(v)-1)%n]!=(abs(v)-1)%n)==(v>0) for v in clause)


def main():
    clock('stage1_start');baseline.compile_engine();rows=[];faults=[]
    for i in range(10):
        p,a=plant('EN' if i%2==0 else 'FI',1255000100000+i,2);k=a['key']
        out,cs,_=simulate(p,k['B'],k['T'],range(27))
        assert out==p['ciphertext'] and not cs and replay(p,k)
        r=solve(p,k['B'],10,f'roundtrip{i}',fixed=k['T']);assert r['valid']
        rows.append(dict(seed=a['seed'],characters=1027,seconds=r['seconds_inclusive'],simulator=out==p['ciphertext']))
        if i<2:
            bad=json.loads(json.dumps(p));b,t=(0,0) if i==0 else (3,60)
            bad['ciphertext'][b][t]=(bad['ciphertext'][b][t]+1)%83
            rr=solve(bad,k['B'],10,f'fault{i}',fixed=k['T'])
            assert rr['status']=='UNSAT' and not rr['valid']
            try:replay(bad,k)
            except AssertionError:pass
            else:raise AssertionError('CERTIFIER_ACCEPTED_FAULT')
            faults.append(dict(body=b,t=t,new_solver_rejected=True,inherited_certifier_rejected=True))
    dump('ROUNDTRIPS1255',dict(utc=utc(),rows=rows,characters=10270,faults=faults,all_pass=True))
    clock('stage1_exhaustive');rows=[];clause_checks=0;antecedent_checks=0
    for j,(n,a) in enumerate([(6,2),(8,2),(10,2),(6,3),(8,1),(10,1)]):
        allowed=legal_rows(n);allkeys=list(itertools.product(allowed,repeat=a))
        for case in range(3):
            seed=1255000200000+100*j+case;rng=random.Random(seed);k=keygen(seed,2,n,a)
            pt=[[rng.randrange(a) for _ in range(2+case*3)] for b in range(3)]
            p=dict(n=n,a=a,s=2,q=k['q'],crib=pt,ciphertext=encode(pt,k,n,a),copies=[])
            if case==2:p['ciphertext'][0][-1]=(p['ciphertext'][0][-1]+1)%n
            expected={sig(T) for T in allkeys if encode(pt,dict(B=k['B'],T=T,q=k['q']),n,a)==p['ciphertext']}
            r=solve(p,k['B'],60,f'exhaustive{j}_{case}',enumerate_all=True)
            got=[sig(kk['T']) for kk in r['keys']]
            assert r['status']!='CAPPED' and len(got)==len(set(got)) and set(got)==expected,(j,case,len(expected),len(got))
            # Audit every candidate and every learned clause against all solutions.
            # For smaller domains also test full antecedent/path preservation,
            # including keys that fail another emission (stronger than SAT sets).
            if len(allkeys)<=256:
                outs={sig(T):encode(pt,dict(B=k['B'],T=T,q=k['q']),n,a) for T in allkeys}
                for T in allkeys:
                    out,cs,loc=simulate(p,k['B'],T,range(a));assert out==outs[sig(T)]
                    for c,(b,t) in zip(cs,loc):
                        assert not clause_true(c,T,n)
                        for K in expected:assert clause_true(c,K,n);clause_checks+=1
                        for K,outK in outs.items():
                            if not clause_true(c,K,n):assert outK[b][t]==out[b][t]
                            antecedent_checks+=1
            rows.append(dict(n=n,a=a,s=2,case=case,seed=seed,keys_enumerated=len(allkeys),
                             solutions=len(expected),seconds=r['seconds_inclusive'],rounds=r['rounds'],exact_set_agreement=True))
    dump('EXHAUSTIVE1255',dict(utc=utc(),rows=rows,total_keys=sum(r['keys_enumerated'] for r in rows),
                             clause_solution_checks=clause_checks,antecedent_endpoint_checks=antecedent_checks,all_pass=True))
    clock('stage1_complete');checkpoint('exact roundtrip and exhaustive clause controls pass')

if __name__=='__main__':main()
