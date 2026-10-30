"""Frozen input-only pilot, then strictly gated development and fresh rung."""
import argparse
import json
import math
import os
import signal
import subprocess
import sys
import time
from fractions import Fraction as Q
import common476 as c
c.install(); c.history()
from encoder476 import Encoding, propose
from mass476 import fibre
from experiment349 import plant, seal
from solver_single349 import ball_center
from solver270 import physical, legal, aligned_distance


def read(path):
    return json.loads((c.ROOT/path).read_text())


def pins():
    for path, expected in read('FREEZE.json')['pins'].items():
        assert c.digest(c.ROOT/path) == expected, path


def prepare():
    before = c.clock('preparation_before')
    samples = []
    for tag in (425200002,425200006):
        t = time.monotonic()
        E = Encoding(read(f'generated/solver/packet{tag}.input.json'))
        E.model.export_to_file(str(c.ROOT/f'generated/solver/size{tag}.pbtxt'))
        assert not E.model.validate(), E.model.validate()
        groups = {}
        for v in E.model.proto.variables:
            name = v.name
            group = ('deck' if name.startswith('d') else 'transition_lookup' if name.startswith('u') else
                     'source' if name.startswith(('base','fork','edit','start','idx','obs','motif','child','exempt','at6','last')) else
                     'key' if name.startswith(('S','R','T','U','nodouble')) else 'plaintext_or_emit')
            groups[group] = groups.get(group,0)+1
        samples.append(dict(tag=tag,encoding_export_seconds=time.monotonic()-t,
            variables=len(E.model.proto.variables),constraints=len(E.model.proto.constraints),variable_groups=groups,
            bytes=(c.ROOT/f'generated/solver/size{tag}.pbtxt').stat().st_size))
    # Cold observable construction plus the largest actually measured tiny
    # replay/Fraction/fibre overhead. This is a measured allowance, not a claim
    # that N11 positive-catalogue postprocessing has the same cost.
    tiny = read('TINY_CONTROLS.json')
    tiny_overheads = [read(f'generated/solver/tiny{r["tag"]}.output.json')['overhead_seconds'] for r in tiny['rows']]
    measured = max(x['encoding_export_seconds'] for x in samples)+max(tiny_overheads)
    c.save('PREPARATION.json',dict(status='PASS',N11_encoding=samples,
        measured_overhead_per_seed=measured,measurement='max cold N11 encoding+export plus max observed full tiny replay/Fraction overhead; enforced cap handles larger unforecast overhead',
        checkpoint=c.clock('preparation_checkpoint')))


def freeze():
    for f in ('REGRESSION.json','BASE_DIAGNOSIS.json','TINY_CONTROLS.json','PREPARATION.json'):
        assert read(f)['status'] == 'PASS'
    overhead = read('PREPARATION.json')['measured_overhead_per_seed']
    protocol = dict(step=476,synthetic_only=True,native_seconds_per_seed=60,pilot_seeds=1,
        pilot_whole_cap=math.ceil(1.25*(60+overhead)),development_seeds=4,
        fibre_native_budget_per_packet=60,
        whole_cap=math.ceil(1.25*(5*60+5*overhead)),
        cap_formula='ceil(1.25*(seeds*60+seeds*measured_overhead)); pilot1 seed; dev/rung4 discovery seeds plus1 exact-fibre integration allocation',
        overhead_qualification='Measured construction/replay allowance is not a guaranteed N11 scoring forecast; excess work triggers the fixed whole cap. Empty nulls require no fibre work and can finish all4 discovery seeds.',
        stopping='Discovery blocks canonical classes until INFEASIBLE or60 native seconds per seed; dev/rung at most4 independent seeds, stopping immediately at proven catalogue completion. All outputs pool by canonical key. Then exact key-fibre integration shares60 native seconds across every discovered class. No selected ball unless all discovered fibres finish. No bootstrap/Monte Carlo mass estimate.',
        pilot_tags=[425200002,425200006],pilot_solver_seeds=[476000002,476000006],
        power='plant in>=1/2 OR complete catalogue in>=1/2 OR positive classes/native second >=56.7 (10x requested v5 baseline5.67)',
        development_tags=list(range(425200000,425200008)),development_solver_seed_base=476010000,
        development_pass='>=7/8 with98% aligned accuracy, exact legal re-encryption and two-witness residual certificate',
        fresh_seeds=list(range(476100000,476100006)),
        fresh_pass='>=3/4 plants at98% with exact legal re-encryption and certified residuals,0/2 nulls with a selected positive ball; null pipeline cap is failure, never complete rejection',
        null='frozen425 first7 preserved; remaining labels uniform excluding predecessor; no redraw',
        verdict_order=['FAILED_CONTROL','NULL_REACHES','NO_DISCOVERY_GAIN','DEV_FAIL','RUNG_FAIL','RUNG_PASS'],
        exact_posterior='Both canonical class enumeration and every exact key-fibre integration must complete to call the posterior full. Otherwise selection is explicitly over a discovered subset, if all its fibres completed.',
        stage_caps_seconds=[1800,3600,1800,2400,3600,2700],
        checkpoint=c.clock('stage3_frozen_before_pilot'))
    c.save('PROTOCOL.json',protocol)
    paths=['common476.py','encoder476.py','mass476.py','campaign476.py','PROTOCOL.json','DESIGN.md']
    c.save('FREEZE.json',dict(pins={x:c.digest(c.ROOT/x) for x in paths},
        source_pins_sha256=c.digest(c.ROOT/'SOURCE_MANIFEST.json'),
        prior_v5_freeze_sha256=c.digest(c.REPO/'results/ciphertext_only_n11_v5_pruning_20261030/FREEZE.json'),
        checkpoint=c.clock('stage3_freeze_seal')))


def run_process(tag,stem,pilot):
    pins(); p=read('PROTOCOL.json'); start=time.monotonic()
    cmd=[sys.executable,'-B',str(c.ROOT/'campaign476.py'),'--worker',str(tag),stem]
    if pilot: cmd+=['--pilot']
    cap=p['pilot_whole_cap'] if pilot else p['whole_cap']
    child=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    try:
        stdout,stderr=child.communicate(timeout=cap)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid,signal.SIGTERM)
        stdout,stderr=child.communicate(timeout=5)
        c.save(f'generated/solver/{stem}.output.json',dict(tag=tag,classes=[],complete=False,
            selected_text=None,selected_key=None,accepted=False,seconds=time.monotonic()-start,
            stats=dict(solver_seconds=0),return_status='WHOLE_PIPELINE_CAP'))
    c.save(f'generated/solver/{stem}.process.json',dict(command=cmd,whole_cap=cap,
        seconds=time.monotonic()-start,returncode=child.returncode,stdout=stdout,stderr=stderr))
    if child.returncode and 'return_status' not in read(f'generated/solver/{stem}.output.json'):
        raise RuntimeError(stderr)
    c.clock(stem+'_checkpoint')
    return read(f'generated/solver/{stem}.output.json')


def worker(tag,stem,pilot):
    pins(); p=read('PROTOCOL.json'); start=time.monotonic()
    packet=read(f'generated/solver/packet{tag}.input.json')
    if pilot:
        index=p['pilot_tags'].index(tag)
        propose(packet,stem,60,p['pilot_solver_seeds'][index])
        return
    rows={}; seeds=[]; complete=False
    for k in range(p['development_seeds']):
        seed=p['development_solver_seed_base']+10*(tag%1000000)+k
        r=propose(packet,f'{stem}_r{k}',60,seed)
        seeds.append({k:v for k,v in r.items() if k!='classes'})
        for row in r['classes']: rows.setdefault(tuple(row['plaintext']),row)
        if r['complete']:
            complete=True
            break
    remaining=p['fibre_native_budget_per_packet']; weights={}; fibres=[]; fibre_complete=True
    for flat,row in sorted(rows.items()):
        if remaining<=0:
            fibre_complete=False;break
        fm=fibre(packet,flat,remaining,476020000+tag%1000000)
        remaining-=fm['solver_seconds'];fibres.append(fm)
        if not fm['complete']:
            fibre_complete=False;break
        weights[flat]=Q(fm['mass'])*Q(row['source'])
        row['class_mass']=fm['mass'];row['weight']=str(weights[flat])
    selected=None;key=None;text=None
    if weights and fibre_complete:
        selected=ball_center(weights,packet['params']['a'],sum(packet['params']['lengths'])//50)
        key=rows[selected]['key'];text=c.history().split(selected,packet['params']['lengths'])
        assert legal(key) and physical(key,text)==packet['ciphertext']
    out=dict(tag=tag,classes=list(rows.values()),seeds=seeds,complete=complete,
        fibres=fibres,fibres_complete=fibre_complete,posterior_complete=complete and fibre_complete,
        selected_text=text,selected_key=key,accepted=selected is not None,
        exact_reencryption=selected is not None,seconds=time.monotonic()-start)
    c.save(f'generated/solver/{stem}.output.json',out)


def grade(tag,result,stem):
    answer=read(f'generated/evaluator/packet{tag}.answer.json')
    packet=read(f'generated/solver/packet{tag}.input.json')
    truth=c.canon(x for row in answer['plaintext'] for x in row)
    found=any(tuple(r['plaintext'])==truth for r in result['classes'])
    selected=result.get('selected_text');d=None;cert=False
    if selected is not None:
        flat=tuple(x for row in selected for x in row)
        d=aligned_distance(flat,truth,packet['params']['a'])
        assert physical(answer['key'],answer['plaintext'])==packet['ciphertext']
        assert physical(result['selected_key'],selected)==packet['ciphertext']
        c.save(f'generated/evaluator/{stem}.certificate.json',dict(selected_text=selected,
            selected_key=result['selected_key'],planted_text=answer['plaintext'],planted_key=answer['key'],
            ciphertext=packet['ciphertext'],legal_both=True,exact_reencryption_both=True,
            residuals='Both complete texts encrypt to exactly the same ciphertext under legal model keys; global alignment only for accuracy.'))
        cert=True
    L=len(truth)
    success=d is not None and d*50<=L and cert
    return dict(tag=tag,planted_class_discovered=found,catalogue_complete=result['complete'],
        selected_distance=d,accuracy=1-d/L if d is not None else None,
        exact_reencryption=selected is not None,residual_certificate=cert,success=success,
        miss=None if success else ('DISCOVERY' if not found else 'WEIGHT_OR_SELECTION'))


def pilot():
    before=c.clock('stage3_pilot_before');p=read('PROTOCOL.json'); jobs=[]
    for tag in p['pilot_tags']:
        c.clock(f'pilot{tag}_before')
        stem=f'pilot{tag}';r=run_process(tag,stem,True)
        jobs.append(dict(tag=tag,stem=stem,classes=len(r['classes']),complete=r['complete'],
            stats=r['stats'],variables=r.get('variables'),constraints=r.get('constraints'),
            seconds=r['seconds'],pipeline_complete='return_status' not in r))
        c.save('PILOT_PROGRESS.json',dict(rows=jobs))
    seal('PILOT_OUTPUT_SEAL',[c.ROOT/f'generated/solver/{j["stem"]}.output.json' for j in jobs])
    for row in jobs:
        row.update(grade(row['tag'],read(f'generated/solver/{row["stem"]}.output.json'),row['stem']))
    seconds=sum(x['stats']['solver_seconds'] for x in jobs)
    rate=sum(x['classes'] for x in jobs)/seconds if seconds else 0
    discoveries=sum(x['planted_class_discovered'] for x in jobs)
    completion=sum(x['complete'] for x in jobs)
    power=discoveries>=1 or completion>=1 or rate>=56.7
    c.save('PILOT.json',dict(status='POWER_PASS' if power else 'NO_DISCOVERY_GAIN',
        discoveries=discoveries,of=2,complete_catalogues=completion,
        positive_classes_per_native_second=rate,v5_baseline=5.67,rows=jobs,
        checkpoint=c.clock('stage3_checkpoint')))
    assert c.clock('stage3_cap_check')['awake_seconds']-before['awake_seconds']<=2400
    return power


def cohort(fresh=False):
    before=c.clock('stage5_before' if fresh else 'stage4_before')
    p=read('PROTOCOL.json');tags=p['fresh_seeds'] if fresh else p['development_tags']
    if fresh:
        from campaign349 import null_packet
        c.save('RUNG_FREEZE.json',dict(freeze_sha256=c.digest(c.ROOT/'FREEZE.json'),tags=tags,
            checkpoint=c.clock('fresh_before_generation')))
        for tag in tags[:4]:plant(11,tag)
        for parent,tag in zip(tags[:2],tags[4:]):
            c.save(f'generated/solver/packet{tag}.input.json',null_packet(read(f'generated/solver/packet{parent}.input.json'),tag))
        seal('RUNG_INPUT_SEAL',[c.ROOT/f'generated/solver/packet{t}.input.json' for t in tags])
    jobs=[]
    for tag in tags:
        if c.clock('cohort_forecast')['awake_seconds']-before['awake_seconds']+p['whole_cap']>(2700 if fresh else 3600):
            c.save('RUNG.json' if fresh else 'DEVELOPMENT.json',dict(status='INCOMPLETE_TIME_LIMIT',completed=jobs,
                blocker='Explicit stage cap cannot fit another frozen whole-pipeline allowance'))
            return False
        stem=('rung' if fresh else 'dev')+str(tag)
        r=run_process(tag,stem,False);jobs.append(dict(tag=tag,stem=stem))
    seal('RUNG_OUTPUT_SEAL' if fresh else 'DEVELOPMENT_OUTPUT_SEAL',
        [c.ROOT/f'generated/solver/{j["stem"]}.output.json' for j in jobs])
    rows=[]
    for i,j in enumerate(jobs):
        r=read(f'generated/solver/{j["stem"]}.output.json')
        if fresh and i>=4:
            rows.append(dict(tag=j['tag'],null=True,accepted=r['accepted'],pipeline_complete='return_status' not in r))
        else:rows.append(grade(j['tag'],r,j['stem']))
    success=sum(x.get('success',False) for x in rows)
    nulls=sum(x.get('null',False) and x['accepted'] for x in rows)
    if fresh:
        status='NULL_REACHES' if nulls else ('RUNG_PASS' if success>=3 and all(x.get('pipeline_complete',True) for x in rows) else 'RUNG_FAIL')
    else:status='PASS' if success>=7 else 'DEV_FAIL'
    c.save('RUNG.json' if fresh else 'DEVELOPMENT.json',dict(status=status,successes=success,
        nulls_accepted=nulls,of=4 if fresh else 8,rows=rows,checkpoint=c.clock('cohort_checkpoint')))
    return status in ('PASS','RUNG_PASS')


def main():
    try:os.nice(5)
    except PermissionError:pass
    ap=argparse.ArgumentParser();ap.add_argument('--worker',nargs=2);ap.add_argument('--pilot',action='store_true');args=ap.parse_args()
    if args.worker:
        worker(int(args.worker[0]),args.worker[1],args.pilot);return
    prepare();freeze()
    if not pilot():
        c.save('DEVELOPMENT.json',dict(status='NOT RUN',successes=None,of=8,blocker='Binding NO_DISCOVERY_GAIN pilot stop'))
        c.save('RUNG.json',dict(status='NOT RUN',successes=None,of=4,nulls=None,blocker='Power gate not passed; no fresh generation'))
    elif cohort():
        cohort(True)
    else:
        c.save('RUNG.json',dict(status='NOT RUN',successes=None,of=4,nulls=None,blocker='Development did not PASS; no fresh generation'))

if __name__=='__main__':main()
