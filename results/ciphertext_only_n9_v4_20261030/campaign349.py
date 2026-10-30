"""Stage budgets, fixed schedules, input/output seals and post-seal evaluation."""
import json,random,time
from common import ROOT,REPO,save,clock,digest
from experiment349 import plant,run,seal
from verify349 import grade
from analyze349 import analyze,digest_text
from pool349 import check_bootstrap

MISSES=[289100001,289100003,289100005,289100007]
CODE=['search349.cpp','solver_single349.py','solver349.py','pool349.py','analyze349.py','campaign349.py','experiment349.py','verify349.py','solver270.py','prior270.py','common.py']
HISTORY=['../full_partition_scaling_20261029/'+x for x in ['source_probability.py','source_bounds.py','prefix.py','posterior.py','likelihood_signature.py']]+['../differential_crib_solver_20261029/model.py']

def freeze():
    assert json.loads((ROOT/'STAGE1.json').read_text())['status']=='PASS'
    assert json.loads((ROOT/'CONDITIONAL_ACTION_CHECK.json').read_text())['status']=='PASS'
    assert json.loads((ROOT/'CONTROLS.json').read_text())['status']=='PASS'
    assert json.loads((ROOT/'VALIDATION.json').read_text())['status']=='PASS'
    save('BOOTSTRAP_CONTROL.json',check_bootstrap())
    save('V4_PROTOCOL.json',dict(checkpoint=clock('v4_protocol_fixed'),
        native_seconds_per_seed=60,min_seeds=2,max_seeds=4,whole_case_seconds=420,
        stopping='After2,3,4 independent seeds, pool raw conditional class means weighted by draw count; stop as soon as bootstrap probability of same selected ball>=.8, otherwise stop at4 seeds. No1-seed stopping.',
        clarification_of316='316 prepared exactly4 seeds and reported .8 stability without an early stop. This task explicitly requests a stop rule; this preregistered min2/max4 sequential interpretation is frozen before fresh packets.',
        pooling='Unchanged exact Fraction maximum radius floor(L/50) positive-source legal discovered centre; lexicographic tie rule',
        classifier316='DISCOVERY if planted exact class absent; otherwise NOISE for disagreeing selected radius9 neighborhoods or pooled reversal of original choice; INFORMATION when all4 agree on non98% ball, delta>seedSD and bootstrap lower>0; otherwise UNRESOLVED, conservatively a search/noise miss in dev gate.',
        added_rule='STABLE-INFORMATION overrides NOISE when>=7/8 seeds select the same pooled non98% ball and bootstrap2.5% selected-minus-planted ball mass>0. DISCOVERY has priority.',
        bootstrap='Same whole-seed resampling law as316; exact multinomial multiplicities compress8^8 ordered draws into6435 count vectors. Float64 diagnostic only, not posterior exactness.',
        unchanged='270 source likelihood, TC prior, legality,9 resets, anonymous alignment,98% ball and any legal positive-source witness null rule',
        actual_input=False,owner_recovery_gate_credit=0))
    save('V4_FREEZE.json',dict(pins={x:digest(ROOT/x) for x in CODE+HISTORY+['V4_PROTOCOL.json','generated/search349']},checkpoint=clock('v4_code_frozen')))

def assert_pins():
    pins=json.loads((ROOT/'V4_FREEZE.json').read_text())['pins']
    assert all(digest(ROOT/x)==v for x,v in pins.items())

def stage2():
    assert_pins();before=time.monotonic();clock('stage2_before')
    schedule=[dict(tag=tag,replicate=rep,seed=349100000+100*i+rep,stem=f'miss{tag}_r{rep}') for rep in range(8) for i,tag in enumerate(MISSES)]
    save('STAGE2_PROTOCOL.json',dict(schedule=schedule,native_seconds=120,whole_case_seconds=210,stage_seconds=4200,stage_start_monotonic=before,
        rule=json.loads((ROOT/'V4_PROTOCOL.json').read_text())['added_rule'],classifier='Unchanged316 plus preregistered stability override',checkpoint=clock('stage2_schedule_sealed')))
    for tag in MISSES:plant(9,tag)
    seal('STAGE2_INPUT_SEAL',[ROOT/f'generated/solver/packet{t}.input.json' for t in MISSES])
    done=[]
    for row in schedule:
        remaining=4200-(time.monotonic()-before)
        if remaining<185:break
        run(row['tag'],row['stem'],row['seed'],120,'solver_single349.py',min(210,remaining-60));done.append(row)
        save('STAGE2_PROGRESS.json',dict(rows=done,checkpoint=clock('stage2_run_checkpoint')))
    seal('STAGE2_OUTPUT_SEAL',[ROOT/f"generated/solver/{r['stem']}.output.json" for r in done])
    rows=[]
    for tag in MISSES:
        results=[json.loads((ROOT/f"generated/solver/{r['stem']}.output.json").read_text()) for r in done if r['tag']==tag]
        if not results:rows.append(dict(tag=tag,classification='NOT RUN',blocker='Stage2 time cap'));continue
        originalpath=REPO/f'results/ciphertext_only_rung_n9_20261029/generated/solver/n9dev{tag}.output.json'
        original=json.loads(originalpath.read_text()) if originalpath.exists() else None
        rows.append(analyze(tag,results,original))
    save('STAGE2.json',dict(status='COMPLETE' if len(done)==32 else 'INCOMPLETE_TIME_LIMIT',completed_runs=len(done),requested_runs=32,rows=rows,stage_seconds=time.monotonic()-before,checkpoint=clock('stage2_checkpoint')))
    print(json.dumps(dict(stage='stage2',completed=len(done),labels={r['tag']:r['classification'] for r in rows})),flush=True)

def classify(tag,result):
    reps=[json.loads((ROOT/f'generated/solver/{stem}.output.json').read_text()) for stem in result.get('replicate_stems',[])]
    for stem,v in result.get('replicate_seals',{}).items():assert digest(ROOT/f'generated/solver/{stem}.output.json')==v
    if not reps:return dict(tag=tag,classification='NOISE',reason='Pipeline whole-case timeout')
    out=analyze(tag,reps)
    selected=tuple(x for b in result['selected_text'] or [] for x in b)
    assert not selected or digest_text(selected)==out['pooled_selected_center_sha256']
    return out

def freeze_gate(name,tags,seeds,gate,budget):
    assert_pins()
    save(name+'_PROTOCOL.json',dict(tags=tags,seeds=seeds,solver=json.loads((ROOT/'V4_PROTOCOL.json').read_text()),gate=gate,stage_seconds=budget,
        source='unchanged generator N9 scale4 L476',null_rule='270 first7 cells preserved, remaining labels uniform except previous label; no redraw',
        success='>=98% globally aligned characters; all residual differences certified by two legal full exact reencryptions',checkpoint=clock(name+'_before_draw')))
    save(name+'_FREEZE.json',dict(pins={x:digest(ROOT/x) for x in CODE+HISTORY+[name+'_PROTOCOL.json','V4_PROTOCOL.json']},checkpoint=clock(name+'_frozen')))

def development():
    before=time.monotonic();clock('stage3_before')
    tags=list(range(349200000,349200008));seeds=list(range(349210000,349210008))
    freeze_gate('DEVELOPMENT',tags,seeds,'>=6/8 at98%; <=1 miss labelled DISCOVERY or NOISE (UNRESOLVED conservatively counts); STABLE-INFORMATION counts as accuracy failure',3600)
    for tag in tags:plant(9,tag)
    seal('DEVELOPMENT_INPUT_SEAL',[ROOT/f'generated/solver/packet{t}.input.json' for t in tags])
    for tag,seed in zip(tags,seeds):
        assert time.monotonic()-before+420<3600,'Stage3 time cap'
        run(tag,f'dev{tag}',seed,60,'solver349.py',420)
    seal('DEVELOPMENT_OUTPUT_SEAL',[ROOT/f'generated/solver/dev{t}.output.json' for t in tags])
    rows=[]
    for tag in tags:
        result=json.loads((ROOT/f'generated/solver/dev{tag}.output.json').read_text());row=grade(tag,result,f'dev{tag}');diag=classify(tag,result)
        row.update(diagnostic=diag,miss_cause=None if row['success'] else diag['classification'],seconds=result['seconds'],seeds=len(result.get('replicate_stems',[])))
        rows.append(row)
    k=sum(r['success'] for r in rows);counts={s:sum(r['miss_cause']==s for r in rows) for s in ['NOISE','DISCOVERY','INFORMATION','STABLE-INFORMATION','UNRESOLVED']}
    good=k>=6 and counts['NOISE']+counts['DISCOVERY']+counts['UNRESOLVED']<=1
    save('DEVELOPMENT.json',dict(status='PASS' if good else 'FAIL',successes=k,of=8,miss_counts=counts,rows=rows,stage_seconds=time.monotonic()-before,checkpoint=clock('stage3_checkpoint')))
    print(json.dumps(dict(stage='development',status='PASS' if good else 'FAIL',successes=k,miss_counts=counts)),flush=True)
    return good

def null_packet(plant_packet,tag):
    r=random.Random(tag);ct=[];n=plant_packet['params']['n']
    for row in plant_packet['ciphertext']:
        out=row[:7]
        for _ in row[7:]:
            x=r.randrange(n-1);out.append(x+(x>=out[-1]))
        ct.append(out)
    return dict(tag=tag,params=plant_packet['params'],ciphertext=ct)

def rung():
    before=time.monotonic();clock('stage4_before');assert json.loads((ROOT/'DEVELOPMENT.json').read_text())['status']=='PASS'
    tags=list(range(349300000,349300008));seeds=list(range(349310000,349310008))
    freeze_gate('RUNG',tags,seeds,'>=3/4 plants at98% with certificates and0/4 accepted nulls',3600)
    for i in range(4):
        plant(9,tags[i]);pp=json.loads((ROOT/f'generated/solver/packet{tags[i]}.input.json').read_text())
        save(f'generated/solver/packet{tags[4+i]}.input.json',null_packet(pp,tags[4+i]))
    seal('RUNG_INPUT_SEAL',[ROOT/f'generated/solver/packet{t}.input.json' for t in tags])
    for tag,seed in zip(tags,seeds):run(tag,f'rung{tag}',seed,60,'solver349.py',420)
    seal('RUNG_OUTPUT_SEAL',[ROOT/f'generated/solver/rung{t}.output.json' for t in tags])
    rows=[];nulls=[]
    for tag in tags[:4]:
        result=json.loads((ROOT/f'generated/solver/rung{tag}.output.json').read_text());rows.append(grade(tag,result,f'rung{tag}'))
    for i,tag in enumerate(tags[4:]):
        result=json.loads((ROOT/f'generated/solver/rung{tag}.output.json').read_text());packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text());pp=json.loads((ROOT/f'generated/solver/packet{tags[i]}.input.json').read_text())
        assert packet==null_packet(pp,tag);assert all(x!=y for b in packet['ciphertext'] for x,y in zip(b,b[1:]))
        nulls.append(dict(tag=tag,accepted=result['accepted'],completed=not result.get('return_status','').endswith('TIMEOUT'),seconds=result['seconds']))
    k=sum(r['success'] for r in rows);nk=sum(r['accepted'] for r in nulls);good=k>=3 and nk==0 and all(r['completed'] for r in nulls)
    save('RUNG.json',dict(status='PASS' if good else 'FAIL',plants=k,of_plants=4,nulls_accepted=nk,of_nulls=4,rows=rows,nulls=nulls,stage_seconds=time.monotonic()-before,checkpoint=clock('stage4_checkpoint')))
    print(json.dumps(dict(stage='rung',status='PASS' if good else 'FAIL',plants=k,nulls_accepted=nk)),flush=True)

if __name__=='__main__':
    freeze();stage2()
    if development():rung()
    else:save('RUNG.json',dict(status='NOT RUN',blocker='Stage3 binding development gate failed; no rung packets generated',checkpoint=clock('stage4_not_run')))
