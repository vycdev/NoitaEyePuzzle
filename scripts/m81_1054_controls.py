"""Complete finite source-word oracle, semantic faults and production finalizers."""
import sys;sys.dont_write_bytecode=True
from m81_1054_solver import *
clock('stage3_controls_start')
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/m81_1054_engine.cpp'),'-o',str(G/'engine')],check=True)
def oracle_forward(model,key,word,n):
    # Forward enumeration, not an inverse decoder or production state helper.
    k,u,v,q=key;z=q;prev=0;answer=[]
    for x in word:
        h=u*prev+v*prev*prev if model=='QROW' else u*sum(range(prev+1))+v*(prev%3)
        z=(z+k*((x+h)%(n-1)+1))%n;answer.append(z);prev=x
    return tuple(answer)
def oracle(model,cipher,n=5,a=2):
    words={len(r):list(itertools.product(range(a),repeat=len(r))) for r in cipher}
    answers=[]
    for k,u,v,q in itertools.product(range(1,n),range(n-1),range(n-1),range(n)):
        key=(k,u,v,q);okay=True
        for row in cipher:
            matches=[w for w in words[len(row)] if oracle_forward(model,key,w,n)==tuple(row)]
            if len(matches)!=1:okay=False;break
        if okay:answers.append(list(key))
    return sorted(answers)
control=[];faults=[];truths=[];development=[]
for m,model in enumerate(read(R/'SELECTION1054.json')['kept']):
    fixtures=[]
    for i in range(12):
        rng=random.Random(1054200000+100*m+i);key=[rng.randrange(1,5),rng.randrange(4),rng.randrange(4),rng.randrange(5)]
        plain=[[rng.randrange(2) for _ in range(n)] for n in [4,3]]
        c=[list(oracle_forward(model,key,row,5)) for row in plain]
        if i%3==2:c[-1][-1]=(c[-1][-1]+1)%5
        expected=oracle(model,c);out,call=solve(model,c,f'tiny_{model}_{i}',5,2)
        assert out['keys']==expected,('REDUCED_SET_MISMATCH',model,i)
        if out['keys']:assert physical(model,out['selected_key'],out['plaintext'],5)==c
        fixtures.append((c,expected));control.append(dict(model=model,case=i,complete_keys=320,expected=len(expected),observed=len(out['keys']),call=call))
    for fault,name in [(1,'discard decoded predecessor'),(2,'wrong row modulus83 instead82'),(3,'ignore last observed character')]:
        detected=None
        for i,(c,expected) in enumerate(fixtures):
            bad,call=solve(model,c,f'fault_{model}_{fault}_{i}',5,2,fault)
            if bad['keys']!=expected:
                detected=dict(model=model,fault=fault,name=name,case=i,expected=len(expected),mutant=len(bad['keys']),caught=True,call=call);break
        assert detected,('INSENSITIVE_FAULT',model,fault)
        faults.append(detected)
    for i in range(4):
        rng=random.Random(1054210000+100*m+i);key=[rng.randrange(1,83),rng.randrange(82),rng.randrange(82),rng.randrange(83)]
        text,source=plant([1095,430][i%2],model,key,1054220000+100*m+i)
        c=physical(model,key,text);assert encode(model,key,text)[0]==c
        out,call=solve(model,c,f'truth_{model}_{i}',key=key)
        assert out['keys']==[key] and out['plaintext']==text and physical(model,key,out['plaintext'])==c
        truths.append(dict(model=model,case=i,characters=1027,reencrypted=1027,call=call))
    c=read(G/f'inputs/screen_{model}_0.json')['ciphertext']
    out,call=solve(model,c,f'development_{model}',cap=60)
    assert out['keys'] and physical(model,out['selected_key'],out['plaintext'])==c
    development.append(dict(model=model,call=call,key_count=len(out['keys'])))
write(R/'CONTROLS1054.json',dict(status='PASS',reduced=control,reduced_sets=len(control),faults=faults,caught_faults=len(faults),supplied_truths=truths,truth_characters=sum(x['characters'] for x in truths),truth_reencrypted=sum(x['reencrypted'] for x in truths),development=development,binary=pin(G/'engine'),source=pin(ROOT/'scripts/m81_1054_engine.cpp'),independence='Separate literal forward source-word enumeration, production inverse decoder and direct physical replay; same executor, no independent person/OS blindness.'))
write(R/'PILOT_FREEZE1054.json',dict(models=read(R/'SELECTION1054.json')['kept'],model=pin(ROOT/'scripts/m81_1054_model.py'),solver=pin(ROOT/'scripts/m81_1054_engine.cpp'),binary=pin(G/'engine'),controls=pin(R/'CONTROLS1054.json'),source_books=[1095,430],plants_per_model=4,nulls_per_model=4,source_seed='1054300000+100*m+i',key_seed='1054310000+100*m+i',null_seed='1054320000+100*m+i',budget_seconds_per_call=60,whole_domain_keys=82**3*83,solver_starts_per_call=82**3*27,crib_letters=0,selection='Lexicographically smallest complete legal(k,u,v,q), no text score or judge. Report all complete legal keys.',success='At least3/4 >=98% characters; every residual is a legal ciphertext-equivalent plaintext; all9 bodies reencrypt exactly; zero null emissions. Unique plaintext must be exact.',seal='Seal all16 output packets for both models before opening any planted answer packet for grading; same-executor procedural separation.',facts='Generate all4 fixed parents without redraw; source constructor and framing identical to frozen Stage2. Report fact failures without source/key tuning.'))
clock('stage3_controls_complete',reduced_sets=len(control),faults=len(faults),truth_characters=1027*len(truths))
checkpoint('stage3 exact controls pass and recovery pilots frozen')
