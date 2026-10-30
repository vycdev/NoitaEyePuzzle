#!/usr/bin/env python3
"""Bookkeeping-only correction: reconstruct supplied-key control unit clauses.
The frozen solver, reduction, generator, seeds, cap, order and selection are unchanged.
No new pilot search is performed and no main data exist at this correction.
"""
import sys
sys.dont_write_bytecode=True
import experiment as E
from physical_audit import audit


def validate_supplied(folder,seed,arm,seal,key):
    pp=folder/'solver'/f'packet_{seed}.json';op=folder/'solver'/f'output_{seed}_{arm}.json'
    entry=next(r for r in seal['rows'] if (r['seed'],r['arm'])==(seed,arm))
    assert E.digest(pp)==seal['packets'][str(seed)] and E.digest(op)==entry['hash']
    p=E.read(pp);o=E.read(op);E.check_packet(p)
    assert o['status']=='SAT' and o['arm']==arm and o['packet']==E.digest(pp)
    phys=audit(p,o['key']);assert phys['valid'] and o['key']==key
    build=E.engine(p,arm,key=key,build_only=True)
    if o['variables']!=build['pool'].top or o['clauses']!=len(build['clauses']):
        raise ValueError('supplied-key semantic count mismatch')
    return {'seed':seed,'arm':arm,'status':o['status'],'physical':phys}


def main():
    E.clock('before supplied-control audit bookkeeping correction')
    protocol=E.verify_freeze();folder=E.G/'pilot';seal=E.read(E.R/'PILOT_OUTPUT_SEAL.json')
    seeds=[452010000,452010002]
    free_seal={**seal,'rows':[r for r in seal['rows'] if r['seed'] in seeds]}
    audits=E.validate_rows(folder,seeds,free_seal)
    control=452010001;p=E.read(folder/'solver'/f'packet_{control}.json')
    k=E.read(folder/'evaluator'/f'answer_{control}.json')
    for arm in E.ARMS:
        key=E.representative(p,k) if arm=='variant' else k
        audits.append(validate_supplied(folder,control,arm,seal,key))
    # Repeat the corrected supplied route on a separate development seed before main.
    dev=E.G/'supplied_audit_development';seed=452000001
    E.generate(dev,[(seed,8,3)]);q=E.read(dev/'solver'/f'packet_{seed}.json')
    truth=E.read(dev/'evaluator'/f'answer_{seed}.json')
    for arm in E.ARMS:
        key=E.representative(q,truth) if arm=='variant' else truth
        path=dev/'evaluator'/f'control_{arm}.json';E.dump(path,key)
        result=E.solve_file(dev/'solver'/f'packet_{seed}.json',arm,dev/'solver'/f'output_{seed}_{arm}.json',supplied=path)
        assert result['status']=='SAT'
    ss=E.make_seal(dev,[seed]);E.dump(dev/'SEAL.json',ss)
    tamper={}
    for arm in E.ARMS:
        key=E.representative(q,truth) if arm=='variant' else truth
        validate_supplied(dev,seed,arm,ss,key)
        op=dev/'solver'/f'output_{seed}_{arm}.json';valid=E.read(op)
        bad={**valid,'clauses':valid['clauses']+1};E.dump(op,bad)
        changed=E.make_seal(dev,[seed])
        tamper[arm]=E.expect_reject(lambda:validate_supplied(dev,seed,arm,changed,key))
        E.dump(op,valid)
    allseeds=[452010000,452010001,452010002]
    comp=E.paired(folder,allseeds,seal,audits);E.dump(E.R/'PILOT_PAIRED.json',comp)
    rows=[]
    for seed,n,a,mode in protocol['pilot_specs']:
        for arm in E.ARMS:
            o=E.read(folder/'solver'/f'output_{seed}_{arm}.json')
            rows.append({'seed':seed,'mode':mode,'arm':arm,**{k:v for k,v in o.items() if k!='key'}})
    passed=all(r['status']=='SAT' and r['physical']['valid'] for r in rows if r['mode']=='supplied' or r['seed']==452010000)
    passed &= any(r['status']=='SAT' and r['physical']['valid'] for r in rows if r['seed']==452010002)
    elapsed=E.clock('corrected pilot audit checkpoint')
    observed=sum(r['end_to_end_s'] for r in rows)
    forecast={'elapsed_s':elapsed,'observed_pilot_arm_total_s':observed,'worst_case_main_s':16*E.CAP,
              'reconstruction_allowance_s':600,'delivery_reserve_s':E.RESERVE,
              'projected_finish_elapsed_s':elapsed+16*E.CAP+600+E.RESERVE}
    passed &= forecast['projected_finish_elapsed_s']<E.LIMIT
    E.dump(E.R/'PILOT.json',{'pass':bool(passed),'rows':rows,'forecast':forecast})
    E.dump(E.R/'PILOT_FINALIZER_FIX.json',{
        'reason':'Frozen count reconstruction omitted supplied-key control unit clauses; free encodings unaffected',
        'frozen_solver_unchanged':True,'frozen_reduction_unchanged':True,
        'frozen_inputs_settings_order_cap_selection_unchanged':True,
        'pilot_search_repeated':False,'main_generated_before_correction':False,
        'supplied_control_extra_unit_clauses':26,'development_seed':452000001,
        'both_arm_rehashed_bad_counts_rejected':tamper,
        'script':E.digest(E.R/'finalize_pilot.py'),'original_protocol':E.digest(E.R/'PROTOCOL.json')})
    assert passed


if __name__=='__main__':main()
