"""Exhaust every reduced naming/reset without constraint propagation."""
from er1087_models import *
def brute(T,ct):
    n=len(T);letters=[{y:a for a,y in enumerate(r)} for r in T];texts=set();keys=0
    for inverse in itertools.permutations(range(n)):
        suffix=[];ok=True
        for row in ct:
            r=[]
            for g,h in zip(row,row[1:]):
                a=letters[inverse[g]].get(inverse[h])
                if a is None:ok=False;break
                r.append(a)
            if not ok:break
            suffix.append(r)
        if not ok:continue
        for q in range(n):
            first=[letters[q].get(inverse[r[0]]) for r in ct]
            if any(a is None for a in first):continue
            texts.add(tuple(a for f,r in zip(first,suffix) for a in [f,*r]));keys+=1
    return texts,keys
def main():
    assert (R/'REPLAY_FREEZE1087.json').exists()
    clock('stage1_controls_before')
    cases=[];faults=[]
    for i,(m,n) in enumerate([('CYL7',7),('MATRIX9',8),('CARILLON',7),('VAULT',8)]):
        rng=random.Random(1087001000+i);T=table(m,n,3);q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig)
        pt=[[rng.randrange(3) for _ in range(15+b)] for b in range(3)];ct=encrypt(T,q,pt,sig)
        obj,call=solve(T,ct,f'control_{m}_{n}',60)
        with slot():expected,keys=brute(T,ct)
        actual={tuple(w['flat']) for w in obj['witnesses']}
        assert obj['status']=='COMPLETE' and actual==expected,(m,n,len(actual),len(expected))
        assert tuple(sum(pt,[])) in actual
        chars=recount(T,ct,obj)
        # A forbidden self-transition must change a nonempty exact census to empty.
        broken=[r[:] for r in ct];broken[0][1]=broken[0][0]
        bad,bc=solve(T,broken,f'fault_double_{m}_{n}',60)
        assert bad['status']=='COMPLETE' and not bad['witnesses']
        f=[encrypt(T,q,pt,sig,fault=k)!=ct for k in [1,2,3]]
        wrong=[r[1:]+r[:1] for r in T];f.append(encrypt(wrong,q,pt,sig)!=ct)
        assert all(f)
        out=G/f'outputs/oracle_{m}_{n}.json';write(out,dict(model=m,n=n,A=3,q=q,naming=sig,text=pt,ciphertext=ct,classes=[list(v) for v in sorted(expected)]))
        cases.append(dict(model=m,n=n,seed=1087001000+i,namings=math.factorial(n),resets=n,legal_keys=keys,classes=len(actual),all_class_sets_equal=True,forward_characters=chars,oracle=pin(out),call=call))
        faults.append(dict(model=m,supplied_key_mechanisms=['old-state emission','missing body reset','corrupt final glyph','source-port rotation'],changed=f,exact_census_nonempty_to_empty=True,call=bc))
    write(R/'CONTROLS1087.json',dict(status='PASS',cases=cases,faults=faults,independence='Direct every-permutation/every-reset oracle imports no inverse engine. Four exact census faults and16 supplied-key fault checks change the required answer.'))
    write(R/'IMPLEMENTATION1087.json',dict(source=pin(ROOT/'scripts/er1087_census.cpp'),binary=pin(G/'census'),literal_models=pin(ROOT/'scripts/er1087_models.py'),controls=pin(R/'CONTROLS1087.json'),method='Observed glyph variables inject into physical states; shared reset is a separate noninjective variable. Every directed occurrence is imposed, reset included. Arc consistency, singleton injection, exact bipartite Hall test and complete branching. All unused naming entries canonically completed, every plaintext class retained.',cap_seconds=300,imports_from_historical_search_or_models=False))
    clock('stage1_controls_complete');checkpoint('qualify independent census on four exhaustive naming reset oracles')
if __name__=='__main__':main()
