"""Independent small-state checks and final receipts; exact task-owned paths."""
from collections import Counter,defaultdict
import itertools
import json
import math
import random
import sys
import near_class_cycle_view_20261026 as f
import near_class_cycle_recovery_20261026 as b

def ev(k,pt,ct,n):
    q=b.inverse(k['S']);pos=[list(range(n)) for _ in pt];prefix=0
    for t in range(max(map(len,pt))):
        for m,p in enumerate(pt):
            if t>=len(p):continue
            letter=p[t];pred=pos[m].index(k['read'][letter]);actual=ct[m][t]
            if pred!=actual:return prefix,m,t,pred,actual
            prefix+=1;x,y=k['transpositions'][letter];pos[m]=[y if q[z]==x else x if q[z]==y else q[z] for z in pos[m]]
    return prefix,-1,-1,-1,-1

def moves(k,pt,ct,n):
    e=ev(k,pt,ct,n);prefix,m,t,pred,actual=e
    if m<0:return []
    q=b.inverse(k['S']);pos=list(range(n));out=set()
    for u in range(t):
        letter=pt[m][u];pos=[q[z] for z in pos];x,y=sorted([pos[pred],pos[actual]])
        if k['transpositions'][letter]==[-1,-1]:out.add((letter,x,y))
        a,z=k['transpositions'][letter];pos=[z if v==a else a if v==z else v for v in pos]
    return sorted(out)

def finite():
    f.functions();f.clock('Before finite proposal-completeness audit');rng=random.Random(f.SEED+71000);rows=[];counter=None;zero=0;legal_props=0
    for i in range(400):
        n=6 if i<200 else 8;a=3;k=f.key(rng,a,n);pt=[[rng.randrange(a) for _ in range(14)] for _ in range(3)];ct=f.physical(k,pt,n);base=dict(S=k['S'],read=k['read'],transpositions=[[-1,-1] for _ in range(a)]);root=ev(base,pt,ct,n);props=moves(base,pt,ct,n);admitted=[]
        for letter,x,y in props:
            z=dict(S=k['S'],read=k['read'],transpositions=[v[:] for v in base['transpositions']]);z['transpositions'][letter]=[x,y]
            if f.legal(z,n) and ev(z,pt,ct,n)[0]>=root[0]:admitted.append((letter,x,y))
        if root[1]>=0 and not admitted:
            zero+=1
            if counter is None:counter=dict(n=n,key=k,plaintext=pt,ciphertext=ct,identity_first_mismatch=root,candidates=props,admitted=admitted)
        legal_props+=len(admitted)
        # Oracle-only diagnosis: can any sequence of correct planted active
        # actions obey the restricted proposal/prefix rule? No solver credit.
        cache={};visited=0
        def path(mask):
            nonlocal visited
            if mask in cache:return cache[mask]
            visited+=1;ts=[v if mask>>j&1 else [-1,-1] for j,v in enumerate(k['transpositions'])];state=dict(S=k['S'],read=k['read'],transpositions=ts);e=ev(state,pt,ct,n)
            if e[1]<0:cache[mask]=True;return True
            for letter,x,y in moves(state,pt,ct,n):
                if [x,y]!=k['transpositions'][letter]:continue
                nxt=dict(S=k['S'],read=k['read'],transpositions=[v[:] for v in ts]);nxt['transpositions'][letter]=[x,y]
                if ev(nxt,pt,ct,n)[0]>=e[0] and path(mask|(1<<letter)):cache[mask]=True;return True
            cache[mask]=False;return False
        reachable=path(0);rows.append(dict(case=i,n=n,root_prefix=root[0],root_candidates=len(props),root_admitted=len(admitted),true_subset_path=reachable,oracle_subset_nodes=visited))
    if counter:
        stem='finite_zero_proposals';ip=f.GEN/'solver'/f'{stem}.txt';hp=ip.with_suffix('.hint');b.packet(ip,counter['ciphertext'],counter['plaintext'],3,counter['n']);b.hint(hp,b.inverse(counter['key']['S']),counter['key']['read']);v=b.run(stem,ip,hp,2);assert v['status']=='UNKNOWN' and v['nodes']==1;counter['native']=v
    f.put(f.OUT/'FINITE_PROPOSALS.json',dict(status='PASS',cases=len(rows),oracle_true_path=sum(x['true_subset_path'] for x in rows),zero_admitted_roots=zero,admitted_root_proposals=legal_props,counterexample=counter,rows=rows,scope='A supplied full legal witness certifies SAT in every case. Root with no admitted move proves this proposal search incomplete, not the cipher impossible. True-subset reachability is a stronger oracle and does not rule out equivalent heuristic paths.',clock=f.clock('Finite proposal audit checkpoint')))
    print(json.dumps(dict(cases=len(rows),true_paths=sum(x['true_subset_path'] for x in rows),zero_roots=zero)),flush=True)

def wilson(k,n):
    z=1.959963984540054;p=k/n;den=1+z*z/n;c=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;return [c-half,c+half]

def summary_a():
    rows=f.read(f.OUT/'POWER.json')['rows'];out=[]
    for mode in ['generic','cycle83']:
        for lang in ['en','fi','pooled']:
            rr=[x for x in rows if x['mode']==mode and (lang=='pooled' or x['language']==lang)];n=len(rr);k=sum(x['detected'] for x in rr)
            out.append(dict(mode=mode,language=lang,cases=n,detected=k,power=k/n,wilson95=wilson(k,n),not_detected=n-k,non_detection_wilson95=wilson(n-k,n),top_true=sum(x['top_true'] for x in rr),detected_and_top_true=sum(x['detected'] and x['top_true'] for x in rr)))
    eye=f.read(f.OUT/'EYE_SCREEN.json');controls=f.read(f.OUT/'CONTROLS_A.json')['rows'];nulls=f.read(f.OUT/'NULL_CONTROLS.json')['rows']
    f.put(f.OUT/'SUMMARY_A.json',dict(power=out,null_flags=sum(x['detected'] for x in nulls),null_cases=len(nulls),eye_top=[dict(L=L,within_L=eye['within'][L],cross_L=eye['cross'][L],within_2L=eye['within'][2*L],cross_2L=eye['cross'][2*L],combined=eye['counts'][L-2],z=eye['z'][L-2],null_mean=eye['pooled_mean'][L-2],null_sd=eye['pooled_sd'][L-2]) for L in eye['top_lags']],eye_corrected_p=eye['p_corrected'],hazard_range=[min(x['per_card_step_disturbance'] for x in controls),max(x['per_card_step_disturbance'] for x in controls)],mean_clean_survival={s:sum(x['survival'][s] for x in controls)/len(controls) for s in ['20','50']},power_scope='Conditional on sampled legal key prior and two development books with the frozen edited-template source. Detecting a structure-matched null discrepancy is not necessarily identifying a cycle: different-reader offsets and source correlations also contribute. No near-class family-level exclusion or posterior probability.',clock=f.clock('Part A interpretation checkpoint')))
    print(json.dumps(out),flush=True)

def regeneration():
    f.functions();f.clock('Before synthetic seed/packet replay');rng=random.Random(f.SEED+11);power=0
    for mode in ['generic','cycle83']:
        for lang in ['en','fi']:
            c=f.corpus(lang)
            for i in range(32):
                pt=f.source(c,rng);k=f.key(rng,len(c['alphabet'])) if mode=='generic' else f.single83(rng,len(c['alphabet']));stem=f'power_{mode}_{lang}_{i}';truth=f.read(f.GEN/'evaluator'/f'{stem}.json');assert truth==dict(plaintext=pt,key=k)
                tokens=list(map(int,(f.GEN/'screen'/f'{stem}.txt').read_text().split()));it=iter(tokens);assert (next(it),next(it))==(83,9)
                for row,cut in zip(f.physical(k,pt),f.CRIBS):
                    assert (next(it),next(it))==(len(row),cut+1);assert [next(it) for _ in row]==row
                assert next(it,None) is None;power+=1
    protocol=f.read(f.OUT/'PART_B_PROTOCOL.json');rng=random.Random(protocol['seed']);fresh=0
    for item in f.read(f.OUT/'INPUTS_B.json')['cases']:
        c=f.corpus(item['language']);pt=f.source(c,rng);k=f.key(rng,len(c['alphabet']));ct=f.physical(k,pt);truth=f.read(f.ROOT/item['truth']['path']);assert truth==dict(plaintext=pt,ciphertext=ct,key=k,alphabet=c['alphabet'])
        n,a,cc,pp=b.load_packet(f.ROOT/item['packet']['path']);assert (n,a,cc,pp)==(83,len(c['alphabet']),ct,pt);fresh+=1
    corrected=0
    if (f.OUT/'INPUTS_B_CORRECTED.json').exists():
        rng=random.Random(f.read(f.OUT/'PART_B_CORRECTION_PROTOCOL.json')['seed'])
        for item in f.read(f.OUT/'INPUTS_B_CORRECTED.json')['cases']:
            c=f.corpus(item['language']);pt=f.source(c,rng);k=f.key(rng,len(c['alphabet']));ct=f.physical(k,pt);truth=f.read(f.ROOT/item['truth']['path']);assert truth==dict(plaintext=pt,ciphertext=ct,key=k,alphabet=c['alphabet'])
            n,a,cc,pp=b.load_packet(f.ROOT/item['packet']['path']);assert (n,a,cc,pp)==(83,len(c['alphabet']),ct,pt);corrected+=1
    name='INPUT_REGENERATION_FINAL.json' if (f.OUT/'INPUT_REGENERATION.json').exists() else 'INPUT_REGENERATION.json'
    f.put(f.OUT/name,dict(status='PASS',power_cases=power,fresh_recovery_cases=fresh,corrected_fresh_recovery_cases=corrected,clock=f.clock('Synthetic seed/packet replay checkpoint')))

def preservation():
    pins=f.read(f.OUT/'SCOPE.json')['historical_pins']+f.read(f.OUT/'PART_A_FREEZE.json')['pins']+f.read(f.OUT/'PART_B_PROTOCOL.json')['pins']
    for p in pins:assert f.pin(f.ROOT/p['path'])==p,p['path']
    f.put(f.OUT/'PRESERVATION.json',dict(status='PASS',checked=len(pins),scope='Historical named sources/corpora and frozen Part A/B source/binary/protocol receipts all unchanged. No historical evaluator answers read.',clock=f.clock('Frozen/historical preservation checkpoint')))

def summary_b():
    supplied=f.read(f.OUT/'LADDER_SUPPLIED.json');unknown=f.read(f.OUT/'LADDER_UNKNOWN.json');out=[]
    for name,receipt in [('supplied',supplied),('unknown',unknown)]:
        rr=receipt['rows'];ss=[r['awake_seconds'] if name=='supplied' else r['total_seconds'] for r in rr]
        out.append(dict(rung=name,cases=len(rr),successes=sum(r['success'] for r in rr),unknown=sum(r['status']=='UNKNOWN' for r in rr),sum_seconds=sum(ss),min_seconds=min(ss),max_seconds=max(ss),nodes=sum(r['nodes'] for r in rr),max_prefix=max(r['max_prefix'] for r in rr),root_exhausted=sum(r['nodes']==1 and not r['timed_or_memory_cap'] for r in rr),ended_without_time_or_memory_cap=sum(not r['timed_or_memory_cap'] for r in rr)))
    partial='Not run: full-known-plaintext recovery prerequisite fails.' if unknown['successes']<8 else 'Reliable full-known-plaintext reached; partial implementation still required.'
    f.put(f.OUT/'SUMMARY_B.json',dict(rungs=out,unknown_cohort='Eight newly frozen corrected-estimator cases, not paired with supplied rung. Original paired unknown rung interrupted after3native UNKNOWN,1estimator exception,4not run; separate receipt preserved.',initial_Q_correct=[r['initial_Q_correct'] for r in unknown['rows']],initial_reads_correct=[r['initial_reads_correct'] for r in unknown['rows']],coordinate_seconds=[r['coordinate_seconds'] for r in unknown['rows']],partial_cribs=partial,wrong_opening=partial,gate_credit=0,Eye_key_fits=0,clock=f.clock('Part B research completion checkpoint')))
    print(json.dumps(out),flush=True)

def manifest():
    rows=[f.pin(p) for p in sorted(f.GEN.rglob('*')) if p.is_file()]
    f.put(f.OUT/'GENERATED_MANIFEST.json',dict(files=rows,bytes=sum(x['bytes'] for x in rows),clock=f.clock('Owned generated manifest checkpoint')))

if __name__=='__main__':globals()[sys.argv[1]]()
