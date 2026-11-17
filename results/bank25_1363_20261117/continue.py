"""Predeclared completion policy under BANK25's carried stage ceilings."""
import run as a
from run import *

CEILING=60*(20+100+90)
CASE_WALL=3000+780  # six indivisible pool calls on two workers, then two arms
def freeze():
    assert not (R/'CONTINUATION_POLICY.json').exists()
    dump('CONTINUATION_POLICY',dict(frozen_utc=utc(),before_pilot_grades=not (R/'STAGE2_PILOT.json').exists(),
        cumulative_stage2_ceiling_seconds=CEILING,hard_task_seconds=14400,
        calculation=dict(pilot_four_arms_worker_seconds=3120,both_extra_pools_worker_seconds=10800,both_extra_arms_worker_seconds=3120,
            extra_two_case_minimum_wall_seconds=6960,all_stage2_minimum_wall_seconds=8520,
            single_extra_case_pool_minimum_wall_seconds=3000,single_extra_case_with_two_arms_seconds=CASE_WALL),
        interpretation='Carry all unused Stage0/1 time forward, using their20+100 plus Stage2 90 minute cumulative ceiling. Stage3 is conditional on dev GO and cannot be borrowed backward. The optional two-case extension cannot fit this ceiling after the pilot.',
        order=['FI_a','EN1'],policy='If the owner100-minute hard-task remaining-time floor holds, complete FI_a with unchanged six calls and both780s arms. Next complete EN1 only if its full frozen case fits the carried stage ceiling. Never truncate or rerun a completed call. If fewer than2 two-step certificates remain mathematically possible, STOP by futility. GO with an unrun case requires the frozen GO inequality to hold for every possible outcome of that case; otherwise incomplete due the precise stage time ceiling.',
        no_solver_or_budget_change=True,source=pin(Path(__file__))))
    checkpoint('Stage 2 continuation budget policy frozen before pilot grades')
def complete_case(tag):
    before=clock('case_'+tag+'_before',True)
    assert before+CASE_WALL+30<CEILING,'FULL_CASE_DOES_NOT_FIT_STAGE2'
    specs=[dict(tag=f'{tag}_pool{j}',args=['pool_child',tag,str(j)],cap=c) for j,c in enumerate([1200]*3+[600]*3)]
    jobs(specs,'additional_'+tag+'_pool',CEILING-800)
    make_pool(tag);one=build_bank(tag,1);two=build_bank(tag,2,1)
    f=read(R/'RUN_FREEZE.json');f['banks'][tag]=dict(one=one['bank'],two=two['bank']);dump('RUN_FREEZE',f)
    dump('BANK_SEALED_'+tag,dict(utc=utc(),one=one,two=two,settings_changed=False))
    jobs([dict(tag=f'{tag}_{arm}',args=['pipeline',tag,arm],cap=780) for arm in ('one','two')],'additional_'+tag+'_arms',CEILING-20)
    checkpoint('Stage 2 '+tag+' both arm outputs sealed before grade')
    row=arm_grades([tag])[0]
    dump('CASE_'+tag,dict(utc=utc(),row=row,all_outputs_sealed_before_grade=True))
    return row
def main():
    priority();policy=read(R/'CONTINUATION_POLICY.json');assert policy['before_pilot_grades']
    assert pin(Path(__file__))==policy['source']
    p=read(R/'STAGE2_PILOT.json');rows=p['rows'][:];unrun=['FI_a','EN1']
    remaining=14400-clock('after_pilot_extension_floor',True)
    if remaining>=6000:
        for tag in ('FI_a','EN1'):
            if clock('full_case_fit_'+tag)+CASE_WALL+30>=CEILING:break
            rows.append(complete_case(tag));unrun.remove(tag)
            if sum(r['two']['certified'] for r in rows)+len(unrun)<2:break
    wins={arm:sum(r[arm]['certified'] for r in rows) for arm in ('one','two')}
    go=wins['two']>=2 and wins['one']+len(unrun)<wins['two']
    impossible=wins['two']+len(unrun)<2
    status='GO' if go else 'STOP' if impossible or not unrun else 'INCOMPLETE_TIME_LIMIT'
    dump('STAGE2',dict(status=status,rows=rows,certified=wins,completed_plants=len(rows),named_plants=4,unrun=unrun,
        all_outputs_sealed_before_grade=True,go_robust_to_every_unrun_outcome=go,
        reason='Frozen GO inequality guaranteed even under every unrun control outcome' if go else 'Fewer than2 two-step certificates possible even if every unrun plant succeeds' if impossible else 'Frozen full next case cannot fit the carried Stage2 ceiling; no shortened call launched' if unrun else 'Frozen development GO rule not met',
        stage2_ceiling_seconds=CEILING,required_next_case_wall_seconds=CASE_WALL,remaining_stage2_seconds=CEILING-clock('stage2_completion'),remaining_hard_task_seconds=14400-clock('stage2_completion_hard'),
        budget_conflict='Both extra cases require116 wall minutes after the26-minute pilot; Stage2 ceiling90 minutes plus unused prior time cannot hold the142-minute total.',
        owner_gate_credit=0,fresh_solver_calls=0))
    checkpoint('Stage 2 '+status+' under the frozen carried time ceiling')
if __name__=='__main__':globals()[sys.argv[1]]()
