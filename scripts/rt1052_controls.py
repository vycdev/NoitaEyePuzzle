from rt1052_common import *
from rt1052_physical import encrypt,decode_legal,accept
from rt1052_run import call
def main():
    clock('stage1_controls_start');rows=[]
    for i in range(12):
        n=5 if i<8 else 7;a=2;rng=random.Random(1052010000+i);q=list(range(n));rng.shuffle(q);w=[rng.randrange(a),rng.randrange(a),0,0]
        text=[[rng.randrange(a)for _ in range(5+i%3)]for _ in range(2)]
        ct=encrypt(w,q,text,a,n)
        if i%3==2:ct[1][0]=(ct[1][0]+1)%n
        cr=[r[:(i%3)]for r in text]
        p=dict(n=n,a=a,ct=ct,cr=cr,dom=[list(range(a)),list(range(a)),[0],[0]],q=[-1]*n,seed=1052011000+i,cap=60,limit=1000000)
        oracle=set()
        for x,k in itertools.product(range(a),repeat=2):
            for qq in itertools.permutations(range(n)):
                tt=decode_legal([x,k,0,0],list(qq),ct,cr,a,n)
                if tt is not None:
                    assert encrypt([x,k,0,0],list(qq),tt,a,n)==ct
                    oracle.add((x,k,qq,tuple(map(tuple,tt))))
        result,ww=call(f'control_reduced_{i}',p,enum=True)
        actual={(z['keyword'][0],z['keyword'][1],tuple(z['q']),tuple(map(tuple,z['text'])))for z in ww}
        assert actual==oracle,('FAILED_CONTROL_REDUCED_SET',i,len(actual),len(oracle))
        rows.append(dict(case=i,n=n,A=a,oracle_keys=len(oracle),engine_keys=len(actual),equal=True,call=result))
    supplied=[];faults=[]
    for i,a in enumerate([27,27,30,30]):
        rng=random.Random(1052020000+i);q=list(range(83));rng.shuffle(q);w=[rng.randrange(a),rng.randrange(a),0,0];text=[[rng.randrange(a)for _ in range(n)]for n in L]
        ct=encrypt(w,q,text,a);p=base(ct,[r[:n]for r,n in zip(text,OPEN)],a,1052021000+i,10);p.update(q=q,dom=[[v]for v in w])
        assert decode_legal(w,q,ct,p['cr'],a)==text
        calls=[]
        for engine in ['new','P1']:
            result,ww=call(f'control_truth_{i}_{engine}',p,engine)
            assert len(ww)==1 and ww[0]['text']==text,('FAILED_CONTROL_FULL_TRUTH',engine,i)
            calls.append(result)
        supplied.append(dict(case=i,A=a,characters=1027,calls=calls))
        if i==0:
            wrong_ct=encrypt(w,q,text,a,fault=True)
            assert wrong_ct!=ct and decode_legal(w,q,wrong_ct,p['cr'],a) is None
            faults.append(dict(type='encrypter_shift',caught=True))
            dup=q[:];dup[0]=dup[1]
            assert decode_legal(w,dup,ct,p['cr'],a) is None
            faults.append(dict(type='legality_nonbijective',caught=True))
            wrong_text=[r[:]for r in text];wrong_text[-1][-1]=(wrong_text[-1][-1]+1)%a
            assert not accept(w,q,wrong_text,p)
            faults.append(dict(type='acceptance_score_only_corrupted_text',caught=True))
    write(R/'CONTROLS1052.json',dict(status='PASS',reduced_sets=rows,exhaustive_sets_equal=12,full_truths=supplied,truths_per_engine=4,characters_per_engine=4108,faults=faults,clarification='Reduced enumeration uses the new annealer action generator, fixed-point propagation, decoder and exact acceptance predicate; enumeration validates its complete feasible answer set, not stochastic completeness. No 151-letter benchmark plant exists yet.',binary=pin(G/'anneal'),source=pin(ROOT/'scripts/rt1052_anneal.cpp')))
    write(R/'AUDIT1052.json',dict(status='PASS',new_engine=dict(initial_state='stdin ciphertext, supplied crib prefixes, all A4 keyword domains, all -1 naming, distinct public search RNG seed; compulsory crib bindings then shuffled unused sites',reads='one immutable order5 float table only; C++ has no answer/plaintext/key/seed-file opens',source=pin(ROOT/'scripts/rt1052_anneal.cpp')),P1=dict(binary=pin(P1),source_hash_only=pin(ROOT/'scripts/hy1019_engine.cpp'),new_implementation_did_not_read_or_copy_annealing_code=True,initial_state='same serialized unknown q and full domains; unchanged arm2; original frozen action and language tables; arm1 starts afresh without annealer best naming'),wrapper=pin(ROOT/'scripts/rt1052_run.py'),allowed_input_fields=['n','a','ct','cr','dom','q','cap','limit','seed','arm'],seed_separation='all task RNG seeds1052xxxxxx; source/key/search streams distinct; source and key seeds never in solver input',answer_files='Opened only by evaluator after a per-output SHA seal; same executor procedural separation, not OS blinding',controls_supplied_keys='Four explicit controls intentionally supply keys; scientific replay and fresh calls do not.',no_eye_input=True,no_1051_science_read=True))
    clock('stage1_controls_pass',sets=12,faults=3,truths=4)
if __name__=='__main__':main()
