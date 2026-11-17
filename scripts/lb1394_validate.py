"""Measure the native pilot, audit R2 and test managed interruption and restart."""
import argparse
import ast
import hashlib
import json
import math
import os
import re
import resource
import signal
import subprocess
import sys
import time

from lb1394_common import (
    ASSETS, BULK, GIB, RECEIPTS, ROOT, awake, free_disk, load, pin, render_runtime,
    parse_packet, rows, select_r2, setup_environment, utc, write,
)
from lb1394_job import cutoff_metadata, grade_cutoff

ORDER = (('1389_en1', '1389_en0'), ('1389_null_en0', 'fresh1_en'),
         ('fresh0_en', '1378_en1'), ('1389_fi1',))
PLANNED_SECONDS = 14400
PILOT_SECONDS = 600


def staged_plan():
    cases = [{k: row[k] for k in ('case', 'input', 'language')}
             for row in load(RECEIPTS / 'STAGE1.json')['cases']]
    ids = {row['case'] for row in cases}
    order = [[case for case in group if case in ids] for group in ORDER]
    return dict(cases=cases, order=[group for group in order if group], budget_seconds=PLANNED_SECONDS,
                cutoffs_seconds=[1200, 3600, 7200, PLANNED_SECONDS],
                assets=[pin(ASSETS / name) for name in
                        ('refill', 'lm_en.bin', 'lm_fi.bin', 'S_en.bin', 'S_fi.bin')])


def pilot():
    run = BULK / 'pilot'
    run.mkdir(exist_ok=False)
    start = load(RECEIPTS / 'START.json')
    started = awake()
    assert started - start['start_awake'] < start['time_limit']
    write(RECEIPTS / 'STAGE2_START.json',
          dict(utc=utc(), awake_seconds=started-start['start_awake'], cap_seconds=1500,
               uptime=started, free_bytes=free_disk()))
    plan = staged_plan()
    case = next(row for row in plan['cases'] if row['case'] == '1389_en1')
    packet = run / 'input.txt'
    output = run / 'native.json'
    render_runtime(ROOT / case['input']['path'], packet, PILOT_SECONDS, 'en')
    command = ['/usr/bin/time', '-l', ASSETS / 'refill', packet, output]
    with (run / 'time.log').open('w') as stream:
        child = subprocess.Popen(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                 start_new_session=True)
        try:
            child.wait(timeout=625)
        finally:
            if child.poll() is None:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()
    seal_pilot(child.returncode)


def seal_pilot(time_exit=1):
    run = BULK / 'pilot'
    timing = (run / 'time.log').read_text()
    measured = re.search(r'^\s*(\d+)\s+maximum resident set size\s*$',
                         timing, re.MULTILINE)
    wall = re.search(r'^\s*(\d+\.\d+) real', timing, re.MULTILINE)
    native = load(run / 'native.json')
    if time_exit == 0 and measured:
        rss, source = int(measured[1]), '/usr/bin/time -l'
        cross_check = None
    elif time_exit == 1 and 'sysctl kern.clockrate: Operation not permitted' in timing and wall:
        # Darwin time(1) exited while formatting rusage. Preserve the completed
        # ten-minute pilot and confirm the frozen solver's rusage field against
        # the parent reading child rusage in a short, isolated check.
        check = BULK / 'rss_crosscheck'
        check.mkdir()
        packet = check / 'input.txt'
        original = BULK / 'inputs/1389_en1.txt'
        render_runtime(original, packet, 30, 'en')
        free_disk()
        with (check / 'solver.log').open('w') as stream:
            subprocess.run([ASSETS/'refill', packet, check/'native.json'], cwd=ROOT, stdout=stream,
                           stderr=subprocess.STDOUT, check=True, timeout=45)
        parent_value = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        child_value = load(check/'native.json')['peak_rss_bytes']
        if child_value <= 0 or not 0 <= parent_value-child_value <= 8*1024**2:
            raise ValueError('Parent/child Darwin resident-memory cross-check disagreed')
        cross_check = dict(seconds=30, child_self_bytes=child_value, parent_child_bytes=parent_value,
                           files=[pin(p) for p in sorted(check.iterdir())])
        rss, source = native['peak_rss_bytes'], 'Frozen decoder getrusage(RUSAGE_SELF) ru_maxrss'
    else:
        raise RuntimeError(f'Pilot measurement unavailable; see {run / "time.log"}')
    budget = min(PLANNED_SECONDS, (6 * GIB * PILOT_SECONDS) // rss)
    if budget < PLANNED_SECONDS:
        budget = budget // 60 * 60
    if budget <= 0 or native['status'] != 'CAPPED' or native['elapsed_seconds'] < PILOT_SECONDS:
        raise ValueError('Pilot did not reach its time cap or projected budget was invalid')
    command = ['/usr/bin/time', '-l', ASSETS/'refill', run/'input.txt', run/'native.json']
    data = dict(case='1389_en1', status='PASS', command=list(map(str, command)),
                native_seconds=native['elapsed_seconds'], time_wall_seconds=float(wall[1]) if wall else None,
                rss_source=source, rss_cross_check=cross_check,
                max_rss_bytes=rss, native_max_rss_bytes=native['peak_rss_bytes'],
                extrapolation='Maximum RSS * case seconds / 600, rounded up to bytes',
                projected_14400_bytes=24*rss, chosen_budget_seconds=budget,
                projected_chosen_bytes=math.ceil(rss*budget/PILOT_SECONDS),
                expanded=native['expanded'], certificates=native['distinct_texts'], time_returncode=time_exit,
                files=[pin(p) for p in sorted(run.iterdir())], utc=utc())
    write(RECEIPTS / 'PILOT.json', data)
    print(f'Pilot RSS {rss} bytes, 4 h projection {24*rss}, chosen cap {budget} s', flush=True)


def resume():
    started = awake()
    stage = load(RECEIPTS / 'STAGE2_START.json')
    assert started - stage['uptime'] < stage['cap_seconds'] - 160
    draft = BULK / 'TEST_PLAN.json'
    plan = staged_plan()
    write(draft, plan)
    test = BULK / 'resume_test'
    test.mkdir(exist_ok=False)
    checkpoint = test / 'CHECKPOINT.jsonl'
    launch = [sys.executable, '-B', 'scripts/lb1394_job.py', '--test', '--test-plan', draft.name]
    env = dict(os.environ, LONGJOB_WORKERS='1')
    first, second = plan['order'][0]
    logs = (test / 'first.log', test / 'second.log')

    def stop_driver(proc):
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()

    with logs[0].open('w') as stream:
        child = subprocess.Popen(launch, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT,
                                 start_new_session=True)
        try:
            deadline = awake() + 80
            while awake() < deadline and child.poll() is None:
                results = list(rows(checkpoint))
                if results and f'launch {second} ' in logs[0].read_text():
                    break
                time.sleep(.25)
            else:
                raise RuntimeError(f'Resume pre-interruption proof failed; see {logs[0]}')
            assert [entry['case'] for entry in results] == [first]
            saved = results[0]
            sealed = ROOT / saved['attempt'] / 'SEALED.json'
            before = pin(sealed)
            stop_driver(child)
            assert child.returncode == 128+signal.SIGTERM
        finally:
            if child.poll() is None:
                stop_driver(child)
    with logs[1].open('w') as stream:
        restarted = subprocess.Popen(launch, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT,
                                     start_new_session=True)
        try:
            if restarted.wait(timeout=80):
                raise RuntimeError(f'Resumed test failed; see {logs[1]}')
        finally:
            if restarted.poll() is None:
                stop_driver(restarted)
    final = list(rows(checkpoint))
    assert [entry['case'] for entry in final] == [first, second]
    assert final[0] == saved and pin(sealed) == before
    assert len(list((test/'attempts').glob(f'{first}-*'))) == 1
    assert len(list((test/'attempts').glob(f'{second}-*'))) == 2
    assert f'skip finished {first}' in logs[1].read_text()
    assert f'reaped interrupted {second} ' in logs[0].read_text()
    assert all(entry['returncode'] == 0 and entry['native_seconds'] >= 60 for entry in final)
    replay = load(test/'RESULT.json')
    assert replay['status'] == 'complete' and replay['finished'] == final
    write(RECEIPTS / 'RESUME.json', dict(status='PASS', seconds_per_case=60, workers=1,
          completed_order=[first, second], first_run_interrupted_case=second,
          first_run_exit=child.returncode, skipped=first, preserved_output=before,
          attempts={first: 1, second: 2}, unique_completions=len(final),
          certificates={entry['case']: entry['certificates'] for entry in final},
          final=pin(test/'RESULT.json'), logs=[pin(log) for log in logs],
          awake_seconds=awake()-started, utc=utc()))
    print(f'Resume passed: skipped {first}; restarted {second}; 2 unique completions', flush=True)


def audit_r2():
    """Compare the job selector with the exact historical Python rule body."""
    import random
    import numpy as np

    source = ROOT / 'scripts/fg1386_run.py'
    declaration = next(node for node in ast.parse(source.read_text()).body
                       if isinstance(node, ast.FunctionDef) and node.name == 'applyrule')
    namespace = dict(FLOOR=-2.46)
    exec(compile(ast.Module(body=[declaration], type_ignores=[]), str(source), 'exec'), namespace)
    baseline = namespace['applyrule']
    rng = random.Random(1394)
    returns = 0
    for index in range(240):
        count = index % 29
        base = [rng.randrange(27) for _ in range(1027)]
        strings, meta = [], []
        for rank in range(count):
            variant = base.copy()
            for position in rng.sample(range(1027), rng.randrange(0, 8 if index % 2 else 25)):
                variant[position] = rng.randrange(27)
            strings.append(variant)
            meta.append(dict(rank=rank, S=rng.choice((-2.3, -2.2, -2.1)), old4=rng.choice((-2.47, -2.46, -2.31))))
        data = np.asarray(strings, dtype=np.uint8).reshape((-1, 1027))
        truth = baseline('R2', data, np.array([r['S'] for r in meta]), np.array([r['old4'] for r in meta]))
        ordered = sorted(meta, key=lambda r: -r['S'])[:20]
        actual = select_r2([(r, bytes(strings[r['rank']])) for r in ordered])
        assert (None if actual is None else actual['rank']) == truth
        returns += actual is not None
    # Exercise the native file layout and inclusive comparison using one
    # already-revealed legal fixture at exactly 1,200 seconds.
    audit = BULK / 'answers/r2_audit'
    audit.mkdir(exist_ok=True)
    fixture = next(rows(BULK / 'answers/1378_en1.jsonl'))
    fixture.update(rank=1, seconds=1200)
    witness = fixture['witness']
    text = bytes(x for body in witness['plaintext'] for x in body)
    certificate = dict(rank=1, seconds=1200, S=witness['S_unknown_mean'],
                       old4=-2.46, text_sha256=hashlib.sha256(text).hexdigest())
    meta_path, texts_path = audit/'meta.jsonl', audit/'texts.jsonl'
    meta_path.write_text(json.dumps(certificate)+'\n')
    texts_path.write_text(json.dumps(fixture)+'\n')
    count, metadata = cutoff_metadata(meta_path, [1199, 1200])
    packet = parse_packet(BULK / 'inputs/1378_en1.txt')
    early = grade_cutoff(1199, metadata[1199], [texts_path], packet, audit/'early.json')
    boundary = grade_cutoff(1200, metadata[1200], [texts_path], packet, audit/'boundary.json')
    missing = grade_cutoff(1200, metadata[1200], [], packet, audit/'missing.json')
    assert count == 1 and early['certificates'] == 0 and early['r2'] == 'abstain'
    assert boundary['readable_certificates'] == 1 and boundary['selected'] == certificate
    assert missing['r2'] == 'needs_witness_replay' and missing['missing_ranks'] == [1]
    write(RECEIPTS / 'R2_AUDIT.json', dict(status='PASS', comparisons=240, returns=returns,
          exact_boundary='PASS', evicted_witness_detection='PASS',
          pinned_rule_runner=pin(source), utc=utc()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('pilot', 'seal-pilot', 'resume', 'r2'))
    args = parser.parse_args()
    setup_environment()
    {'pilot': pilot, 'seal-pilot': seal_pilot, 'resume': resume, 'r2': audit_r2}[args.stage]()
