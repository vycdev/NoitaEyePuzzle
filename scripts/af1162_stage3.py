"""Fresh frozen gate at each design's shortest powered synthetic rung."""
from af1162_experiment import *
from concurrent.futures import ThreadPoolExecutor
clock('stage3_start')
control=R/'AFFCOORD_EXACT_CONTROLS1162.json'
if not control.exists() or read(control).get('code')!=pin(ROOT/'scripts/af1162_coord_linear.py'):
    subprocess.run([PY,str(ROOT/'scripts/af1162_coord_controls.py')],check=True)
import af1162_readability as lm
lm.model()
ladder=read(R/'LADDER1162.json');res=read(R/'RESERVATIONS1162.json')
for filename in ['AFFCOORD_COMPANION1162.json','AFFCOORD_LINEAR_COMPANION1162.json']:
    companion=R/filename
    if companion.exists():
        extra=read(companion)
        for d in ladder['rows']:
            if d['design']==extra['design']:
                d.setdefault('AFFCOORD_initial',d['AFFCOORD'].copy())
                d.setdefault('AFFCOORD_companions',[]).append(extra['plant'])
                if extra['plant']['result']['status'] in ('SAT','UNSAT'):d['AFFCOORD'][extra['case']]=extra['plant']
write(R/'LADDER1162.json',ladder)
chosen=ladder['L_star_by_design'];encoding=ladder['encoding']
freeze=dict(status='FROZEN_BEFORE_GATE_CASES',chosen_rungs=chosen,seeds=res['seeds']['gate'],null_seeds=res['seeds']['gate_nulls'],books=res['roles']['gate'],caps=dict(source=420,decode=600,null_build=60),selection='Unchanged ladder consumer selection; no score optimization',owner_rule='>=3/4correct>=1007of1027, every residual certified equivalent by exact legal reencryption, all returned messages reencrypt, matched nulls unreadable; unique plaintext exact.',authority='Only an Rgate can authorize an unknown-naming ciphertext-only Eye decode. C24/C12are weaker opening-crib gates. N0is a supplied-naming component gate and cannot authorize free-naming recovery.',code=[pin(p) for p in sorted((ROOT/'scripts').glob('af1162_*.py'))],gate_stage_deadline_utc=(START+dt.timedelta(seconds=8700)).isoformat())
write(R/'GATE_FREEZE1162.json',freeze)
checkpoint('stage3 freeze fresh gate rungs and supplied-information scope')

def design(name):
    rung=chosen.get(name)
    if rung is None:return dict(design=name,status='UNRUN',reason='No FULL_POWEREDrung',rung=None,plants_generated=0,plants=[],nulls=[])
    sources=[];outs=[];nulls=[];grades=[];sealed=[]
    for case in range(4):
        elapsed=clock(f'stage3_{name}_{case}_before')
        if elapsed>8100:
            for _ in range(case,4):
                sources.append(dict(status='UNRUN',reason='Stage3time limit reserves remaining Eye/close stages'));outs.append(unrun('Stage3time limit'));nulls.append(unrun('Stage3time limit'))
            break
        source=run_source(name,1162400000+case,res['roles']['gate'][case],f'{name}_gate{case}');sources.append(source)
        if source['status']!='READY':outs.append(unrun('Source construction WALL'));nulls.append(unrun('Source construction WALL'));continue
        truth=read(ROOT/source['answer']['path']);nu=null_build(truth['ciphertext'],1162450000+case,f'{name}_gate{case}_nullbuild')
        spec=make_spec(name,truth['ciphertext'],rung,truth,600,encoding)
        row=call('scripts/af1162_decode.py',spec,600,f'{name}_gate{case}');outs.append(row)
        if nu['result']['status']=='PASS':
            ns=make_spec(name,load_result(nu)['ciphertext'],rung,truth,600,encoding)
            nulls.append(call('scripts/af1162_decode.py',ns,600,f'{name}_gate{case}_null'))
        else:nulls.append(unrun('Strict null constructor WALL'))
        sealed.extend([r.get('output') for r in [row,nulls[-1]] if r.get('output')])
    # Entire cohort's selections are sealed before revealing any answer counts.
    write(R/f'GATE_{name}_OUTPUT_SEAL1162.json',dict(files=sealed,sealed_before_answer_grading=True,procedural_blinding='One executor; solver sees declared inputs only. No OS or independent blindness claimed.'))
    for source,row in zip(sources,outs):
        grades.append(grade(source,row) if source['status']=='READY' else dict(status='UNRUN',correct=None,success=False,total=1027))
    unreadable=all(r['result']['status'] in ('UNSAT','CAPPED') or (r['result']['status']=='SAT' and not r['result'].get('A27_v3',{}).get('accepted_v3',False)) for r in nulls)
    good=sum(g['success'] for g in grades)>=3 and unreadable and len(nulls)==4 and all(r['result']['status']!='UNRUN' for r in nulls)
    return dict(design=name,rung=rung,status='GATE_PASS' if good else 'WALL',gate_kind='ciphertext_only_unknown_naming' if rung=='R' else 'opening_crib' if rung in ('C12','C24') else 'supplied_naming_component',authorizes_free_naming_Eye=good and rung=='R',sources=sources,plants=outs,nulls=nulls,grades=grades,successes=sum(g['success'] for g in grades),nulls_unreadable=unreadable,plant_summary=summarize(outs),null_summary=summarize(nulls))

with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(design,DESIGNS))
consumed=read(R/'RESERVATIONS1162.json')
consumed['used_ids']=sorted({read(p)['book'] for p in (G/'inputs').glob('*_source.json')})
consumed['source_attempted_ids']=consumed['used_ids']
write(R/'RESERVATIONS1162.json',consumed)
write(R/'GATE1162.json',dict(rows=rows,free_naming_authorized=[r['design'] for r in rows if r.get('authorizes_free_naming_Eye')]))
draft=[]
for row in ladder['rows']:
    rr=next(r for r in row['rungs'] if r['rung']=='R');first=rr['plants'][0]
    reason=first.get('child',{}).get('monitor_receipt',{}).get('reason')
    seconds=first.get('child',{}).get('wall_seconds',0)
    timed=first['result']['status']=='CAPPED' and reason in (None,'TIME') and seconds>=.9*900
    draft.append(dict(design=row['design'],REQUEST_DRAFT_1162_READY=timed and first['child']['wall_seconds']<=9000,observed_seconds=first.get('child',{}).get('wall_seconds'),reason='Genuine timed ciphertext-only wall, within10x900scap; an extended agent-only synthetic run may be proposed, no recovery prediction or queue submission.' if timed else 'No measured ciphertext-only time wall supplies the requested performance evidence.'))
write(R/'REQUEST_DRAFT1162.json',dict(rows=draft,REQUEST_DRAFT_1162_READY=any(r['REQUEST_DRAFT_1162_READY'] for r in draft),queue_submitted=False))
clock('stage3_complete',gates=[(r['design'],r['status'],r.get('rung')) for r in rows])
checkpoint('stage3 sealed fresh gates and ciphertext-only wall readiness')
