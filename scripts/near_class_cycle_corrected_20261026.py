"""One dtype correction; fresh separately frozen unknown-component cohort.

Original paired estimator/source/results stay unchanged, including its failure.
"""
import json
import random
import sys
import near_class_cycle_view_20261026 as f
import near_class_cycle_recovery_20261026 as b
from near_class_cycle_coordinates_repaired_20261026 import estimate

def prepare():
    f.functions();f.clock('Before estimator correction and fresh-cohort freeze')
    old=f.ROOT/'scripts/near_class_cycle_coordinates_20261026.py';new=f.ROOT/'scripts/near_class_cycle_coordinates_repaired_20261026.py'
    needle='v=np.bincount(fc[mask]*L+(x[fb[mask]]-ft[mask])%L,weights=fw[mask],minlength=83*L).reshape(83,L)'
    assert new.read_text(encoding='utf8')==old.read_text(encoding='utf8').replace(needle,needle+'.astype(np.float64,copy=False)')
    # Check the exact empty-weighted-bincount failure mechanism and repair.
    import numpy as np
    empty=np.bincount(np.array([],dtype=np.int32),weights=np.array([],dtype=np.float64),minlength=83*2).reshape(83,2)
    assert empty.dtype.kind in 'iu';fixed=empty.astype(np.float64,copy=False);fixed+=.25*np.ones((83,2));assert float(fixed.sum())==41.5
    # This previously failed packet is a disclosed development regression,
    # never a new successful benchmark or regraded fresh output.
    n,a,ct,pt=b.load_packet(f.GEN/'solver/fresh_en_3.txt');reg=estimate(pt,ct,a,max_seconds=20)
    assert f.legal(dict(S=b.inverse(reg['Q']),read=reg['read'],transpositions=[[-1,-1] for _ in range(a)]))
    f.put(f.OUT/'CORRECTION_CONTROL.json',dict(status='PASS',old_empty_dtype=str(empty.dtype),fixed_dtype=str(fixed.dtype),regression_case='fresh_en_3, previously failed; development-only',regression_estimation_seconds=reg['elapsed_seconds'],regression_initializer=reg,clock=f.clock('Empty-vote dtype regression checkpoint')))
    olditems=f.read(f.OUT/'INPUTS_B.json')['cases'];interrupted=[]
    for i,item in enumerate(olditems):
        rp=f.OUT/'unknown_rows'/f"{item['id']}.json"
        if rp.exists():interrupted.append(f.read(rp))
        elif i==3:interrupted.append(dict(id=item['id'],language=item['language'],status='ESTIMATOR_ERROR',success=False,seconds=None,error='numpy._core._exceptions._UFuncOutputCastingError: Cannot cast ufunc add output from dtype float64 to dtype int64 with casting rule same_kind',where='near_class_cycle_coordinates_20261026.py fit_one, v += .25 * weighted votes'))
        else:interrupted.append(dict(id=item['id'],language=item['language'],status='NOT_RUN_AFTER_ERROR',success=False,seconds=None))
    assert [r['status'] for r in interrupted]==['UNKNOWN']*3+['ESTIMATOR_ERROR']+['NOT_RUN_AFTER_ERROR']*4
    f.put(f.OUT/'LADDER_UNKNOWN_INTERRUPTED.json',dict(rows=interrupted,completed_native_cases=3,estimator_errors=1,not_run=4,successes=0,scope='Original frozen cohort interrupted; no rerun/regrading after the fix. Superseded by a new fresh eight-case corrected cohort.',clock=f.clock('Original unknown rung interruption checkpoint')))
    names=['scripts/near_class_cycle_coordinates_repaired_20261026.py','scripts/near_class_cycle_corrected_20261026.py','scripts/near_class_cycle_solver_20261026.cpp','results/near_class_cycle_view_20261026/generated/solver/solver.exe']
    f.put(f.OUT/'PART_B_CORRECTION_PROTOCOL.json',dict(seed=f.SEED+80000,pins=[f.pin(f.ROOT/p) for p in names],original_protocol=f.pin(f.OUT/'PART_B_PROTOCOL.json'),correction='Only cast the first-read vote matrix to float64 before in-place fractional additions. No source law, coordinate score, search menu, native source/binary, limit or success rule changes.',fresh_cohort='Eight entirely new cases, four English/four Finnish; not paired with the original supplied-component rung. Freeze before drawing. Old3completed/1error/4not-run remain separate.',seconds=240,coordinate_max_seconds=20,Q_repairs=8,read_repairs=30,same_overall_awake_cap=True,gate_credit=0,clock=f.clock('Corrected estimator frozen before fresh draws')))

def fresh():
    f.functions();p=f.read(f.OUT/'PART_B_CORRECTION_PROTOCOL.json');rng=random.Random(p['seed']);rows=[];f.clock('Before corrected-cohort fresh draws')
    for lang in ['en','fi']:
        c=f.corpus(lang);a=len(c['alphabet'])
        for j in range(4):
            stem=f'corrected_{lang}_{j}';pt=f.source(c,rng);k=f.key(rng,a);ct=f.physical(k,pt);ip=f.GEN/'solver'/f'{stem}.txt';b.packet(ip,ct,pt,a)
            tp=f.GEN/'evaluator'/f'{stem}.json';f.put(tp,dict(plaintext=pt,ciphertext=ct,key=k,alphabet=c['alphabet']));rows.append(dict(id=stem,language=lang,alphabet=a,packet=f.pin(ip),truth=f.pin(tp)))
    f.put(f.OUT/'INPUTS_B_CORRECTED.json',dict(cases=rows,clock=f.clock('Corrected fresh input checkpoint')))

def ladder():
    f.functions();rows=[];f.clock('Before corrected nothing-supplied rung')
    for i,item in enumerate(f.read(f.OUT/'INPUTS_B_CORRECTED.json')['cases']):
        stem=item['id'];ip=f.ROOT/item['packet']['path'];n,a,ct,pt=b.load_packet(ip);begin=f.awake();v=estimate(pt,ct,a,seed=f.SEED+81000+i,max_seconds=20);est_time=f.awake()-begin
        ep=f.GEN/'solver'/f'{stem}_estimated.json';f.put(ep,v);hp=ep.with_suffix('.hint');b.hint(hp,v['Q'],v['read']);output=b.run(stem+'_unknown',ip,hp,max(.1,240-est_time),8,30);ok=b.verify(output,pt,ct,n)
        truth=f.read(f.ROOT/item['truth']['path']);q=b.inverse(truth['key']['S']);readsites=truth['key']['read'];ls=f.cycle_lengths(q)
        row=dict(id=stem,language=item['language'],success=ok,coordinate_seconds=est_time,total_seconds=est_time+output['awake_seconds'],initial_Q_correct=sum(x==y for x,y in zip(v['Q'],q)),initial_reads_correct=sum(x==y for x,y in zip(v['read'],readsites)),fitted_cycles=v['diagnostics'],true_read_cycle_lengths=sorted({ls[x] for x in readsites}),**{x:y for x,y in output.items() if x not in ['Q','read','transpositions']});rows.append(row)
        f.put(f.OUT/'corrected_rows'/f'{stem}.json',row)
    f.put(f.OUT/'LADDER_UNKNOWN.json',dict(cohort='separately frozen corrected estimator, unpaired fresh cases',rows=rows,successes=sum(x['success'] for x in rows),clock=f.clock('Corrected nothing-supplied rung checkpoint')))

def witnesses():
    f.functions();rows=[]
    for item in f.read(f.OUT/'INPUTS_B_CORRECTED.json')['cases']:
        stem=item['id'];d=f.read(f.ROOT/item['truth']['path']);ip=f.ROOT/item['packet']['path'];hp=f.GEN/'solver'/f'{stem}_full_key.hint';a=len(d['key']['read']);b.hint(hp,b.inverse(d['key']['S']),d['key']['read'],d['key']['transpositions'],(1<<a)-1)
        v=b.run(stem+'_full_key',ip,hp,2);assert b.verify(v,d['plaintext'],d['ciphertext']);rows.append(dict(id=stem,seconds=v['awake_seconds'],status='PASS'))
    f.put(f.OUT/'CORRECTED_WITNESSES.json',dict(status='PASS',rows=rows,clock=f.clock('Corrected-cohort full-key witnesses checkpoint')))

if __name__=='__main__':globals()[sys.argv[1]]()
