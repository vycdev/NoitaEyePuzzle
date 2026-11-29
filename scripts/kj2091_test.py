"""Run the interrupted-prefix, synthetic gate-failure and full-size timing checks."""
import os
import subprocess
import sys
from time import sleep

from kj2091_freeze import begin, elapsed
from kj2091_intake import OUT, ROOT, WORK, history

PREFIX = 5_000_000
POLL_SECONDS = 2


def launch(mode, log, decks=None):
    command = [sys.executable, '-uB', str(ROOT/'scripts/kj2091_job.py'), '--test', mode]
    if decks is not None:
        command += ['--test-decks', str(decks)]
    return subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                            env=os.environ | {'LONGJOB_WORKERS': '2'})


def stop(child):
    if child.poll() is None:
        child.kill()
    return child.wait()


def wait(child, limit, file):
    try:
        code = child.wait(timeout=max(1, limit-history.awake()))
    except subprocess.TimeoutExpired:
        stop(child)
        raise TimeoutError(f'Stage 2 awake cap while running {file}')
    if code:
        raise RuntimeError(f'{file} exited with status {code}')


def interrupted(limit):
    path = WORK/'test-resume'/'CHECKPOINT.json'
    first_log = WORK/'resume-first.log'
    with first_log.open('w') as log:
        child = launch('resume', log, PREFIX)
        try:
            while True:
                history.tick(limit)
                if child.poll() is not None:
                    raise RuntimeError('Resume control exited before the interruption point')
                state = history.read(path)
                if state and 'test-0' in state['scans']:
                    active = state['in_flight']
                    if active and active['key'] == 'test-1' and active['position']:
                        break
                sleep(POLL_SECONDS)
        finally:
            code = stop(child)
    assert code == -9
    before = history.read(path)
    active_before = before['in_flight']
    assert list(before['scans']) == ['test-0'] and active_before['key'] == 'test-1'
    assert 0 < active_before['position']['index'] < PREFIX
    history.write(OUT/'INTERRUPTED.json', dict(status='INTERRUPTED_WITH_SAVED_PREFIX',
                  utc=history.utc(), awake_seconds=elapsed(), exit_code=code,
                  finished_scan=before['scans']['test-0'], in_flight=active_before,
                  recorded_cpu_seconds=before['cpu_seconds']))
    with (WORK/'resume-second.log').open('w') as log:
        wait(launch('resume', log, PREFIX), limit, 'resume-second.log')
    after = history.read(path)
    result = history.read(path.parent/'RESULT.json')
    assert after['in_flight'] is None and list(after['scans']) == ['test-0', 'test-1']
    assert after['scans']['test-0'] == before['scans']['test-0']
    assert after['scans']['test-1']['started_utc'] == active_before['started_utc']
    assert 'test-0:' in first_log.read_text()
    assert 'test-0:' not in (WORK/'resume-second.log').read_text()
    assert 'test-1:' in (WORK/'resume-second.log').read_text()
    assert result['status'] == 'TEST_COMPLETE' and result['eye_input'] is None
    assert result['independently_verified_top_settings'] == 10
    history.write(OUT/'RESUME_TEST.json', dict(
        status='PASS', utc=history.utc(), awake_seconds=elapsed(), decks=PREFIX,
        preserved_finished_scans=1, repeated_finished_scans=0,
        resumed_in_flight_prefix=active_before['position']['index'],
        final_scans=after['scans'], independently_verified_top_settings=10,
        recorded_cpu_seconds=result['cpu_seconds']))
    print('PASS: interrupted, retained completed scan, and resumed the partial scan', flush=True)


def failure(limit):
    with (WORK/'failure.log').open('w') as log:
        wait(launch('fail', log, 3000), limit, 'failure.log')
    directory = WORK/'test-fail'
    result = history.read(directory/'RESULT.json')
    progress = history.read(directory/'PROGRESS.json')
    state = history.read(directory/'CHECKPOINT.json')
    assert result['status'] == 'POWER_FAIL' and result['power']['status'] == 'FAIL'
    assert result['eye_input'] is None and result['eye_disposition'] == 'UNOPENED'
    assert not any(key.startswith('E-') for key in state['scans'])
    assert progress['done'] == dict(threshold=2, control=2, eye=0, eye_nulls=0)
    history.write(OUT/'POWER_FAIL_TEST.json', dict(
        status='PASS', utc=history.utc(), awake_seconds=elapsed(),
        forbidden_phase_e_callback_invoked=False, inspected_checkpoint=True, result=result))
    print('PASS: synthetic failure stopped before the Phase E callback', flush=True)


def timing(limit):
    with (WORK/'full-timing.log').open('w') as log:
        wait(launch('timing', log), limit, 'full-timing.log')
    directory = WORK/'test-timing'
    result = history.read(directory/'RESULT.json')
    scan = history.read(directory/'CHECKPOINT.json')['scans']['test-0']
    assert scan['decks'] == 34_561_994 and scan['maxima'] == [138]
    assert result['status'] == 'TEST_COMPLETE' and result['eye_input'] is None
    history.write(OUT/'FULL_SCAN_TEST.json', dict(
        status='PASS', utc=history.utc(), awake_seconds=elapsed(), workers=2,
        scan=scan, setup_plus_scan_awake_seconds=result['spent_awake_seconds'],
        cpu_seconds=result['cpu_seconds']))
    print(f'PASS: exact full-size replay in {scan["awake_seconds"]:.2f} awake s', flush=True)


def main():
    history.environment(WORK/'tmp')
    assert history.read(OUT/'STAGE1.json')['status'] == 'PUSHED'
    assert history.read(OUT/'STAGE1.json')['protocol'] == history.pin(OUT/'PROTOCOL.json')
    limit = begin(2, 3600)
    interrupted(limit)
    failure(limit)
    timing(limit)
    history.tick(limit)
    history.write(OUT/'STAGE2_TESTS.json', dict(status='PASS', utc=history.utc(),
                  awake_seconds=elapsed(), cpu_seconds=history.cpu(),
                  resume=history.pin(OUT/'RESUME_TEST.json'),
                  failure=history.pin(OUT/'POWER_FAIL_TEST.json'),
                  full_scan=history.pin(OUT/'FULL_SCAN_TEST.json')))


if __name__ == '__main__':
    main()
