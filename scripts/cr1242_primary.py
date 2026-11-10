"""Close the original ladder inside its fixed75minute stage budget.

Unlaunched cases are sealed as unrun, never as a solver rejection, and their
answers are not opened. No change to frozen native inputs, settings or caps.
"""
import cr1242_run as base
from cr1242_run import *
import datetime

CUTOFF=datetime.datetime.fromisoformat('2026-11-10T05:11:20+00:00')

def remaining():return (CUTOFF-datetime.datetime.now(datetime.timezone.utc)).total_seconds()

def finish_R():
    checkpoint('stage3_R_start',remaining_stage_seconds=remaining())
    rows=load(GEN/'cohort_R.json');completed=[];unrun=[]
    for wave,start in enumerate(range(0,len(rows),2)):
        if remaining()<610:
            unrun=[dict(label=r['label'],language=r['language'],null=r['null'],status='UNRUN_STAGE_TIME_LIMIT',reason='Next unchanged600s call plus launch/cleanup cannot fit the frozen05:11:20stage boundary') for r in rows[start:]]
            break
        completed+=runbatch(f'R_wave{wave}',rows[start:start+2])
    dump('SEAL_R1242.json',dict(utc=utc(),rows=completed,unrun=unrun,all_selected_outputs_sealed_before_grading=True,full_planned_rung_complete=not unrun))
    seals={}
    for name in ['L20','OT12','R']:seals[name]=load(OUT/f'SEAL_{name}1242.json','seal original ladder before any ladder answer reveal')
    dump('PRIMARY_LADDER_SEAL1242.json',dict(utc=utc(),rungs=seals,complete_outputs=sum(len(v['rows']) for v in seals.values()),planned_outputs=18,unrun=unrun,all_output_or_unrun_decisions_sealed_before_any_answer=True,qualification='An unrun case is incomplete at a genuine stage-time boundary, not a cap or model death. Its evaluator answer remains unopened.'))
    checkpoint('stage3_primary_sealed',completed=sum(len(v['rows']) for v in seals.values()),unrun=len(unrun),remaining_stage_seconds=remaining())

def grade_primary():
    seal=load(OUT/'PRIMARY_LADDER_SEAL1242.json','global primary seal required before grading')
    results={name:grade(name) for name in ['L20','OT12']}
    planned=load(GEN/'cohort_R.json');done={r['label'] for r in seal['rungs']['R']['rows']};subset=[r for r in planned if r['label'] in done]
    if subset:
        original_load=base.load
        def selected_load(path,purpose='own frozen input'):
            if Path(path)==GEN/'cohort_R.json':return subset
            return original_load(path,purpose)
        base.load=selected_load
        try:rr=grade('R')
        finally:base.load=original_load
    else:
        rr=dict(utc=utc(),batch='R',rows=[],owner=0,strict=0,exact=0,plants=0,nulls=0,readable_nulls=0,powered=False)
    rr.update(planned_plants=4,planned_nulls=2,unrun=seal['rungs']['R']['unrun'],complete=not seal['rungs']['R']['unrun'])
    # R can power only with all declared controls completed and3plant wins.
    rr['powered']=rr['powered'] and rr['complete']
    dump('GRADE_R1242.json',rr);results['R']=rr
    dump('PRIMARY_LADDER1242.json',dict(utc=utc(),rungs=results,actual_eligible_rungs=[name for name in ['OT12','R'] if results[name]['powered']],
         comparison_ACTDEC=dict(L20=dict(owner='4/4',strict='2/4',cap=300),OT12=dict(owner='2/4',strict='0/4',cap=300,note='1240fullbank, not1238C12'),R=dict(owner='0/4',strict='0/4',cap=300)),
         scope='Fresh different books/windows; descriptive comparison, not paired numerical superiority. Only the declared original primary is graded here; unrun answers remain unopened.'))
    checkpoint('stage3_primary_graded',eligible=[name for name in ['OT12','R'] if results[name]['powered']])

if __name__=='__main__':
    if sys.argv[1]=='finish':finish_R()
    else:grade_primary()
