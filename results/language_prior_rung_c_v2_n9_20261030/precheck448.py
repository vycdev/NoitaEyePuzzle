"""Mandatory full-length P0. No later-stage generation on a failed P0."""
import json,os,time
from common import ROOT,save,clock,digest
from experiment448 import generate,run_A,select,seal,grade,read,gains

def main():
    start=time.monotonic();clock('P0_before')
    files=['source448.py','experiment448.py','precheck448.py','language436.py','generated/language_model.json','SOURCE_DESIGN.json','V4_PROTOCOL.json','search349.cpp','generated/search349']
    save('P0_PLAN.json',dict(plants=list(range(448000000,448000008)),full_length=True,success_rule='B2 planted-class posterior gain mean>0 and>=6/10 positive across8fresh+2sealed436; discovered classes only; absent class makes P0 fail (no made-up zero gain).',
        B2='Exact Markov-surrogate generative likelihood, same key-class masses, no origin labels; 436 book map/splits/model frozen read-only.',
        A='Frozen349 source/search/pool/stop; class-MAP selection for arm comparison; original ball rule also graded.',
        stage0_max_seconds=2700,files={f:digest(ROOT/f) for f in files},checkpoint=clock('P0_frozen_before_generation')))
    tags=list(range(448000000,448000008))
    for tag in tags:generate(tag)
    seal('P0_INPUT_SEAL',[ROOT/f'generated/solver/packet{tag}.input.json' for tag in tags])
    costs=[]
    for tag in tags:
        before=time.monotonic();run_A(tag);select(tag)
        costs.append(dict(tag=tag,seconds=time.monotonic()-before))
        save('P0_PROGRESS.json',dict(completed=costs,checkpoint=clock(f'P0{tag}_checkpoint')))
        print(json.dumps(dict(stage='P0',**costs[-1])),flush=True)
    seal('P0_OUTPUT_SEAL',[ROOT/f'generated/solver/{a}{t}.output.json' for t in tags for a in ('A','B2','A_BALL')])
    rows=[]
    from verify349 import grade as physical_grade
    for tag in tags:
        arms={a:grade(tag,a) for a in ('A','B2')}
        ball=physical_grade(tag,read(f'generated/solver/A_BALL{tag}.output.json'),f'A_BALL{tag}')
        rows.append(dict(tag=tag,arms=arms,A_original98ball=ball,B2_gain_bits=gains(arms)))
    old=read('DIAGNOSIS.json')['rows'];allgains=[r['B2_gain_bits'] for r in rows]+[r['B2_gain_bits'] for r in old]
    finite=all(g is not None for g in allgains);mean=sum(allgains)/10 if finite else None
    positives=sum(g is not None and g>0 for g in allgains);passed=finite and mean>0 and positives>=6
    save('P0.json',dict(status='PASS' if passed else 'PRIOR_MISSPECIFIED',fresh_plants=8,historical_plants=2,mean_gain_bits=mean,positive_gains=positives,total=10,
        gains=allgains,rows=rows,A_MAP_successes=sum(r['arms']['A']['success'] for r in rows),B2_MAP_successes=sum(r['arms']['B2']['success'] for r in rows),
        A_original_ball_successes=sum(r['A_original98ball']['success'] for r in rows),seconds=time.monotonic()-start,case_times=costs,checkpoint=clock('P0_checkpoint')))
    assert clock('stage0_checkpoint')['awake_seconds']<=2700,'Stage0 45minute cap'
    print(json.dumps(dict(stage='P0_COMPLETE',status='PASS' if passed else 'PRIOR_MISSPECIFIED',mean=mean,positive=positives)),flush=True)

if __name__=='__main__':
    try:os.nice(10)
    except PermissionError:pass
    main()
