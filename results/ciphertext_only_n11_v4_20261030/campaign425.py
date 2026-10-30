"""Step425 frozen N11 pilot, budget choice, sealed development and fresh rung."""
import hashlib
import json
import time
import common425 as c
c.install()
from experiment425 import run_case
from experiment349 import plant,seal
from campaign349 import null_packet
from verify349 import grade
from analyze349 import analyze

def read(name):return json.loads((c.ROOT/name).read_text())

def assert_pins():
    for r in read('SOURCE_MANIFEST.json')['rows']:
        assert c.digest(c.Path(r['path']))==r['expected'],r['path']

def freeze():
    assert read('REGRESSION.json')['status']=='PASS'
    assert_pins()
    p=c.history().parameters(11,4)
    protocol=dict(step=425,synthetic_only=True,actual_input=False,owner_gate_credit=0,
        params=p,scale=4,body_count=9,total_length=sum(p['lengths']),
        primary=dict(name='B1',native_seconds=60,whole_case_seconds=240),
        alternative=dict(name='B2',native_seconds=120,whole_case_seconds=480),
        min_seeds=2,max_seeds=4,bootstrap_stop_probability=.8,
        solver='Unmodified349 code in place; common425 path/clock adapter and unused import shims only',
        pooling='Unchanged exact Fraction discovered mass and legal positive-source 98% ball; global anonymous alignment',
        null='270 unchanged: preserve first7 cells per body, uniform subsequent labels excluding previous; no redraw',
        pilot_tags=[425100000,425100001,425100002],pilot_null_parent=425100000,
        pilot_solver_seeds={'B1':[425110000,425110001,425110002],'B2':[425120000,425120001,425120002]},
        development_tags=list(range(425200000,425200008)),development_solver_seeds=list(range(425210000,425210008)),
        rung_tags=list(range(425300000,425300008)),rung_solver_seeds=list(range(425310000,425310008)),
        power='At least one plant finds a complete class under either arm; if neither does, skip development/rung',
        budget_choice='B1 unless B1 finds no complete plant class and B2 does; B2 only if twice the conservative16-case Stages2/3 forecast fits remaining minus1800s; otherwise B1',
        development_pass='>=7/8 plants at98% with exact physical reencryption and two-witness residual equivalence',
        rung_pass='>=3/4 plants at98% with exact physical reencryption and certificate,0/4 accepted nulls and4/4 completed null pipelines',
        seal='All cohort output files sealed and hashed before any answer grading; evaluator files outside solver directory; process/dataflow withholding, not permission isolation',
        classifier='Exactly349 analyze349: exact planted class absent=>DISCOVERY;8 seeds and>=7 agree plus positive lower delta=>STABLE-INFORMATION; disagreeing balls=>NOISE;4 same seeds with delta>SD and positive bootstrap lower=>INFORMATION;otherwiseUNRESOLVED. No eight-seed stability claim under max4.',
        timeout='Strict whole-pipeline wall cap includes source/pooling overhead; no completed output=>failure; retained complete seed outputs diagnostic only',
        first_discovery='Unchanged349 has only end-of-seed counters; first event recovered separately by an observational clock probe in Stage4, never inferred from final counters',
        scaling='60s native matched-budget349 N7 validation and N9 development receipts plus425 B1; B2 separate; interval/right censoring retained; descriptive fits, not population laws',
        checkpoint=c.clock('stage1_protocol_before_generation'))
    c.save('PROTOCOL.json',protocol)
    c.save('FREEZE.json',dict(protocol_sha256=c.digest(c.ROOT/'PROTOCOL.json'),historical_freeze_sha256=c.digest(c.FROZEN/'V4_FREEZE.json'),adapter_pins={x:c.digest(c.ROOT/x) for x in ['common425.py','worker425.py','experiment425.py','campaign425.py']},historical_pins=read('SOURCE_MANIFEST.json'),checkpoint=c.clock('stage1_frozen')))

def result_summary(tag,stem,is_null=False):
    result=read(f'generated/solver/{stem}.output.json')
    command=read(f'generated/solver/{stem}.process.json')['command']
    case_seed=int(command[command.index('--seed')+1])
    rows=[]
    for rep in range(4):
        s=f'{stem}_r{rep}'
        p=c.ROOT/f'generated/solver/{s}.output.json'
        if not p.exists():continue
        r=json.loads(p.read_text())
        assert result['replicate_seals'][s]==c.digest(p)
        rows.append(dict(stem=s,native_seed=case_seed*10+rep,classes=len(r['classes']),stats=r['stats'],seconds=r['seconds'],output_sha256=c.digest(p)))
    out=dict(tag=tag,stem=stem,is_null=is_null,complete_seed_runs=len(rows),pipeline_completed=not result.get('return_status','').endswith('TIMEOUT'),
        classes=len(result['classes']),any_complete_class=any(r['classes']>0 for r in rows),accepted=result['accepted'],seconds=result['seconds'],
        output_sha256=c.digest(c.ROOT/f'generated/solver/{stem}.output.json'),seeds=rows)
    if not is_null:
        out.update(grade(tag,result,stem))
        reps=[read(f"generated/solver/{r['stem']}.output.json") for r in rows]
        diag=analyze(tag,reps) if reps else dict(classification='DISCOVERY',planted_class_discovered=False)
        out.update(diagnostic=diag,miss_cause=None if out['success'] else diag['classification'])
        answer=read(f'generated/evaluator/packet{tag}.answer.json')
        truth=c.canon(x for b in answer['plaintext'] for x in b)
        for row,r in zip(rows,reps):
            row['planted_class_discovered']=any(tuple(v['plaintext'])==truth for v in r['classes'])
    return out

def pilot():
    start=time.monotonic();c.clock('stage1_pilot_before');assert_pins()
    protocol=read('PROTOCOL.json')
    for tag in [425100000,425100001]:plant(11,tag)
    pp=read('generated/solver/packet425100000.input.json')
    c.save('generated/solver/packet425100002.input.json',null_packet(pp,425100002))
    seal('PILOT_INPUT_SEAL',[c.ROOT/f'generated/solver/packet{t}.input.json' for t in protocol['pilot_tags']])
    for arm in ['B1','B2']:
        cap,whole=(60,240) if arm=='B1' else (120,480)
        for tag,seed in zip(protocol['pilot_tags'],protocol['pilot_solver_seeds'][arm]):
            assert time.monotonic()-start+whole<2700,'Stage1 time cap'
            run_case(tag,f'pilot{arm}_{tag}',seed,cap,whole)
            c.clock(f'pilot_{arm}_{tag}_checkpoint')
    seal('PILOT_OUTPUT_SEAL',[c.ROOT/f'generated/solver/pilot{a}_{t}.output.json' for a in ['B1','B2'] for t in protocol['pilot_tags']])
    rows=[dict(arm=arm,**result_summary(tag,f'pilot{arm}_{tag}',tag==425100002)) for arm in ['B1','B2'] for tag in protocol['pilot_tags']]
    power=any(r['any_complete_class'] for r in rows if not r['is_null'])
    c.save('PILOT.json',dict(status='POWER_PASS' if power else 'POWER_FAIL',rows=rows,stage_seconds=time.monotonic()-start,checkpoint=c.clock('stage1_pilot_checkpoint')))
    b1=any(r['any_complete_class'] for r in rows if r['arm']=='B1' and not r['is_null'])
    b2=any(r['any_complete_class'] for r in rows if r['arm']=='B2' and not r['is_null'])
    remaining=c.clock('budget_choice_before_stage2')['remaining_seconds']
    forecast=16*480
    allow=2*forecast<=remaining-1800
    chosen='B2' if not b1 and b2 and allow else 'B1'
    choice=dict(chosen=chosen,primary_finds_class=b1,B2_finds_class=b2,B2_doubled_forecast=2*forecast,remaining_minus_reserve=remaining-1800,B2_allowed=allow,power_pass=power,checkpoint=c.clock('budget_choice_frozen'))
    c.save('BUDGET_CHOICE.json',choice)
    c.save('BUDGET_CHOICE_SEAL.json',dict(sha256=c.digest(c.ROOT/'BUDGET_CHOICE.json')))
    return power,chosen

def cohort(name,tags,seeds,arm):
    c.clock(name+'_before');assert_pins()
    assert c.digest(c.ROOT/'BUDGET_CHOICE.json')==read('BUDGET_CHOICE_SEAL.json')['sha256']
    c.save(name+'_FREEZE.json',dict(tags=tags,seeds=seeds,arm=arm,protocol_sha256=c.digest(c.ROOT/'PROTOCOL.json'),choice_sha256=c.digest(c.ROOT/'BUDGET_CHOICE.json'),checkpoint=c.clock(name+'_frozen_before_generation')))
    if name=='DEVELOPMENT':
        for tag in tags:plant(11,tag)
    else:
        for tag in tags[:4]:plant(11,tag)
        for parent,tag in zip(tags[:4],tags[4:]):
            c.save(f'generated/solver/packet{tag}.input.json',null_packet(read(f'generated/solver/packet{parent}.input.json'),tag))
    seal(name+'_INPUT_SEAL',[c.ROOT/f'generated/solver/packet{t}.input.json' for t in tags])
    cap,whole=(60,240) if arm=='B1' else (120,480)
    start=time.monotonic()
    for tag,seed in zip(tags,seeds):
        assert c.clock(name+f'_{tag}_forecast')['remaining_seconds']>whole+4200,'total cap reserve for scaling/closeout'
        run_case(tag,f'{name.lower()}{tag}',seed,cap,whole)
    seal(name+'_OUTPUT_SEAL',[c.ROOT/f'generated/solver/{name.lower()}{t}.output.json' for t in tags])
    rows=[result_summary(tag,f'{name.lower()}{tag}',name=='RUNG' and i>=4) for i,tag in enumerate(tags)]
    if name=='DEVELOPMENT':
        k=sum(r['success'] for r in rows);good=k>=7
        result=dict(status='PASS' if good else 'FAIL',successes=k,of=8,rows=rows,miss_counts={s:sum(r['miss_cause']==s for r in rows) for s in ['DISCOVERY','INFORMATION','NOISE','STABLE-INFORMATION','UNRESOLVED']})
    else:
        k=sum(r['success'] for r in rows[:4]);nk=sum(r['accepted'] for r in rows[4:]);complete=sum(r['pipeline_completed'] for r in rows[4:]);good=k>=3 and nk==0 and complete==4
        result=dict(status='PASS' if good else 'FAIL',plants=k,of_plants=4,nulls_accepted=nk,of_nulls=4,null_pipelines_completed=complete,rows=rows)
    result.update(stage_seconds=time.monotonic()-start,checkpoint=c.clock(name+'_checkpoint'));c.save(name+'.json',result)
    return good

def main():
    freeze();power,arm=pilot()
    if power:
        good=cohort('DEVELOPMENT',list(range(425200000,425200008)),list(range(425210000,425210008)),arm)
    else:
        c.save('DEVELOPMENT.json',dict(status='NOT RUN',successes=None,of=8,blocker='Frozen pilot power gate: neither plant found any complete class in either budget; no development packets generated',checkpoint=c.clock('development_power_stop')))
        good=False
    if good:cohort('RUNG',list(range(425300000,425300008)),list(range(425310000,425310008)),arm)
    else:c.save('RUNG.json',dict(status='NOT RUN',plants=None,of_plants=4,nulls_accepted=None,of_nulls=4,blocker='Development not passed; no rung packets generated',checkpoint=c.clock('rung_gate_stop')))

if __name__=='__main__':main()
