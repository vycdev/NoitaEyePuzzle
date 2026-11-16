"""Prepare, then submit the owner-directed resumed synthetic puzzle job."""
from tc1326_common import *

def request():
    return dict(name='tctime_1298_resume', step=1326,
        command=[PY, '-B', 'scripts/tc1326_resume.py'], max_hours=20, workers=2,
        purpose='Complete the stopped p29 synthetic puzzle benchmark from its sealed checkpoints, preserving the three certified plants and original 14-worker-hour case caps while finishing the remaining plant and two null controls.')

def prepare():
    clock('stage2_request_prepare_before')
    assert read(R / 'RESUME_TEST.json')['status'] == 'PASS'
    assert read(R / 'STOP_ADAPTER_TEST.json')['status'] == 'PASS'
    assert manifest(COPIED) == read(R / 'STATE_COPY_MANIFEST.json')['files']
    for frozen in read(COPIED / 'JOB_PLAN.json')['pins']:
        assert pin(ROOT / frozen['path']) == frozen
    write(R / 'REQUEST_READY.json', dict(request=request(),
        wrapper=pin(ROOT / 'scripts/tc1326_resume.py'),
        original_program_unchanged=True, plan=pin(COPIED / 'JOB_PLAN.json'),
        lifecycle_adapter='Controller-owned worker termination uses SIGINT so the initializer cannot swallow its TimeoutError-based SIGTERM handler.',
        copy_manifest=pin(R / 'STATE_COPY_MANIFEST.json'),
        restart_test=pin(R / 'RESUME_TEST.json'),
        runtime=pin(R / 'RUNTIME_REPAIR.json'),
        resume_storage='results/tctime_1298_resume/generated',
        immutable_seed_storage='results/tctime_1298/generated',
        workers_during_executor=1, requested_job_workers=2,
        next_segments={'fresh_1_en_plant':40, 'fresh_4_en_shuffled':37, 'fresh_5_fi_free':1},
        case_worker_seconds=50400, segment_seconds=1200,
        unclean_reservation_charge_each=1200,
        remaining_worker_seconds_after_frozen_crash_charges={
            'fresh_1_en_plant':2400, 'fresh_4_en_shuffled':6000, 'fresh_5_fi_free':50400},
        answer_access=False, synthetic_only=True, Eye_authorization=False))
    checkpoint('stage2_request_ready_before_push')

def submit():
    clock('stage2_request_submit_before')
    ready = R / 'REQUEST_READY.json'
    committed = subprocess.check_output(['git', 'show', 'HEAD:' + str(ready.relative_to(ROOT))])
    assert hashlib.sha256(committed).hexdigest() == pin(ready)['sha256']
    subprocess.run(['git', 'merge-base', '--is-ancestor', 'HEAD', 'refs/remotes/origin/main'], check=True)
    assert read(ready)['request'] == request()
    path = ROOT / 'results/longjob/generated/REQUEST.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['git', 'check-ignore', '--quiet', str(path.relative_to(ROOT))], check=True)
    blob = json.dumps(request(), indent=2, sort_keys=True) + '\n'
    if path.exists():
        assert read(path) == request(), 'PRESERVE_DIFFERENT_PENDING_REQUEST'
        created = False
    else:
        with path.open('x') as handle:
            handle.write(blob)
        created = True
    write(R / 'REQUEST_STATUS.json', dict(utc=utc(), requested=True, created=created,
        accepted_checked=False, request=request(), file=pin(path),
        code_pushed_before_request=True,
        submission_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()))
    checkpoint('stage2_resume_requested_without_waiting_for_acceptance')

if __name__ == '__main__':
    globals()[sys.argv[1]]()
