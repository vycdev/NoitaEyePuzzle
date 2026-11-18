"""Exercise a one-worker stop and resume in a scoped copy with a revealed dev packet."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from g38r1411_job import ROOT, awake, free_disk

OUT = ROOT / 'results/gate38ready_1411_20261118'
SEALS = Path('results/guard38_1404_20261118')
DEV_RECEIPT = Path('results/bankport3_1400_20261118/STAGE3_START.json')


def read(path):
    return json.loads(path.read_text())


def run_copy(scratch):
    free_disk()
    scratch.mkdir(parents=True, exist_ok=False)
    job = scratch / 'job-copy'
    env = dict(os.environ, LONGJOB_WORKERS='1', TMPDIR=str(scratch), TMP=str(scratch), TEMP=str(scratch))
    subprocess.run(['git', 'clone', '--shared', '--no-checkout', str(ROOT), str(job)],
                   check=True, timeout=30, env=env)
    (scratch / 'NoitaEyePuzzle-lane2').symlink_to(ROOT.parent / 'NoitaEyePuzzle-lane2')
    seal = read(ROOT / SEALS / 'SEALED_INPUTS.json')
    freeze = read(ROOT / seal['generation_freeze']['path'])
    dev = read(ROOT / DEV_RECEIPT)['input']
    files = [str(SEALS / 'SEALED_INPUTS.json'), str(DEV_RECEIPT), 'scripts/g38r1411_job.py',
             seal['generation_freeze']['path'], freeze['selection']['path'], freeze['thresholds']['path'],
             dev['path'], *(item['path'] for item in freeze['static_runtime']),
             *(row['packet']['path'] for row in seal['rows'])]
    for filename in files:
        target = job / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / filename, target)
    command = [sys.executable, '-B', 'scripts/g38r1411_job.py']
    before = subprocess.check_output([sys.executable, '-B', 'scripts/gd1404_job.py', 'preflight'],
                                     cwd=job, text=True, timeout=30, env=env).strip()
    audit = subprocess.check_output([*command, '--audit'], cwd=job, text=True,
                                    timeout=30, env=env).strip()
    smoke = job / 'generated/g38r1411/smoke/run'
    progress = smoke / 'PROGRESS.json'
    first_case = smoke / 'completed/dev0.json'
    launch_log = smoke / 'work/receipts/CHILDREN.jsonl'
    started = awake()
    deadline = started + 295
    with (scratch / 'first.log').open('w') as log:
        child = subprocess.Popen([*command, '--smoke'], cwd=job, env=env, stdout=log,
                                 stderr=subprocess.STDOUT)
        try:
            while awake() < deadline:
                if child.poll() is not None:
                    raise RuntimeError(f'First smoke run exited early, rc={child.returncode}')
                if first_case.exists() and progress.exists():
                    snapshot = read(progress)
                    running = snapshot['running'].get('dev1')
                    if running and launch_log.exists() and running['attempt'] in launch_log.read_text():
                        break
                time.sleep(.25)
            else:
                raise TimeoutError('No finished dev0 followed by an active dev1')
            first_bytes = first_case.read_bytes()
            child.terminate()
            interrupted = child.wait(timeout=15)
            if interrupted != 143 or read(progress)['status'] != 'interrupted':
                raise ValueError('First smoke worker did not checkpoint its interruption')
            at_kill = awake() - started
        finally:
            if child.poll() is None:
                child.terminate()
                child.wait(timeout=15)
    with (scratch / 'second.log').open('w') as log:
        subprocess.run([*command, '--smoke'], cwd=job, env=env, stdout=log, stderr=subprocess.STDOUT,
                       check=True, timeout=max(.1, deadline - awake()))
    final = read(smoke / 'RESULT.json')
    output = read(smoke / 'JOB_SEALED_OUTPUTS.json')
    logs = (scratch / 'second.log').read_text().splitlines()
    solved = [row['case'] for row in final['finished']]
    if (final['status'] != 'complete' or final['remaining'] or final['running'] or
            output['status'] != 'DEVELOPMENT' or solved != ['dev0', 'dev1'] or
            first_case.read_bytes() != first_bytes or 'skip finished dev0' not in logs or
            any(line.startswith('launch dev0 ') for line in logs) or
            running['attempt'] == output['cases'][1]['attempt'] or
            not all(row['endpoint_complete'] for row in output['cases'])):
        raise ValueError('Smoke resume did not preserve dev0 and restart dev1 from the top')
    return dict(status='PASS', freeze_preflight=before, scoped_copy_audit=audit,
                copied_file_count=len(files), development_input_sha256=dev['sha256'], workers=1,
                first_exit=interrupted, first_seconds=at_kill, total_smoke_awake_seconds=awake()-started,
                first_dev1_attempt=running['attempt'], resumed_dev1_attempt=output['cases'][1]['attempt'],
                preserved_dev0_sha256=hashlib.sha256(first_bytes).hexdigest(), resume_log=logs,
                finished=final['finished'])


if __name__ == '__main__':
    start = read(OUT / 'STAGE0.json')
    elapsed = awake() - start['awake_origin']
    if elapsed + 300 >= start['limit_awake_seconds']:
        raise TimeoutError('Step 1411 has less than five minutes of awake time remaining')
    work = ROOT / f'generated/g38r1411/smoke/copy-{time.time_ns()}'
    try:
        receipt = run_copy(work)
    except Exception as error:
        (OUT / 'STAGE2_SMOKE_FAILURE.json').write_text(json.dumps(
            dict(status='FAIL', detail=str(error), scratch=str(work.relative_to(ROOT)),
                 utc=datetime.now(timezone.utc).isoformat()), indent=2) + '\n')
        raise
    receipt.update(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=awake()-start['awake_origin'],
                   free_bytes=free_disk(), scratch=str(work.relative_to(ROOT)))
    (OUT / 'STAGE2_SMOKE.json').write_text(json.dumps(receipt, indent=2, sort_keys=True) + '\n')
    print(json.dumps(receipt, indent=2))
