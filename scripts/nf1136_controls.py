"""Exhaustive small-puzzle soundness and independent fault controls."""
from nf1136_circuit import *

def reduced(seed,i,old=False):
    kind='STABLE_EXTRACT';n=5;A=2;rng=random.Random(seed);nm=list(range(n));rng.shuffle(nm);k=i%4
    pt=[[rng.randrange(A)for _ in range(6+i%3)],[rng.randrange(A)for _ in range(5+i%2)]]
    ct=literal_encode(kind,k,nm,pt,n,A)
    expected={(kk,tuple(naming))for kk in range(4)for naming in itertools.permutations(range(n))if literal_decode(kind,kk,naming,ct,n,A)is not None}
    label=('old_reduced_'if old else'fresh_reduced_')+str(i)
    obj=enumerate_keys(kind,ct,label,30,n,A)
    actual={(w['mechanical'],nm_)for w in obj['keys']for nm_ in expand_family(w,n)}
    assert obj['status']=='COMPLETE'and actual==expected,('FAILED_CONTROL',label,len(actual),len(expected))
    return dict(seed=seed,case=i,old1130=old,status='PASS',n=n,A=A,exhaustive_tuples=480,legal_tuples=len(actual),key_families=obj['key_families'],seconds=obj['seconds'],input_sha256=hashlib.sha256(json.dumps(ct).encode()).hexdigest())

def main():
    clock('stage1_controls_before');rows=[]
    for i in range(8):rows.append(reduced(1136120000+i,i))
    for i in range(6):rows.append(reduced(1130120000+i,i,True))
    neg=[];cert=read(ROOT/'results/rejoin93_1130_20261106/FREE_CERTIFICATES1130.json')
    for old in cert['rows'][:2]:
        ct=read(ROOT/f'generated/rj1130/inputs/{old["label"]}.json')['ciphertext']
        for s in old['settings']:
            # The old independently proved killing prefix union is a subset of
            # the full packet; clipping suffixes preserves the original clocks.
            clipped=[row[:last+1]for row,last in zip(ct,s['core_prefix_last_clock'])]
            k=s['mechanical'];obj=enumerate_keys('STABLE_EXTRACT',clipped,f'old_negative_{len(neg)}',90,settings=[k])
            assert obj['status']=='COMPLETE'and obj['key_count']==0,('FAILED_CONTROL_OLD_NEGATIVE',old['label'],k,obj['status'])
            neg.append(dict(parent=old['label'],mechanical=k,status='UNSAT',observations=sum(map(len,clipped)),original_clocks=True,seconds=obj['seconds'],settings=obj['settings']))
    assert len(neg)==4
    # Fault1: disjoint reserve-to-reader transport prohibits adjacent equality.
    assert all(not(set(u[:27])&set(range(27)))for k in range(4)for u in actions('STABLE_EXTRACT',k))
    # Fault2: 28 different first glyphs cannot all occupy 27 reset readers.
    faults=[[[0,0]],[[g]for g in range(28)]];fr=[]
    for i,ct in enumerate(faults):
        obj=enumerate_keys('STABLE_EXTRACT',ct,f'fault_{i}',30)
        assert obj['status']=='COMPLETE'and obj['key_count']==0,('FAILED_CONTROL_FAULT',i)
        fr.append(dict(case=i,status='UNSAT',premise='disjoint safety banks'if i==0 else'reset pigeonhole28glyphs/27readers',seconds=obj['seconds']))
    mutant=enumerate_keys('STABLE_EXTRACT',faults[0],'mutant_equality_disabled',30,n=5,A=2,settings=[0],disable_equality=True)
    assert mutant['key_families']>0,'FAILED_CONTROL_MUTANT'
    write(R/'CONTROLS1136.json',dict(status='PASS',reduced=rows,complete_tuple_comparisons=sum(r['exhaustive_tuples']for r in rows),historical_negative_settings=neg,independent_faults=fr,mutant=dict(equality_disabled=True,fault_accepted=True,production_rejects=True),no_repair_required=True))
    clock('stage1_controls_complete');checkpoint('stage1 naming quotient soundness controls')
if __name__=='__main__':main()
