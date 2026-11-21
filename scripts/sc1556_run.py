"""Run the staged SOFTCLASS360 practice comparison under the macOS watchdog."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import ctypes
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from unittest.mock import patch

from cn1420_run import resident
from ct1544_worker import matches
from ds1484_packets import replay
from sc1409_replay_io import pin, read, text_hash, verify, write
from sc1409_replay_sat import awake
from sc1409_sat import SEED
from sc1556_solver import local_case, partition_spec, WORK, OUT
from st1555_checks import closure, pairs

LANE3 = Path.home() / 'code/NoitaEyePuzzle-lane3'
PYTHON = Path.home() / 'eyeloop/venv/bin/python'
DEV = Path('results/tieblind360_1553_20261121')
CORE = Path('results/tiecore360_1549_20261121')
PREVIOUS = Path('results/softtie360_1555_20261121/STAGE0.json')
TRIM = Path('results/tietrim360_1554_20261121')
PLANTS = ('en0-360', 'en1-360', 'fi1-360', 'fi0-360')
NULL = 'en0-360-shuffle'
GIB = 1 << 30
START = OUT / 'START.json'
CHECKS = Path('scripts/sc1556_checks.py')
SOLVER = Path('scripts/sc1556_solver.py')
DRIVER = Path('scripts/sc1556_run.py')


def utc():
    return datetime.now(timezone.utc).isoformat()


def configure():
    for folder in ('tmp', 'cache', 'inputs', 'outputs', 'assets', 'answers', 'certificates'):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    (WORK / '.gitignore').write_text('*\n')
    for key in ('TMPDIR', 'TMP', 'TEMP'):
        os.environ[key] = str((WORK / 'tmp').resolve())
    for key in ('XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX', 'CLANG_MODULE_CACHE_PATH'):
        os.environ[key] = str((WORK / 'cache').resolve())
    for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
                'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
                'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
        os.environ[key] = '1'
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    assert ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0) == 0


def deadline():
    return read(START)['awake_deadline']


def checkpoint(name, **fields):
    now = awake()
    row = dict(utc=utc(), awake_seconds=round(now - read(START)['awake_clock'], 3),
               remaining_seconds=round(deadline() - now, 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f'{name}.json', row)
    print(name, fields.get('status', ''), row['awake_seconds'], flush=True)
    return row


def child(name, cap, command, end):
    return children([(name, cap, command)], end)[name]


def children(jobs, end):
    assert 1 <= len(jobs) <= 2
    active, complete = {}, {}
    try:
        for name, cap, command in jobs:
            free, started = shutil.disk_usage(WORK).free, awake()
            if free < 6 * GIB or started + cap > end:
                raise OSError(f'{name}: {free} free bytes, {end-started:.1f} awake seconds remaining')
            argv = list(map(str, [PYTHON, '-B', *command(started)]))
            log = WORK / 'tmp' / f'{name}.log'
            row = dict(command=argv, launched_utc=utc(), budget_seconds=cap, free_bytes_before=free,
                       peak_rss_bytes=0, watchdog=None)
            with log.open('w') as stream:
                proc = subprocess.Popen(argv, stdout=stream, stderr=subprocess.STDOUT)
            active[name] = proc, started, log, row
        while active:
            for name, (proc, started, log, row) in list(active.items()):
                peak = max(row['peak_rss_bytes'], resident(proc.pid))
                row['peak_rss_bytes'] = peak
                waited, status, metrics = os.wait4(proc.pid, os.WNOHANG)
                if not waited and (peak >= 4 * GIB or awake() >= started + row['budget_seconds']):
                    row['watchdog'] = 'memory' if peak >= 4 * GIB else 'time'
                    try:
                        os.kill(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    waited, status, metrics = os.wait4(proc.pid, 0)
                if not waited:
                    continue
                proc.returncode = os.waitstatus_to_exitcode(status)
                peak = max(peak, metrics.ru_maxrss)
                row.update(awake_seconds=round(awake() - started, 6), reaped=True,
                           cpu_seconds=metrics.ru_utime + metrics.ru_stime, peak_rss_bytes=peak,
                           watchdog='memory' if peak >= 4 * GIB else row['watchdog'],
                           returncode=proc.returncode, log=pin(log))
                write(WORK / 'outputs' / f'{name}.timing.json', row)
                complete[name] = row
                del active[name]
            if active:
                time.sleep(.20)
    finally:
        for proc, *_ in active.values():
            if proc.returncode is None:
                proc.kill()
                proc.wait()
    return complete


def checked(name, cap, argv, end):
    timing = child(name, cap, lambda _: argv, end)
    if timing['returncode'] or timing['watchdog']:
        raise RuntimeError(f"{name} control failed: {Path(timing['log']['path']).read_text()[-3000:]}")
    return timing


def git_pin(path, revision='origin/main'):
    blob = subprocess.check_output(['git', 'show', f'{revision}:{path}'], timeout=15)
    actual = pin(path)
    assert actual['sha256'] == sha256(blob).hexdigest(), path
    return actual


def copy_pin(record, destination):
    source = LANE3 / record['path']
    assert source.is_relative_to(LANE3)
    assert source.relative_to(LANE3).parts[:2] in {
        ('generated', 'tb1553'), ('generated', 'tc1549'), ('generated', 'tt1554')}
    assert all('job' not in part and part != 'cg1551' for part in source.relative_to(LANE3).parts)
    resolved = source.resolve()
    shared_table = Path.cwd() / 'generated/ag1539/assets' / source.name
    assert resolved.is_relative_to(LANE3) or (
        source.parent == LANE3 / 'generated/tc1549/assets' and resolved == shared_table
        and source.name in {'S_en.bin', 'S_fi.bin', 'lm_en.bin', 'lm_fi.bin'})
    verify(dict(record, path=str(source)))
    shutil.copyfile(source, destination)
    return verify(dict(record, path=str(destination)))


def prepare_case(stem, packet, root, tie, repair, background, answer=None, trimmed=False):
    entry = {}
    for name, spec, suffix in [('packet', packet, '.txt'), ('root', root, '.root.json'),
                               ('tie', tie, '.ties.json'), ('archive', repair, '.repairs.json')]:
        entry[name] = copy_pin(spec, WORK / 'inputs' / (stem + suffix))
    if answer:
        dest = WORK / 'answers' / f'{stem.removesuffix("-360")}.json'
        entry['answer'] = copy_pin(answer, dest)
        dest.chmod(0o600)
    case = local_case(entry['packet']['path'])
    ties, raw = read(entry['tie']['path']), read(entry['archive']['path'])
    assert case.n == 29 and case.readers == [29 * x // 27 for x in range(27)]
    assert ties['ciphertext_sha256'] == text_hash(case.ciphertext)
    assert ties['lengths'] == list(map(len, case.ciphertext))
    assert sum(x is not None for b in case.crib for x in b) == 360
    groups = ties['nonsingleton_classes']
    if not trimmed:
        assert groups == [g for g in raw['groups'] if len(g) > 1]
    assert raw['repairs'] and len(raw['repairs']) == raw['status']['alternatives']
    canonical_repairs = json.dumps(raw['repairs'], sort_keys=True, separators=(',', ':')).encode()
    assert sha256(canonical_repairs).hexdigest() == raw['status']['alternatives_sha256']
    classes = partition_spec(groups, background, raw['windows'])
    output = WORK / 'inputs' / f'{stem}.classes.json'
    write(output, classes)
    entry.update(classes=pin(output), window_count=len(raw['windows']), repair_count=len(raw['repairs']),
                 repair_enumeration=raw['status']['enumeration'])
    return entry


def prepare():
    from pysolvers import __file__ as native

    tracked = [git_pin(path) for path in (
        DEV / 'PINS.json', DEV / 'STAGE1.json', DEV / 'STAGE2.json',
        CORE / 'PINS.json', CORE / 'STAGE0.json', CORE / 'STAGE1.json', PREVIOUS)]
    prior = read(DEV / 'PINS.json')['solver']
    assert SEED == prior['native_seed'] == 1409
    deps = [verify(item) for field in ('dependencies', 'archives') for item in prior[field]]
    deps.extend(verify(prior[key]) for key in ('pins', 'actual_python', 'geometry', 'oracle_ties'))
    assert any(Path(row['path']).resolve() == Path(native).resolve() for row in deps)
    deps.append(git_pin(Path('scripts/tc1549_worker.py')))
    assets = [copy_pin(asset, WORK / 'assets' / Path(asset['path']).name) for asset in prior['assets']]
    geometry = read(prior['geometry']['path'])
    background = [c for c in closure(geometry['lengths'], geometry['S3']['fixed_background']) if len(c) > 1]
    assert len(pairs(background)) == 257
    archived = read(DEV / 'STAGE1.json')
    inputs = {}
    for stem in (*PLANTS, NULL):
        tag = stem.split('-')[0]
        source = prior['plants'][f'{tag}-360']
        row = archived['shuffles'][tag] if stem == NULL else archived['plants'][tag]
        packet = row['shuffle']['packet'] if stem == NULL else source['packet']
        key = None if stem == NULL else prior['answers'][tag]
        inputs[stem] = prepare_case(
            stem, packet, source['root'], row['tie_file'], row['blind_raw'], background, key)
    receipt = dict(cases=inputs, hard_background=background, oracle_partition=prior['oracle_ties'],
                   tracked=tracked, dependencies=deps, assets=assets, seed=SEED)
    write(OUT / 'PINS.json', receipt)
    return receipt


def stage0():
    end = read(START)['stage0_awake_deadline']
    assert awake() < end
    checkpoint('STAGE0_START', status='RUNNING')
    spec = prepare()
    timings, checks = {}, {}
    for stem in ('toy', *spec['cases']):
        output = WORK / 'outputs' / f'{stem}.check.json'
        args = ['toy'] if stem == 'toy' else ['formula', stem]
        timings[stem] = checked(f'check-{stem}', 120, [CHECKS, *args, output], end)
        checks[stem] = read(output)
    blind = read(DEV / 'STAGE2.json')['runs']
    oracle = read(CORE / 'STAGE0.json')['checks']
    for stem in spec['cases']:
        assert checks[stem]['all_on']['counts'] == blind[stem]['initial_cnf']
        if stem != NULL:
            tag = stem.removesuffix('-360')
            assert checks[stem]['oracle_hard']['counts'] == oracle[f'{tag}-core']['counts']
    checkpoint('STAGE0', status='PASS', checks=checks, timings=timings, pins=pin(OUT / 'PINS.json'))


def verify_case(entry):
    for field in ('packet', 'root', 'tie', 'archive', 'classes'):
        verify(entry[field])


def search_job(stem, cap, entry, *, pilot=False):
    verify_case(entry)
    name = 'pilot-en1' if pilot else stem
    output = WORK / 'outputs' / f'{name}.json'
    journal = WORK / 'outputs' / f'{name}.retractions.json'
    assert not output.exists() and not journal.exists()
    command = lambda t: [
        SOLVER, *(entry[field]['path'] for field in ('packet', 'root', 'classes')), output, journal,
        t + cap - .8, t, 'pilot' if pilot else 'decode']
    return (name, cap, command), output, journal


def collect_search(output, journal, timing):
    trace = read(journal) if journal.exists() else {}
    progress = snapshot_progress(output) if output.exists() else None
    return dict(timing=timing, trace=trace, snapshot=pin(output) if output.exists() else None,
                solver_progress=progress, retraction_log=pin(journal) if journal.exists() else None)


def snapshot_progress(output):
    row = read(output)
    return dict(status=row['status'], build_seconds=row['build_and_root_seconds'],
                elapsed_seconds=row['elapsed'], sat=row['sat'], certificates=len(row['certificates']))


def stage1():
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    checkpoint('STAGE1_START', status='RUNNING')
    job, output, journal = search_job('en1-360', 600, read(OUT / 'PINS.json')['cases']['en1-360'], pilot=True)
    run = collect_search(output, journal, child(*job, deadline() - 150))
    trace, timing = run['trace'], run['timing']
    events = trace.get('events', [])
    if timing['watchdog'] == 'memory' or (timing['returncode'] and timing['watchdog'] != 'time'):
        verdict = 'SOLVER_ERROR'
    elif not events:
        verdict = 'SOFT-STALLS'
    elif trace.get('projection_seconds') is not None and trace['projection_seconds'] > 600:
        verdict = 'SOFT-STALLS'
    else:
        verdict = 'CONTINUE'
    checkpoint('STAGE1', status=verdict, pilot=run, retractions=len(events),
               first_failed_seconds=events[0]['seconds'] if events else None, stage2_admitted=verdict == 'CONTINUE')


def grade_search(stem, entry, run):
    import ag1539_grade as grade

    grade.WORK = WORK
    grade.OUT = OUT
    grade.SHUFFLE = NULL
    timing, trace = run['timing'], run['trace']
    answer = entry.get('answer')
    if not run['snapshot'] or not trace:
        return dict(run, evaluable=False, hit=False, wrong_pick=False, shuffle_silent=None)
    dropped = {event['index'] for event in trace['events']}
    kept = [row['cells'] if row['index'] not in dropped else [row['cells'][0], *row['hard_members']]
            for row in read(entry['classes']['path'])]
    with (patch.object(grade, 'load_case', local_case),
          patch.object(grade, 'packet', lambda _: Path(entry['packet']['path'])),
          patch.object(grade, 'answer', lambda _: Path(answer['path']))):
        selected = grade.select(stem, stem, grade.EAGER, timing)
        stats, pool, chosen = selected
        assert all(matches(row['witness']['plaintext'], kept) for row in pool)
        seal_path = WORK / 'outputs' / f'{stem}.selection.json'
        write(seal_path, stats)
        if answer:
            verify(answer)
        result = grade.grade(selected)
        result['selection_receipt'] = pin(seal_path)
        if answer and chosen:
            case = local_case(entry['packet']['path'])
            witness = replay(case.packet(), chosen['witness'])
            planted = replay(case.packet(), read(answer['path']))
            residual = [idx for idx, (a, b) in enumerate(zip(planted, witness, strict=True)) if a != b]
            assert witness == chosen['flat'] and result['C1_correct'] == 1027 - len(residual)
            result.update(residual_positions=residual, certified_equivalent=True, exact_messages=9)
        if not answer:
            result['shuffle_silent'] = bool(result['shuffle_silent'] and result['readable_pool'] == 0)
    return dict(run, **result)


def finish_case(stem, entry, run):
    config = WORK / 'inputs' / f'{stem}.audit.json'
    write(config, entry)
    run_file = WORK / 'outputs' / f'{stem}.run.json'
    write(run_file, run)
    grade_output = WORK / 'outputs' / f'{stem}.grade.json'
    grade_timing = checked(f'grade-{stem}', 120, [
        DRIVER, 'grade', stem, config, run_file, grade_output], deadline() - 120)
    graded = read(grade_output)
    graded['grade_timing'] = grade_timing
    if run['retraction_log']:
        output = WORK / 'outputs' / f'{stem}.audit.json'
        graded['audit_timing'] = checked(f'audit-{stem}', 90, [
            CHECKS, 'audit', config, run['retraction_log']['path'], output], deadline() - 120)
        graded['audit'] = read(output)
    return graded


def run_batch(cases, inputs):
    prepared = {stem: search_job(stem, cap, inputs[stem]) for stem, cap in cases}
    timings = children([data[0] for data in prepared.values()], deadline() - 150)
    for stem, (_, output, journal) in prepared.items():
        run = collect_search(output, journal, timings[stem])
        yield stem, finish_case(stem, inputs[stem], run)


def stage2():
    if not read(OUT / 'STAGE1.json')['stage2_admitted']:
        checkpoint('STAGE2', status='SKIPPED', reason='The Stage 1 stopping rule holds the decode panel and shuffle.',
                   reads=None, wrong_picks=None, shuffle_silent=None)
        return
    frozen = [git_pin(path) for path in (OUT / 'PLAN.md', OUT / 'PINS.json', OUT / 'STAGE0.json',
                                         OUT / 'STAGE1.json', SOLVER, DRIVER, CHECKS)]
    spec = read(OUT / 'PINS.json')
    for path in spec['dependencies'] + spec['assets'] + spec['tracked']:
        verify(path)
    checkpoint('STAGE2_START', status='RUNNING', frozen=frozen)
    runs, skipped = {}, {}
    for stems, cap in [(PLANTS[:2], 1200), (PLANTS[2:], 1200), ((NULL,), 900)]:
        if awake() + cap + 240 > deadline() or shutil.disk_usage(WORK).free < 6 * GIB:
            for stem in stems:
                skipped[stem] = 'Insufficient awake time or disk space for a full child and closeout'
            continue
        for stem, run in run_batch([(stem, cap) for stem in stems], spec['cases']):
            runs[stem] = run
            checkpoint(stem.upper(), **run)
    reads = sum(row['hit'] for row in runs.values())
    wrong = sum(row['wrong_pick'] for row in runs.values())
    silent = runs.get(NULL, {}).get('shuffle_silent')
    complete = all(runs.get(tag, {}).get('evaluable') for tag in PLANTS)
    verdict = ('SOFT-POISONS' if wrong else 'INCOMPLETE' if not complete else
               'SOFT-FAILS' if reads == 0 else 'SOFT-HELPS' if reads < 3 else
               'SOFT-KEEPS' if silent else 'CONTROL_UNCONFIRMED')
    checkpoint('STAGE2', status='COMPLETE' if complete and silent else 'CONTROL_UNCONFIRMED',
               verdict=verdict, reads=reads, wrong_picks=wrong, silent_shuffle=silent,
               skipped=skipped, runs=runs)


def stage3():
    if not read(OUT / 'STAGE1.json')['stage2_admitted']:
        checkpoint('STAGE3', status='SKIPPED', reason='The Stage 1 stopping rule holds the fresh trimmed EN1 run.')
        return
    checkpoint('STAGE3_START', status='CHECKING')
    if awake() + 1440 > deadline():
        checkpoint('STAGE3', status='SKIPPED', reason='Insufficient awake time for the full cap and closeout')
        return
    if shutil.disk_usage(WORK).free < 6 * GIB:
        checkpoint('STAGE3', status='SKIPPED', reason='Free disk is below the 6 GiB launch floor')
        return
    published = subprocess.run(['git', 'cat-file', '-e', 'origin/main:notes/TIETRIM360_20261121.md'],
                               timeout=15, capture_output=True)
    if published.returncode:
        checkpoint('STAGE3', status='SKIPPED', reason='Step 1554 note is absent on origin/main')
        return
    try:
        ref = subprocess.check_output(['git', 'show', f'origin/main:{TRIM}/STAGE2.json'], timeout=15)
        cohort = subprocess.check_output(['git', 'show', f'origin/main:{TRIM}/COHORT.json'], timeout=15)
    except subprocess.CalledProcessError:
        checkpoint('STAGE3', status='SKIPPED', reason='Step 1554 has no published Stage 2 or cohort receipt')
        return
    frozen = json.loads(ref)['plants']['en1']
    source = json.loads(cohort)['plants']['en1']
    tie = frozen.get('trimmed_tie_file')
    if not tie or not (LANE3 / tie['path']).is_file():
        checkpoint('STAGE3', status='SKIPPED', reason='Published fresh EN1 trim file is absent in lane 3')
        return
    assert Path(tie['path']).parent == Path('generated/tt1554/ties')
    if pin(LANE3 / tie['path'])['sha256'] != tie['sha256']:
        checkpoint('STAGE3', status='SKIPPED', reason='Lane-3 fresh EN1 trim file fails the published hash')
        return
    background = read(OUT / 'PINS.json')['hard_background']
    stem = 'trim-en1-360'
    entry = prepare_case(stem, source['packet'], source['root'], tie, frozen['raw'], background,
                         source['answer'], trimmed=True)
    [(_, run)] = run_batch([(stem, 1200)], {stem: entry})
    assert run['audit']['wrong_before'] == 1
    removed = run['audit']['wrong_left'] == 0
    checkpoint('STAGE3', status='COMPLETE', source_stage2_sha256=sha256(ref).hexdigest(), files=entry,
               interior_wrong_pair_retracted=removed, run=run)


if __name__ == '__main__':
    configure()
    action, *args = sys.argv[1:]
    if action == 'grade':
        stem, entry, run, output = args
        write(output, grade_search(stem, read(entry), read(run)))
        sys.exit(0)
    assert not args
    try:
        {'0': stage0, '1': stage1, '2': stage2, '3': stage3}[action]()
    except Exception as error:
        checkpoint(f'STAGE{action}_FAILURE', status='ERROR', error=str(error))
        raise
