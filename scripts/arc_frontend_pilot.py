"""The frozen 28-call pilot. Preparation and answer grading are separate phases."""
from arc_frontend_common import *
from arc_frontend_source import packet, arm_input, BOOKIDS
from arc_frontend_engine import verify
from arc_frontend_check import final_label, check
from arc_frontend_study import run_solver
from arc_frontend_readability import readability, source_pins
import statistics

def prepare():
    clock('stage3_prepare_before');assert read(D/'CONTROLS.json')['passed']
    fr=read(D/'FRONTEND_FREEZE.json')
    for h in [fr['protocol']]+fr['files']:assert pin(h['path'])==h
    write(D/'PILOT_CODE_FREEZE.json',dict(files=[pin(ROOT/'scripts/arc_frontend_pilot.py'),pin(ROOT/'scripts/arc_frontend_readability.py')],readability_inputs=source_pins(),protocol=fr['protocol'],before_fresh_plants=True))
    for cohort in range(8):
        work=[]
        for i in range(4):
            p,t=timed('pilot_plant_generation',lambda i=i:packet(f'pilot_c{cohort}_plant{i}',i,924030000+1000*cohort+i))
            q,u=timed('pilot_null_generation',lambda i=i:packet(f'pilot_c{cohort}_null{i}',i,924730000+1000*cohort+i))
            work.append((p,t,q,u))
        if all(work[i][1]['source']['pt'][0][:6]!=work[(i+2)%4][1]['source']['pt'][0][:6]
               and work[i][1]['source']['pt'][0][:6]!=work[i][3]['source']['pt'][0][:6] for i in range(4)):break
    else:raise RuntimeError('SOURCE_COHORT_DISTINCT_SIXGRAM_CAP')
    jobs=[];meta=[]
    for i,(p,t,q,u) in enumerate(work):
        meta.append(dict(case=i,language=p['language'],book=t['source']['book'],plant=pin(G/'inputs'/f"{p['id']}.json"),
                         plant_answer=pin(G/'answers'/f"{p['id']}.json"),null=pin(G/'inputs'/f"{q['id']}.json"),
                         null_answer=pin(G/'answers'/f"{q['id']}.json"),plant_framing=check(p['cipher']),null_framing=check(q['cipher'])))
    for arm in ('O6+E','H+E','E'):
        for i,(p,t,q,u) in enumerate(work):
            kinds=('true',) if arm=='E' else ('true','wrong','null')
            for kind in kinds:
                carrier=q if kind=='null' else p
                letters=work[(i+2)%4][1]['source']['pt'] if kind=='wrong' else t['source']['pt']
                z=arm_input(carrier,letters,arm);ident=f'pilot_{arm.replace("+", "_")}_{i}_{kind}'
                path=G/'inputs'/f'{ident}.json';write(path,z)
                truth=G/'answers'/f"{carrier['id']}.json"
                jobs.append(dict(case=i,kind=kind,arm=arm,id=ident,input=pin(path),answer_path=str(truth),cap=60))
    assert len(jobs)==28
    write(D/'PILOT_INPUTS.json',dict(cohort=cohort,rows=meta,jobs=jobs,before_any_solve=True,procedural_separation_only=True))
    sourcepins=[]
    for bid in BOOKIDS:sourcepins.append(pin(G/'books'/f'text{bid}.txt'))
    write(D/'SOURCES.json',dict(books=BOOKIDS,files=sourcepins,source='Cached public Gutenberg text from904; copied read-only, normalized toA27 at draw',
      excluded_916=[1400,11940,1342,13691],excluded_919=[174,768,1661,219,11295,13140,10492,13173],
      excluded_920=[1400,1342,11940,13691],excluded_921=[1400,1342,5186,11940,13920,7000],
      all_required_disjoint=True))
    clock('stage3_prepare_complete',plants=4,nulls=4,jobs=28,cohort=cohort)
    return jobs

def run():
    clock('stage3_before');initial_machine=used();jobs=prepare();rows=[]
    for job in jobs:
        clock('pilot_case_before',id=job['id'],numerical_used=used())
        assert used()+60<3000 and used()-initial_machine+60<=1680,'numerical budget forbids next whole run'
        p=read(job['input']['path']);assert pin(job['input']['path'])==job['input']
        z=run_solver(p,job['id'],60,read(D/'FRONTEND_FREEZE.json')['selected'])
        row={k:v for k,v in z.items() if k not in ('key','plaintext','statistics')}
        row.update(case=job['case'],kind=job['kind'],arm=job['arm'],id=job['id'],language=p['language'])
        rows.append(row);write(D/'PILOT_CHECKPOINT.json',dict(rows=rows,answer_grading_started=False))
        clock('pilot_case_complete',id=job['id'],status=z['status'],seconds=z['launch_seconds'])
    write(D/'PILOT_SEAL.json',dict(outputs=[r['output_pin'] for r in rows],before_answer_grading=True,
      utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    # Only after all28 outputs are sealed are planted texts reopened for grades.
    for r,job in zip(rows,jobs):
        p=read(job['input']['path']);z=read(r['output_pin']['path']);truth=read(job['answer_path'])
        r.update(verified_witness=False,exact_plaintext=False,correct_characters=None,readability_v3='NOT_EVALUATED_NO_COMPLETE_CANDIDATE')
        if z['status']=='SAT':
            verify(p,z['key'],z['plaintext']);r['verified_witness']=True
            r['exact_plaintext']=z['plaintext']==truth['source']['pt']
            r['correct_characters']=sum(x==y for a,b in zip(z['plaintext'],truth['source']['pt']) for x,y in zip(a,b))
            r['readability_v3']=readability(z['plaintext'])
        r['bank_origin_unique']='NOT_PROVED'
    label=final_label(rows)
    per={}
    for arm in ('O6+E','H+E','E'):
        rr=[r for r in rows if r['arm']==arm];true=[r for r in rr if r['kind']=='true']
        bits=[r['shrink_bits'] for r in true if r['shrink_bits'] is not None]
        per[arm]=dict(true_kept=sum(r['status']!='UNSAT' for r in true),true_total=len(true),true_sat=sum(r['status']=='SAT' for r in true),
          wrong_unsat=sum(r['kind']=='wrong' and r['status']=='UNSAT' for r in rr),null_unsat=sum(r['kind']=='null' and r['status']=='UNSAT' for r in rr),
          median_seconds=statistics.median(r['launch_seconds'] for r in rr),shrink_min=min(bits),shrink_max=max(bits),
          status_counts={s:sum(r['status']==s for r in rr) for s in ('SAT','UNSAT','UNKNOWN')})
    total=used()-initial_machine;assert total<=1680
    write(D/'PILOT.json',dict(label=label,rows=rows,per_arm=per,all_outputs_sealed_before_grading=True,
      solver_calls=28,numerical_seconds=total,case_cap_seconds=60,engine_cap_seconds=57,
      no_unknown_readable_plaintext=not any(isinstance(r['readability_v3'],dict) and r['readability_v3']['accepted'] for r in rows),no_recovery_gate_credit=True))
    clock('stage3_complete',label=label,calls=28,numerical_seconds=total)
if __name__=='__main__':run()
