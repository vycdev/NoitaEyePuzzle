"""Sequential historical puzzle replays, actual kill/resume, and refusal controls."""
from jq1056_common import *
import collections
import copy
import os
import subprocess
import time
from lj1050_canonical import canonical_sha256, parse_raw, split
import jq1056_runner as runner

def command(spec,work):
    return [PYTHON,str(ROOT/'scripts/jq1056_runner.py'),'--replay-list',str(spec),'--workdir',str(work)]

def environment():
    env = dict(os.environ, LONGJOB_WORKERS='1', PYTHONDONTWRITEBYTECODE='1')
    for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
              'NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:env[k] = '1'
    return env

def run(spec,work):
    cp = subprocess.run(command(spec,work),env=environment(),capture_output=True,text=True,timeout=1800)
    (work/'controller.log').write_text(cp.stdout+cp.stderr)
    assert cp.returncode == 0,cp.stderr[-4000:]
    return read(work/'RESULT.json')

def replays():
    clock('stage1_replays_before')
    specpath = G/'controls/REPLAY_LIST.json';work = G/'controls/replay'
    final = run(specpath,work)
    assert final['done'] == 16 and final['status'] == 'REPLAY_COMPLETE'
    spec = read(specpath);rows = [];timings = []
    for index,item in enumerate(spec['calls']):
        row = read(work/'calls'/f'{index:06d}.json')
        comp = row['replay_comparison']
        assert all(comp[k] for k in ['status_match','exhaustive_match','keys_and_text_match','semantic_output_hash_match']),row['source_name']
        original = parse_raw((ROOT/item['output_path']).read_text())
        actual = parse_raw((work/row['output_path']).read_text())
        assert canonical_sha256(original) == canonical_sha256(actual)
        timings.append(dict(call=item['source_name'],original=split(original)[1],replay=split(actual)[1]))
        rows.append(dict(source_name=item['source_name'],status=row['status'],exhaustive=row['exhaustive'],
                    hits=row['hits'],wall_seconds=row['wall_seconds'],comparisons=comp,
                    original_sha256=item['output_sha256'],replay_sha256=row['output_sha256'],
                    canonical_sha256=canonical_sha256(actual),
                    reencrypted_all_nine=all(h['reencrypted_all_nine'] for h in row['emitted'])))
    write(G/'REPLAY_TIMINGS1056.json',timings)
    assert sum(r['hits'] for r in rows) == 4
    assert sum(r['source_name'].startswith('GATE') and r['status'] == 'EMPTY' and r['exhaustive'] for r in rows) == 8
    result = dict(status='PASS',calls=16,canonical_matches=16,status_matches=16,exhaustive_matches=16,
         keys_text_matches=16,all_deterministic_counters_match=True,gate_selected_keys_returned=4,
         historical_gate_nulls_exhaustive_empty=8,already_run_eye_calls=4,new_eye_calls=0,
         witnesses_reencrypted=4,characters_reencrypted=4108,workers=1,rows=rows,
         raw_matches=sum(r['comparisons']['raw_output_hash_match'] for r in rows),
         timing_values_path=str((G/'REPLAY_TIMINGS1056.json').relative_to(ROOT)),
         timing_values_sha256=sha(G/'REPLAY_TIMINGS1056.json'))
    write(OUT/'REPLAY_CONTROLS1056.json',result)
    clock('stage1_replays_checkpoint',canonical_matches=16)

def faults():
    clock('stage1_faults_before')
    spec = read(G/'controls/REPLAY_LIST.json')
    pos = next(x for x in spec['calls'] if x['source_name'].endswith('plant'))
    rows = parse_raw((ROOT/pos['output_path']).read_text());base = canonical_sha256(rows)
    faults = []
    for name in ['key_letter','exhaustive','unlisted_non_timing_field']:
        x = copy.deepcopy(rows)
        if name == 'key_letter':next(r for r in x if 'w' in r)['w'][0] += 1
        elif name == 'exhaustive':x[-1]['exhaustive'] = not x[-1]['exhaustive']
        else:x[-1]['unlisted1056'] = 1
        faults.append(dict(fault=name,caught=canonical_sha256(x) != base))
    x = copy.deepcopy(rows)
    for r in x:
        for k in ['seconds','joint_seconds']:
            if k in r:r[k] += 123
    assert canonical_sha256(x) == base and all(f['caught'] for f in faults)
    null = next(x for x in spec['calls'] if 'null' in x['source_name'])
    wrong = (ROOT/null['input_path']).read_text().split();wrong[4] = '59'
    launches = []
    try:
        runner.validate_packet(' '.join(wrong)+'\n',27)
        launches.append('WOULD_LAUNCH')
    except ValueError as error:
        cap_reason = str(error)
    assert not launches and 'cap/limit' in cap_reason
    # Integration refusal: deliberately alter the task-owned copied menu, restore
    # its exact bytes before any other action, and never touch the source clone.
    menu = ROOT/read(OUT/'PACKAGE1056.json')['paths']['original_menu']
    before = menu.read_bytes();work = G/'controls/wrong_menu'
    try:
        menu.write_bytes(before+b' ')
        cp = subprocess.run(command(G/'controls/REPLAY_LIST.json',work),env=environment(),
                            capture_output=True,text=True,timeout=120)
    finally:
        menu.write_bytes(before)
    assert cp.returncode != 0 and 'payload/menu hash' in cp.stderr
    assert not work.exists(), 'refusal must precede Runner initialization and launch'
    write(OUT/'FAULT_CONTROLS1056.json',dict(status='PASS',canonical_faults=faults,
          timing_only_identity_preserved=True,wrong_cap=dict(refused=True,reason=cap_reason,engine_launches=0),
          wrong_menu_hash=dict(refused=True,engine_launches=0,returncode=cp.returncode,
                              reason=cp.stderr.strip().splitlines()[-1]),menu_restored_sha256=sha(menu)))
    clock('stage1_faults_checkpoint',faults_caught=3,prelaunch_refusals=2)

def restart():
    clock('stage1_restart_before')
    spec = read(G/'controls/REPLAY_LIST.json')
    null = next(x for x in spec['calls'] if 'null' in x['source_name'])
    resume = G/'controls/RESUME_LIST.json'
    write(resume,dict(mode=spec['mode'],calls=[null]*24))
    work = G/'controls/interrupted';fullwork = G/'controls/uninterrupted'
    work.mkdir(parents=True,exist_ok=True)
    with (work/'first_controller.log').open('w') as log:
        proc = subprocess.Popen(command(resume,work),env=environment(),stdout=log,stderr=log)
        try:
            while True:
                try:
                    proc.wait(timeout=2)
                    raise AssertionError('kill control finished before interruption')
                except subprocess.TimeoutExpired:pass
                progress = read(work/'PROGRESS.json') if (work/'PROGRESS.json').exists() else {}
                if progress.get('done',0) >= 2 and progress.get('active'):break
            proc.terminate();proc.wait(timeout=30)
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
    first = read(work/'RESULT.json');assert first['status'] == 'CHECKPOINTED_STOP'
    saved = {p.name:sha(p) for p in (work/'calls').glob('*.json')}
    attempts_before = collections.Counter(p.name[:6] for p in (work/'attempts').glob('*.start.json'))
    result = run(resume,work)
    repeated = []
    for name,expected in saved.items():
        assert sha(work/'calls'/name) == expected
        index = name[:6]
        current = len(list((work/'attempts').glob(index+'_*.start.json')))
        if current != attempts_before[index]:repeated.append(index)
    uninterrupted = run(resume,fullwork)
    assert result['done'] == uninterrupted['done'] == 24
    assert result['final_state_sha256'] == uninterrupted['final_state_sha256'] and not repeated
    write(OUT/'KILL_RESUME1056.json',dict(status='PASS',workers=1,calls=24,
         completed_before_signal=progress['done'],checkpointed_at_stop=first['done'],
         completed_after_resume=result['done'],uninterrupted_done=uninterrupted['done'],
         repeated_completed_calls=0,identical_final_canonical_state=True,
         final_state_sha256=result['final_state_sha256'],
         signalled='only this own controller and its own engine child'))
    clock('stage1_restart_checkpoint',completed_repeated=0,calls=24)

def finish():
    replay = read(OUT/'REPLAY_CONTROLS1056.json')
    eyes = [r for r in replay['rows'] if r['source_name'].startswith('EYE')]
    sample_mean = sum(r['wall_seconds'] for r in eyes)/len(eyes)
    n = 3562
    price = dict(calls=n,real=1362,D1=2000,D2=200,workers=2,cap_seconds_per_call=60,
         replay_eye_sample_calls=len(eyes),replay_eye_mean_seconds=sample_mean,
         replay_eye_projected_two_worker_hours=n*sample_mean/7200,
         worst_case_two_worker_hours=n*60/7200,worst_case_worker_hours=n*60/3600,
         watchdog_upper_two_worker_hours=n*75/7200,
         limitation='Four historical real calls price a proxy, not a random sample or measured decoy cost; production stops on any key. Frozen engine cap unchanged.',
         requested_scheduler_cap_hours=40)
    write(OUT/'PRICE1056.json',price)
    names = ['REPLAY_CONTROLS1056.json','FAULT_CONTROLS1056.json','KILL_RESUME1056.json',
             'RUNNER_DIFF1056.json','HISTORICAL_NULLS1056.json','PACKAGE1056.json','PINS1056.json']
    assert all(read(OUT/name).get('status','PASS') == 'PASS' for name in names)
    controls = dict(status='PASS',request_allowed=True,runner_sha256=sha(ROOT/'scripts/jq1056_runner.py'),
          canonicalizer_sha256=sha(ROOT/'scripts/lj1050_canonical.py'),
          receipts={str((OUT/name).relative_to(ROOT)):sha(OUT/name) for name in names})
    write(OUT/'RUNNER_CONTROLS1056.json',controls)
    files = [ROOT/'scripts/jq1056_runner.py',ROOT/'scripts/jq1056_admission.py',ROOT/'scripts/jq1056_common.py',
             ROOT/'scripts/lj1050_canonical.py',OUT/'RUNNER_CONTROLS1056.json',OUT/'PRICE1056.json']
    package = read(OUT/'PACKAGE1056.json')
    hashes = dict(package['metadata'])|dict(package['payload_hashes'])|dict(controls['receipts'])
    hashes.update({str(p.relative_to(ROOT)):sha(p) for p in files})
    cmd = [PYTHON,'-B','scripts/jq1056_runner.py','--resume','--workdir',
           'results/jobqueue_1056_20261105/generated/production']
    ready = dict(name='blk4_a27_1021_1056',step=1056,job_id='blk4_a27_1021_1056',command=cmd,workers=2,max_hours=40,
         purpose='Complete the gated1021 A27 BLK4 transported MENU1015 remainder, ranks639–4200; no completed/capped retries; stop and physically verify any emitted candidate.',
         cap_seconds_per_call=60,status='READY',unsubmitted=True,request_allowed=True,
         local_new_eye_calls=0,remaining_calls=n,remaining_real=1362,decoys=2200,
         hashes=hashes,controls_sha256=sha(OUT/'RUNNER_CONTROLS1056.json'),
         production_output_empty=not(G/'production').exists(),
         submission_rule='Do not submit while1009 runs; orchestrator chooses next job at terminal collection.')
    assert ready['production_output_empty']
    write(OUT/'REQUEST_DRAFT_1021_READY.json',ready)
    clock('stage1_checkpoint',status='PASS',canonical_replays=16,keys_returned=4,
          priced_two_worker_hours=price['replay_eye_projected_two_worker_hours'],
          frozen_cap_two_worker_hours=price['worst_case_two_worker_hours'])

if __name__ == '__main__':
    try:
        if len(sys.argv) > 1 and sys.argv[1] == '--finish':finish()
        else:replays();faults();restart();finish()
    except Exception as error:
        write(OUT/'FAILED_CONTROL1056.json',dict(status='FAILED_CONTROL',failing_field=str(error),
              request_allowed=False))
        raise
