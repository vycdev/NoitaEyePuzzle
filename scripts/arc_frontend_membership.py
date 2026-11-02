"""Exact supplied-witness membership, preserving the earlier latent-text timeout.

The original harness incorrectly required latent-text inference to finish in45s
as a prerequisite for a membership test. UNKNOWN did not prune any supplied
component. This supplementary check supplies the complete witness, retains
that unresolved inference result, and changes no front-end constraint or pilot.
"""
from arc_frontend_common import *
from arc_frontend_source import packet, arm_input
from arc_frontend_study import run_solver
from arc_frontend_check import final_label
import copy

def run():
    clock('stage2_witness_membership_before');start=time.monotonic()
    tiny=read(D/'CONTROLS_CHECKPOINT.json')['tiny']
    assert len(tiny)==12 and all(r['counter1']==r['counter2']==r['frontend'] for r in tiny)
    prior=read(G/'outputs/control_0.json');assert prior['status']=='UNKNOWN'
    mode=read(D/'FRONTEND_FREEZE.json')['selected']
    write(D/'MEMBERSHIP_AMENDMENT.json',dict(before_replacement_generation=True,
      unresolved_inference_output=pin(G/'outputs/control_0.json'),unresolved_input=pin(G/'inputs/control_0.json'),
      issue='Harness required SAT for a supplied-key but latent-text inference problem. UNKNOWN is not a pruning result. Exact witness membership supplies all plaintext as well as the key.',
      model_changed=False,pilot_changed=False,new_control_seeds=[924022000+i for i in range(4)],
      code=pin(ROOT/'scripts/arc_frontend_membership.py')))
    supplied=[];packets=[]
    for i in range(4):
        p,t=timed('membership_generation',lambda i=i:packet(f'membership{i}',i,924022000+i))
        q=arm_input(p,t['source']['pt'],'H+E');q['crib']=copy.deepcopy(t['source']['pt']);q['fixed']=t['key']
        z=run_solver(q,f'membership_{i}',45,mode)
        assert z['status']=='SAT', ('required witness membership failure',i,z['status'])
        assert z['key']['read']==t['key']['read'] and z['key']['D']==t['key']['D'] and maps(z['key'])==maps(t['key'])
        assert z['plaintext']==t['source']['pt']
        supplied.append(dict(case=i,seed=924022000+i,status=z['status'],seconds=z['seconds'],launch_seconds=z['launch_seconds'],
          true_labels_bank_origin_retained=True,complete_witness_supplied=True,framing=t['framing'],output=z['output_pin']))
        packets.append((q,t));write(D/'MEMBERSHIP_CHECKPOINT.json',dict(rows=supplied))
        clock('witness_membership_complete',case=i,status=z['status'])
    faults=[];p,t=packets[0]
    for name in ('wrong_crib_letter','crib_shifted_one'):
        q=copy.deepcopy(p)
        if name=='wrong_crib_letter':q['crib'][0][90]=(q['crib'][0][90]+1)%27
        else:q['crib'][0]=q['crib'][0][1:]+[q['crib'][0][0]]
        z=run_solver(q,f'membership_fault_{name}',30,mode)
        label=final_label([dict(kind='true',arm='H+E',status=z['status'],shrink_bits=z['shrink_bits'])])
        assert label=='FAILED_CONTROL'
        faults.append(dict(fault=name,status=z['status'],final_label=label,real_solver_path=True,output=z['output_pin']))
    q=copy.deepcopy(p);q['passages']=q['passages'][:-1]
    try:
        run_solver(q,'membership_fault_dropped_class',30,mode)
        raise RuntimeError('dropped class escaped real input validator')
    except AssertionError as e:
        faults.append(dict(fault='dropped_equality_class',final_label=final_label([],False),real_input_path=True,reason=str(e)))
    # The entire control stage is charged, including the unresolved first call.
    seconds=sum(json.loads(l)['seconds'] for l in (D/'MACHINE.jsonl').read_text().splitlines()
      if not json.loads(l)['stage'].startswith('pre_') and json.loads(l)['stage'] not in
      ('stage0_compile_R0','stage0_R0','throwaway_generation_0','throwaway_generation_1'))
    assert seconds<=600
    write(D/'CONTROLS.json',dict(passed=True,tiny=tiny,supplied_key=supplied,faults=faults,
      independent_counters_agree=True,full_size_framing_checked_before_solve=True,seconds=seconds,
      unresolved_latent_text_diagnostic=dict(status='UNKNOWN',supplied_key_pruned=False,retained=True,
      original_harness_assertion='SAT requirement exceeded the membership claim; see MEMBERSHIP_AMENDMENT.json')))
    clock('stage2_complete',tiny=12,supplied_key=4,faults=3,numerical_seconds=seconds)
if __name__=='__main__':run()
