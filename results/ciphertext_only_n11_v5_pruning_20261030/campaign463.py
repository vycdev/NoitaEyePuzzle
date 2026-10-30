"""Frozen paired pilot and development; fresh rung is strictly gated."""
import json,math,os,signal,subprocess,sys,time
from fractions import Fraction as Q
import common463 as c
c.install();c.history()
from solver463 import search
from experiment349 import seal,plant
from verify349 import grade

def read(name):return json.loads((c.ROOT/name).read_text())

def assert_pins():
    for path,expected in read('FREEZE.json')['pins'].items():assert c.digest(c.ROOT/path)==expected,path

def freeze():
    assert read('REGRESSION.json')['status']==read('TINY_CONTROLS.json')['status']==read('PREPARATION.json')['status']=='PASS'
    overhead=read('PREPARATION.json')['measured_overhead_per_seed']
    protocol=dict(step=463,synthetic_only=True,owner_gate_credit=0,native_seconds=60,min_seeds=2,max_seeds=4,bootstrap_stop=.8,
        measured_overhead_per_seed=overhead,pilot_seeds=1,pilot_whole_cap=math.ceil(1.25*(60+overhead)),whole_cap=math.ceil(1.25*(4*60+4*overhead)),
        cap_formula='ceil(1.25 * (number_of_seeds * native_seconds + number_of_seeds * measured_cold_overhead)); main uses max4, pilot1',
        overhead='Cold complete47495-row v425 development425200000 catalogue: exact support filtering, independent physical replay, unchanged Fraction source probability and ball selection. Pooling reserve is covered by25% margin.',
        pilot_schedule=[dict(tag=425200002,version='v4',seed=463010002),dict(tag=425200002,version='v5',seed=463010002),dict(tag=425200006,version='v5',seed=463010006),dict(tag=425200006,version='v4',seed=463010006)],
        power='v5 discovers planted class in>=1/2 packets OR v5 pooled unique positive classes/native second is>=10 times v4; zero/zero is no gain',
        development_tags=list(range(425200000,425200008)),development_solver_seed_base=463020000,
        development_pass='v5>=7/8 at98%, exact legal physical replay, two-witness residual-equivalence certificate; all exposed packets remain development only',
        fresh_seeds=list(range(463100000,463100006)),fresh_null_parents=[463100000,463100001],
        fresh_pass='>=3/4 plants at98%, exact legal physical replay and certified residuals;0/2 nulls with positive selected ball; all null pipelines complete',
        stopping='Frozen349 min2/max4 whole-seed bootstrap win probability>=.8; exact Fraction positive-source legal ball selection and global alignment unchanged',
        postprocessing='Both arms apply the same proved exact Boolean support test to completed native rows before expensive Fraction source scoring. v4 native catalogue and physical search remain unchanged. Zero rows have no contribution and are omitted from pooling distance matrices.',
        null='Unchanged425/270 first7 preserved, uniform tail excluding predecessor, no redraw',
        verdict_order=['FAILED_CONTROL','NULL_REACHES','NO_DISCOVERY_GAIN','DEV_FAIL','RUNG_FAIL','RUNG_PASS'],
        checkpoint=c.clock('stage3_frozen_before_pilot'))
    c.save('PROTOCOL.json',protocol)
    paths=['search463.cpp','support463.hpp','filter463.cpp','solver463.py','common463.py','campaign463.py','PROTOCOL.json','generated/search_v4','generated/search_v5','generated/filter463']
    c.save('FREEZE.json',dict(pins={p:c.digest(c.ROOT/p) for p in paths},historical_source_manifest_sha256=c.digest(c.ROOT/'SOURCE_MANIFEST.json'),checkpoint=c.clock('stage3_freeze_seal')))

def case(tag,stem,version,seed,whole):
    assert_pins();before=time.monotonic();c.clock(stem+'_before')
    cmd=[sys.executable,'-B',str(c.ROOT/'solver463.py'),str(tag),stem,version,'--cap','60','--seed',str(seed)]
    child=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    try:
        stdout,stderr=child.communicate(timeout=whole)
        if child.returncode:raise RuntimeError(stderr)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid,signal.SIGTERM);stdout,stderr=child.communicate(timeout=5)
        c.save(f'generated/solver/{stem}.output.json',dict(tag=tag,classes=[],selected_text=None,selected_key=None,accepted=False,exact_reencryption=False,stats={},seconds=time.monotonic()-before,return_status='WHOLE_PIPELINE_TIME_CAP'))
    c.save(f'generated/solver/{stem}.process.json',dict(command=cmd,whole_cap=whole,elapsed=time.monotonic()-before,returncode=child.returncode,stdout=stdout,stderr=stderr))
    c.clock(stem+'_checkpoint')
    return read(f'generated/solver/{stem}.output.json')

def pilot():
    before=c.clock('stage3_pilot_before');p=read('PROTOCOL.json');rows=[]
    # Native pilot is a single independent seed per arm; its fixed whole-pipeline
    # cap includes postprocessing. It does not apply the multi-seed dev stop.
    for row in p['pilot_schedule']:
        assert_pins();stem=f"pilot_{row['version']}_{row['tag']}"
        packet=read(f"generated/solver/packet{row['tag']}.input.json")
        start=time.monotonic();result=search(packet,stem,row['version'],60,row['seed'])
        assert time.monotonic()-start<=p['pilot_whole_cap'],'pilot whole cap'
        stats=result['stats'];rows.append(dict(**row,stem=stem,stats=stats,classes=len(result['classes']),positive_classes=sum(Q(r['source'])>0 for r in result['classes']),seconds=time.monotonic()-start,output_sha256=c.digest(c.ROOT/f'generated/solver/{stem}.output.json')))
        c.save('PILOT_PROGRESS.json',dict(rows=rows,checkpoint=c.clock(stem+'_checkpoint')))
        print(json.dumps(rows[-1]),flush=True)
    seal('PILOT_OUTPUT_SEAL',[c.ROOT/f"generated/solver/{r['stem']}.output.json" for r in rows])
    for row in rows:
        answer=read(f"generated/evaluator/packet{row['tag']}.answer.json")
        truth=c.canon(x for b in answer['plaintext'] for x in b)
        result=read(f"generated/solver/{row['stem']}.output.json")
        row['planted_class_discovered']=any(tuple(r['plaintext'])==truth for r in result['classes'])
        row.update(grade(row['tag'],result,row['stem']))
        row['positive_fraction']=row['positive_classes']/row['classes'] if row['classes'] else None
    rates={v:sum(r['positive_classes'] for r in rows if r['version']==v)/sum(r['stats']['seconds'] for r in rows if r['version']==v) for v in ('v4','v5')}
    discoveries={v:sum(r['planted_class_discovered'] for r in rows if r['version']==v) for v in ('v4','v5')}
    ratio=rates['v5']/rates['v4'] if rates['v4'] else None
    power=discoveries['v5']>=1 or (rates['v5']>0 and (rates['v4']==0 or ratio>=10))
    end=c.clock('stage3_pilot_checkpoint');assert end['awake_seconds']-before['awake_seconds']<=2100
    c.save('PILOT.json',dict(status='POWER_PASS' if power else 'NO_DISCOVERY_GAIN',rows=rows,discoveries=discoveries,positive_classes_per_native_second=rates,rate_ratio=ratio,stage_seconds=end['awake_seconds']-before['awake_seconds']))
    return power

def summary(tag,stem,is_null=False):
    result=read(f'generated/solver/{stem}.output.json');rows=[];answer=None
    if not is_null:answer=read(f'generated/evaluator/packet{tag}.answer.json')
    truth=c.canon(x for b in answer['plaintext'] for x in b) if answer else None
    reps=[]
    for rep in range(4):
        ss=f'{stem}_r{rep}';path=c.ROOT/f'generated/solver/{ss}.output.json'
        if not path.exists():continue
        rr=read(str(path.relative_to(c.ROOT)));reps.append(rr)
        rows.append(dict(rep=rep,classes=len(rr['classes']),positive_classes=sum(Q(v['source'])>0 for v in rr['classes']),planted_class_discovered=any(tuple(v['plaintext'])==truth for v in rr['classes']) if truth else None,stats=rr['stats']))
    out=dict(tag=tag,stem=stem,accepted=result['accepted'],pipeline_completed='return_status' not in result,seeds=rows,seconds=result['seconds'])
    if not is_null:
        out.update(grade(tag,result,stem))
        if not out['success']:
            if not any(r['planted_class_discovered'] for r in rows):out['miss']='DISCOVERY'
            else:
                from analyze349 import analyze
                projected=[{**r,'classes':[v for v in r['classes'] if Q(v['weight'])]} for r in reps]
                out['diagnostic']=analyze(tag,projected);out['miss']=out['diagnostic']['classification']
        else:out['miss']=None
    return out

def development():
    before=c.clock('stage4_before');p=read('PROTOCOL.json');jobs=[]
    for i,tag in enumerate(p['development_tags']):
        for version in (('v4','v5') if i%2==0 else ('v5','v4')):
            if c.clock('stage4_next_forecast')['awake_seconds']-before['awake_seconds']+p['whole_cap']>3600:
                c.save('DEVELOPMENT.json',dict(status='INCOMPLETE_TIME_LIMIT',completed=jobs,blocker='Stage4 explicit60-minute cap before next whole-pipeline run',checkpoint=c.clock('stage4_time_stop')))
                return False
            stem=f'dev_{version}_{tag}';case(tag,stem,version,463020000+i,p['whole_cap']);jobs.append(dict(tag=tag,version=version,stem=stem))
            c.save('DEVELOPMENT_PROGRESS.json',dict(jobs=jobs,checkpoint=c.clock('stage4_job_checkpoint')))
    seal('DEVELOPMENT_OUTPUT_SEAL',[c.ROOT/f"generated/solver/{r['stem']}.output.json" for r in jobs])
    rows=[dict(version=r['version'],**summary(r['tag'],r['stem'])) for r in jobs]
    k={v:sum(r['success'] for r in rows if r['version']==v) for v in ('v4','v5')}
    c.save('DEVELOPMENT.json',dict(status='PASS' if k['v5']>=7 else 'DEV_FAIL',successes=k,of=8,rows=rows,checkpoint=c.clock('stage4_checkpoint')))
    return k['v5']>=7

def rung():
    from campaign349 import null_packet
    before=c.clock('stage5_before');p=read('PROTOCOL.json');tags=p['fresh_seeds']
    c.save('RUNG_FREEZE.json',dict(protocol_sha256=c.digest(c.ROOT/'PROTOCOL.json'),code_freeze_sha256=c.digest(c.ROOT/'FREEZE.json'),tags=tags,checkpoint=c.clock('fresh_frozen_before_generation')))
    for tag in tags[:4]:plant(11,tag)
    for parent,tag in zip(p['fresh_null_parents'],tags[4:]):c.save(f'generated/solver/packet{tag}.input.json',null_packet(read(f'generated/solver/packet{parent}.input.json'),tag))
    seal('RUNG_INPUT_SEAL',[c.ROOT/f'generated/solver/packet{t}.input.json' for t in tags])
    for i,tag in enumerate(tags):
        assert c.clock('rung_forecast')['awake_seconds']-before['awake_seconds']+p['whole_cap']<=3000,'Stage5 time cap'
        case(tag,f'rung_{tag}','v5',463110000+i,p['whole_cap'])
    seal('RUNG_OUTPUT_SEAL',[c.ROOT/f'generated/solver/rung_{t}.output.json' for t in tags])
    rows=[summary(t,f'rung_{t}',i>=4) for i,t in enumerate(tags)]
    k=sum(r['success'] for r in rows[:4]);nulls=sum(r['accepted'] for r in rows[4:]);complete=sum(r['pipeline_completed'] for r in rows[4:])
    verdict='NULL_REACHES' if nulls else ('RUNG_PASS' if k>=3 and complete==2 else 'RUNG_FAIL')
    c.save('RUNG.json',dict(status=verdict,plants=k,of_plants=4,nulls_accepted=nulls,of_nulls=2,null_pipelines_complete=complete,rows=rows,checkpoint=c.clock('stage5_checkpoint')))

def main():
    try:os.nice(5)
    except PermissionError:pass
    freeze()
    if not pilot():
        c.save('DEVELOPMENT.json',dict(status='NOT RUN',of=8,successes=None,blocker='Binding pilot NO_DISCOVERY_GAIN'))
        c.save('RUNG.json',dict(status='NOT RUN',plants=None,nulls_accepted=None,blocker='Pilot power gate did not pass; no fresh packets generated'))
        return
    if development():rung()
    else:c.save('RUNG.json',dict(status='NOT RUN',plants=None,nulls_accepted=None,blocker='Development did not pass; no fresh packets generated'))

if __name__=='__main__':main()
