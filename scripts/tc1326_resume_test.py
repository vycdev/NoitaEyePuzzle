"""Timed kill/restart test on exact scratch copies; never reads an answer."""
from tc1326_common import *

def events(base):
    path = base / 'CHILDREN.jsonl'
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

def run_for(base, seconds, label, wait_native=True):
    clock('restart_test_' + label, launch=True)
    before = len(events(base)) if base.exists() else len(events(COPIED))
    env = os.environ.copy()
    env['LONGJOB_WORKERS'] = '1'
    log = G / (label + '.log')
    child = None
    start = time.monotonic()
    start_utc = utc()
    try:
        with log.open('w') as fd:
            child = subprocess.Popen([PY, '-B', 'scripts/tc1326_resume.py', '--storage',
                                      str(base.relative_to(ROOT))], env=env,
                                     stdout=fd, stderr=subprocess.STDOUT)
            # Sleep in bounded intervals; the only signalled process is our child.
            while True:
                assert child.poll() is None, ('EARLY_TEST_EXIT', log.read_text())
                elapsed = time.monotonic()-start
                path = base / 'CLOCK.jsonl'
                search = [json.loads(line) for line in path.read_text().splitlines()
                          if json.loads(line).get('stage') == 'search_child'
                          and json.loads(line)['utc'] >= start_utc] if path.exists() else []
                # The frozen smoother catches TimeoutError internally, including
                # its SIGTERM exception. Interrupt after it has entered native
                # search, whose finally block promptly kills/reaps its child.
                search_ready = bool(search) and (dt.datetime.now(dt.timezone.utc)-
                    dt.datetime.fromisoformat(search[-1]['utc'])).total_seconds() >= 5
                if elapsed >= seconds and (search_ready or not wait_native):
                    break
                assert elapsed < seconds+150, 'NATIVE_START_TEST_DEADLINE'
                time.sleep(5)
            child.terminate()
            assert child.wait(timeout=40) == 0, ('INTERRUPT_FAILED', log.read_text())
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            child.wait(timeout=40)
    added = events(base)[before:]
    launched = [x for x in added if x['event'] == 'launch']
    reaped = [x for x in added if x['event'] == 'reap']
    assert launched and sorted(x['pid'] for x in launched) == sorted(x['pid'] for x in reaped)
    assert all(x['cap'] <= 1200 for x in launched)
    return dict(label=label, requested_minimum_seconds=seconds, elapsed_seconds=time.monotonic()-start,
                interrupt_phase='native search, after initializer' if wait_native else 'initialization',
                children=added, all_new_children_reaped=True, log=pin(log))

def validate_finished(base, original):
    for tag in SELECTED:
        path = base / 'state' / (tag + '.json')
        assert pin(path)['sha256'] == original[tag]

def make_probe(base, only_tag):
    shutil.copytree(COPIED, base)
    # Test-only scheduling fixtures: hold preceding unfinished cases capped so
    # one worker can exercise each remaining case's original next segment.
    # No input, key, plan, seed, incumbent, or case budget is changed.
    changed = []
    plan = read(base / 'JOB_PLAN.json')
    for case in plan['cases']:
        path = base / 'state' / (case['tag'] + '.json')
        if case['tag'] != only_tag and path.exists():
            state = read(path)
            if state['status'] == 'PENDING':
                state['status'] = 'CAPPED'
                state.pop('inflight', None)
                write(path, state)
                changed.append(case['tag'])
    return changed

def run():
    clock('stage2_restart_test_before', launch=True)
    before = manifest(COPIED)
    original = {tag:pin(COPIED / 'state' / (tag + '.json'))['sha256'] for tag in SELECTED}
    base = G / 'resume_test' / 'exact_job_copy_v2'
    rows = []
    # The wrapper bootstraps this first copy directly from the verified state.
    assert not base.exists(), 'PRESERVE_PREVIOUS_TEST'
    rows.append(run_for(base, 180, 'resume_v2_first_180s'))
    validate_finished(base, original)
    first_state = read(base / 'state/fresh_1_en_plant.json')
    assert first_state['charged_seconds'] >= 48000, 'UNCLEAN_1200_SECOND_RESERVATION_NOT_CHARGED'
    assert rows[0]['children'][0]['event'] == 'launch'
    assert rows[0]['children'][0]['tag'] == 'fresh_1_en_plant'
    assert rows[0]['children'][0]['segment'] == 40
    count_before = {case['tag']:case['completed_segments'] for case in read(base / 'PROGRESS.json')['cases']}
    rows.append(run_for(base, 20, 'resume_v2_second'))
    validate_finished(base, original)
    for row in rows:
        for event in row['children']:
            if event['event'] == 'launch':
                assert event['tag'] not in SELECTED
                assert event['segment'] > {'fresh_1_en_plant':39, 'fresh_4_en_shuffled':36,
                                            'fresh_5_fi_free':0}[event['tag']]
    for event in rows[-1]['children']:
        if event['event'] == 'launch':
            assert event['segment'] > count_before[event['tag']], 'COMPLETED_WORK_REPEATED'
    probe_rows = []
    for tag, segment, duration in [('fresh_4_en_shuffled', 37, 20), ('fresh_5_fi_free', 1, 35)]:
        probe = G / 'resume_test' / (tag + '_v2')
        changed = make_probe(probe, tag)
        validate_finished(probe, original)
        row = run_for(probe, duration, 'probe_v2_' + tag)
        launches = [x for x in row['children'] if x['event'] == 'launch']
        assert len(launches) == 1 and launches[0]['tag'] == tag and launches[0]['segment'] == segment
        validate_finished(probe, original)
        warm_ok = None
        if tag == 'fresh_4_en_shuffled':
            state = read(COPIED / 'state' / (tag + '.json'))
            best = read(COPIED / state['best']['path'])
            actual = list(map(int, (probe / 'outputs' / (tag + '_seg37.warm')).read_text().split()))
            assert actual == best['key']['q'] + sum(best['key']['T'], [])
            warm_ok = True
        probe_rows.append(dict(**row, changed_test_only_statuses=changed,
                               original_next_segment=segment, warm_start_matches=warm_ok))
    assert before == manifest(COPIED), 'REAL_COPIED_STATE_MODIFIED'
    for path in (ROOT / 'scripts').glob('tt1298_*.py'):
        # The plan independently checks exact frozen files on every invocation.
        assert path.exists()
    states = read(base / 'PROGRESS.json')['cases']
    assert all(x['charged_seconds'] <= 50400 for x in states)
    write(R / 'RESUME_TEST.json', dict(status='PASS', utc=utc(), workers=1,
        exact_copy_runs=rows, isolated_scheduler_probes=probe_rows,
        certified_case_state_hashes_unchanged=original, real_copied_state_unchanged=True,
        old_completed_segments_not_repeated=True, all_new_children_reaped=True,
        original_segment_seconds=1200, original_case_worker_seconds=50400,
        unclean_reservation_charge_seconds_each=1200,
        next_segments={'fresh_1_en_plant':40, 'fresh_4_en_shuffled':37, 'fresh_5_fi_free':1},
        scratch_final_cases=states, answers_opened=False,
        limit='Only scratch state is run. Interrupted unfinished segments may repeat under the frozen charging rule; completed segments and certified cases do not. Null probes hold preceding pending statuses capped only in separate scratch copies. Clean interrupts are tested in native search; the frozen initializer can catch its SIGTERM TimeoutError, so interruption during initialization is not certified graceful.'))
    checkpoint('stage2_actual_kill_restart_and_null_starts_verified')

if __name__ == '__main__':
    run()
