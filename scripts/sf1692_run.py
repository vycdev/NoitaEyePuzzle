"""Run and seal sequential 31-card synthetic puzzle experiments."""

import ctypes
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from time import process_time, sleep

from cg1689_packets import grade, opened_key, validate_packet, verified
from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from gp1581_runtime import pin
from sm1645_prefix import crop_agreement
from wd1579_run import resident

WORK = ROOT / 'generated/sealfi31_1692'
OUT = ROOT / 'results/sealfi31_1692_20261123'
PRIOR = ROOT / 'results/core31_1689_20261123'
FREEZE_HASH = '75fb6a04b1ac1ccd8f45410495587b7380e5549a24a4277cb622cba057e81c9f'
STAGE_SECONDS = (1200, 3600, 4500, 5400)
DISK_MIN, RSS_MAX = 6 * GIB, 5 * GIB
CPU_START = process_time()


def hard_stop():
    start = read(OUT / 'START.json')
    return start['start_awake'] + start['hard_awake_seconds']


def disk_check():
    free = shutil.disk_usage(WORK).free
    if free < DISK_MIN:
        raise OSError(f'{free} bytes free, below 6 GiB')
    return free


def note(name, status, **fields):
    now = awake()
    row = dict(status=status, utc=utc(), awake=now,
               elapsed_awake_seconds=now - read(OUT / 'START.json')['start_awake'],
               remaining_awake_seconds=hard_stop() - now, **fields)
    write(OUT / f'{name}.json', row)
    print(f'{name} {status} {row["elapsed_awake_seconds"]:.2f}s', flush=True)
    return row


def begin(stage):
    now = awake()
    start = read(OUT / 'START.json')['start_awake'] if stage == 0 else now
    stop = min(start + STAGE_SECONDS[stage], hard_stop() - 180)
    assert now < stop, f'Stage {stage} awake limit reached'
    note(f'STAGE{stage}_START', 'RUNNING', deadline_awake=stop, free_bytes=disk_check())
    return stop


def environment():
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        os.environ[key] = '1'
    for key in ('TMPDIR', 'TMP', 'TEMP'):
        os.environ[key] = str(WORK / 'tmp')
    for key in ('XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX', 'CLANG_MODULE_CACHE_PATH'):
        os.environ[key] = str(WORK / 'cache')
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'


def worker(tag, script, mode, budget, stage_stop, *args):
    free = disk_check()
    output, log = (WORK / f'{tag}.{ext}' for ext in ('json', 'log'))
    assert not output.exists() and not log.exists(), tag
    began, stamp = awake(), utc()
    stop = min(began + budget, stage_stop)
    assert began < stop < hard_stop(), tag
    cmd = [PYTHON, '-B', ROOT / 'scripts' / script, mode, output, stop, *args]
    watchdog, usage, rss = None, None, 0
    with log.open('x') as stream:
        child = subprocess.Popen(list(map(str, cmd)), cwd=ROOT, stdout=stream,
                                 stderr=subprocess.STDOUT)
    try:
        next_disk = began + 5
        while True:
            pid, state, usage = os.wait4(child.pid, os.WNOHANG)
            if pid:
                break
            now = awake()
            rss = max(rss, resident(child.pid))
            if rss >= RSS_MAX:
                watchdog = 'MEMORY_CAP'
            elif now >= stop:
                watchdog = 'TIME_CAP'
            elif now >= next_disk:
                if shutil.disk_usage(WORK).free < DISK_MIN:
                    watchdog = 'DISK_FLOOR'
                next_disk = now + 5
            if watchdog:
                child.kill()
                _, state, usage = os.wait4(child.pid, 0)
                break
            sleep(0.10 if rss > RSS_MAX * .90 else 0.5)
    finally:
        if usage is None:
            child.kill()
            _, state, usage = os.wait4(child.pid, 0)
        child.returncode = os.waitstatus_to_exitcode(state)
    ended = awake()
    data = read(output) if output.exists() else {}
    peak = max(rss, usage.ru_maxrss, data.get('peak_rss_bytes', 0))
    status = watchdog or ('MEMORY_CAP' if peak >= RSS_MAX else
                          'ERROR' if child.returncode else data.get('status', 'ERROR'))
    run = note(f'RUN_{tag}', status, script=script, mode=mode, started_utc=stamp,
               start_awake=began, stop_awake=stop, candidate_awake=data.get('snapshot_awake'),
               worker_awake_seconds=ended-began, allocated_seconds=stop-began,
               full_allocation=stop == began + budget, cpu_seconds=usage.ru_utime + usage.ru_stime,
               peak_rss_bytes=peak, disk_free_bytes=free, reaped=True, exit_code=child.returncode,
               snapshot=pin(output) if output.exists() else None, log=pin(log))
    if status == 'ERROR':
        print(log.read_text()[-4000:], file=sys.stderr, flush=True)
    if status == 'DISK_FLOOR':
        raise OSError('Disk fell below 6 GiB during a worker')
    return run, data


def git(*args, **kwargs):
    return subprocess.run(['git', *map(str, args)], cwd=ROOT, check=True, **kwargs)


def commit(message, paths):
    assert not git('diff', '--cached', '--name-only', capture_output=True).stdout
    relatives = [path.relative_to(ROOT) for path in paths]
    git('add', '--', *relatives)
    subprocess.run([PYTHON, '-B', ROOT / 'scripts/check_artifact_budget.py'], cwd=ROOT, check=True)
    git('commit', '-m', message)
    revision = git('rev-parse', 'HEAD', capture_output=True, text=True).stdout.strip()
    for path in relatives:
        assert git('show', f'{revision}:{path}', capture_output=True).stdout == (ROOT / path).read_bytes()
    return revision


def digest(obj):
    return sha256(json.dumps(obj, separators=(',', ':'), sort_keys=True).encode()).hexdigest()


def setup():
    stop = begin(0)
    prior_path = PRIOR / 'FREEZE.json'
    prior_pin = pin(prior_path)
    assert prior_pin['sha256'] == FREEZE_HASH
    clock_path = PRIOR / 'CLOCK_AUDIT.json'
    clock = read(clock_path)
    audited = {spec['path']: spec for spec in clock['changed_files']}
    prior = read(prior_path)
    files = [audited.get(spec['path'], spec) for spec in prior['files']]
    for spec in files:
        verified(spec)
    opened = prior['opened_inputs']
    round_trips = {}
    for label, spec in opened.items():
        for item in spec.values():
            if isinstance(item, dict):
                verified(item)
        full, crop = (read(verified(spec[kind])) for kind in ('full', 'crop'))
        validate_packet(full, crop)
        key = opened_key(label, spec)
        assert replay(full, key, 'W4') == 9 and crop_agreement(crop, key) == [None] * 9
        round_trips[label] = dict(full_replays=9, supplied_checks=899, key_sha256=digest(key))
    sealed = prior['sealed_inputs']
    for spec in sealed.values():
        validate_packet(read(verified(spec['full'])), read(verified(spec['crop'])))
    assert sealed['plant']['crop']['sha256'] == sealed['shuffle']['crop']['sha256']
    assert (prior['cutoffs'], prior['start_m'], prior['widen_factor'],
            prior['free_on_core_hit'], prior['round_limit']) == ([2, 8, 32, 128, None], 2, 4, 4, 109)
    random_seed = read(ROOT / 'results/toprows31_1687_20261123/FREEZE.json')['random_control']['seeds']['sealed_fi']
    assert random_seed == 1687013 and awake() < stop
    note('FREEZE', 'FROZEN', model=prior['model'], source_freeze=prior_pin, clock_audit=pin(clock_path),
         verified_sources=files, opened_inputs=opened, sealed_inputs=sealed,
         sealed_answer_commitment=prior['sealed_answer_commitment'],
         cutoffs=prior['cutoffs'], start_m=2, widen_factor=4, free_after_hits=4,
         round_limit=109, frozen_worker='scripts/cg1689_worker.py', smoothing_worker_cap_seconds=135,
         budget_per_case_seconds_including_smoothing=1500, stage1_awake_seconds=3600,
         scheduling='Sequential plant ranked, shuffle ranked, plant random. Charge all three the shared '
                    'smoother worker cost. Give the last arm only the stage time left if needed, '
                    'reserving 20 seconds for the local decision commit and grading.',
         random_seed=random_seed, random_role='Reported solver arm only',
         accepted='First legal key that decrypts and re-encrypts all nine complete bodies exactly, '
                  'matches all supplied letters and at least 98% of planted letters. Both legal '
                  'full-body replays witness equivalence of all text differences. Record unvisited '
                  'key differences separately. Any legal full replay on the shuffle is a false accept.',
         seal='Commit decoded text hash, reset and move key hash, and timing for all arms before '
              'verifying or reading the sealed answer. Puzzle workers may access only their input packets.',
         resources=dict(worker_threads=1, rss_cap_bytes=RSS_MAX, disk_floor_bytes=DISK_MIN),
         versions=dict(python=sys.version, numpy=version('numpy'), pysat=version('python-sat')),
         scope='Synthetic practice only. No actual Eye input.')
    note('STAGE0', 'PASS', known_key_round_trips=round_trips, sealed_answer_opened=False)


def smooth(tag, crop, stop):
    tables = WORK / f'{tag}-tables.npz'
    run, result = worker(tag, 'cg1689_worker.py', 'smooth', 135, stop, crop, tables)
    assert run['status'] == 'RANKED', run['status']
    return tables, run['worker_awake_seconds'], dict(run=run, tables=pin(tables), metrics=result)


def arm(tag, spec, tables, smoothing, seed, mode, cap, stop, *, k=None):
    full = verified(spec['full'])
    args = (full, tables, seed, mode) if k is None else (full, tables, k)
    script = 'cg1689_worker.py' if k is None else 'sf1692_worker.py'
    run, result = worker(tag, script, 'solve', cap - smoothing, stop, *args)
    status = run['status']
    chosen = result.get('certificate') if status == 'SAT' else None
    elapsed = run['worker_awake_seconds']
    if chosen is not None:
        elapsed = result['snapshot_awake'] - run['start_awake']
        if result['snapshot_awake'] > run['stop_awake'] or elapsed + smoothing > cap:
            status, chosen = 'TIME_CAP', None
    if chosen is not None:
        assert replay(read(full), chosen, 'W4') == 9
    record = note(f'ARM_{tag}', status, run=run, budget_seconds=cap,
                  charged_awake_seconds=elapsed + smoothing, smoothing_debit_seconds=smoothing,
                  legal_key=chosen is not None,
                  decoded_text_sha256=digest(chosen['plaintext']) if chosen else None,
                  key_sha256=digest({field: chosen[field] for field in ('q', 'T')}) if chosen else None,
                  **{key: result[key] for key in ('rounds', 'final_m', 'active_round', 'sat',
                                                 'build_seconds', 'pins_initial', 'pins_remaining')
                     if key in result})
    return record, chosen


def acceptance(packet, candidate, answer):
    result = grade(packet, candidate, answer)
    if result is not None:
        count = sum(map(len, answer['plaintext']))
        result.update(total_letters=count, accepted=result['correct_letters'] * 100 >= 98 * count,
                      differences_ciphertext_equivalent=True)
    return result


def sealed():
    stop = begin(1)
    plan = read(OUT / 'FREEZE.json')
    paths = plan['sealed_inputs']
    tables, smoothing, ranking = smooth('fi1654-smooth', verified(paths['plant']['crop']), stop - 20)
    rows, keys = {}, {}
    for label, packet, mode in (('fi1654-ranked', 'plant', 'smoother'),
                                ('fi1654-shuffle', 'shuffle', 'smoother'),
                                ('fi1654-random', 'plant', 'random')):
        rows[label], keys[label] = arm(label, paths[packet], tables, smoothing, plan['random_seed'],
                                      mode, 1500, stop - 20)
    note('SEALED_DECISIONS', 'SEALED', arms=rows, ranking=ranking,
         answer_commitment=plan['sealed_answer_commitment'], answer_opened=False)
    seal = commit('Seal step 1692 Finnish puzzle decisions before grading',
                  [*sorted(OUT.glob('*.json')), ROOT / 'scripts/sf1692_run.py'])
    assert awake() < stop
    full = read(verified(paths['plant']['full']))
    answer = read(verified(plan['sealed_answer_commitment']))
    assert replay(full, answer, 'W4') == 9
    ranked = acceptance(full, keys['fi1654-ranked'], answer)
    random = acceptance(full, keys['fi1654-random'], answer)
    shuffle = rows['fi1654-shuffle']
    null_clear = not shuffle['legal_key'] and shuffle['status'] in ('UNSAT', 'TIME_CAP')
    note('STAGE1', 'PASS' if ranked and ranked['accepted'] and null_clear else 'NO_PASS',
         seal_commit=seal, ranked_grade=ranked, random_grade=random, answer_opened=True,
         shuffle_status=shuffle['status'], shuffle_legal_key=shuffle['legal_key'])


def resources():
    runs = [read(path) for path in sorted(OUT.glob('RUN_*.json'))]
    note('RESOURCES', 'RECORDED', workers=len(runs),
         worker_cpu_seconds=sum(row['cpu_seconds'] for row in runs),
         worker_awake_seconds=sum(row['worker_awake_seconds'] for row in runs),
         current_controller_cpu_seconds=process_time() - CPU_START,
         peak_worker_rss_bytes=max((row['peak_rss_bytes'] for row in runs), default=0),
         all_workers_reaped=all(row['reaped'] for row in runs), free_bytes=disk_check())


if __name__ == '__main__':
    environment()
    if sys.argv[1:] == ['sealed']:
        setup()
        try:
            sealed()
        finally:
            resources()
    else:
        raise SystemExit('Usage: sf1692_run.py sealed')
