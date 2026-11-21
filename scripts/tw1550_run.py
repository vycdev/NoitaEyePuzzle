"""Run the opened Noita practice-puzzle wall test under one awake-time limit."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace
import json
import os
import shutil
import subprocess
import sys

# Configure numerical libraries before importing any of the frozen modules.
for variable in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'MKL_NUM_THREADS',
                 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS', 'RAYON_NUM_THREADS'):
    os.environ[variable] = '1'

import ag1539_grade as grading
import ag1539_run as harness
from cl1466_engine import load_case
from ct1544_worker import matches
from ds1484_packets import replay
from nm1399_run import physical
from sc1409_replay_io import pin, read, text_hash, verify, write

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'generated/tw1550'
INPUTS = WORK / 'inputs'
RECORDS = INPUTS / 'records'
ORIGINAL = INPUTS / 'solver'
SOLVER = WORK / 'solver'
OUT = ROOT / 'results/tiewall360_1550_20261121'
ARCHIVE = 'results/eyegate360_1547_20261121/replacement'
PLAN = OUT / 'PLAN.md'
START = WORK / 'start.json'
PLANTS = ('en0', 'fi0')
TIE_FILES = {'full': 'TIES.json', 'core': 'CORE_TIES.json'}
TERMINAL = {'UNSAT_ROOT', 'UNSAT', 'EXHAUSTED', 'CAPPED', 'TEXT_LIMIT'}
HARD, PREFLIGHT, CAP, PILOT, RESERVE = 14400, 2100, 4200, 400, 300
awake, utc = harness.awake, harness.utc


def git_bytes(revision, name):
    return subprocess.check_output(['git', 'show', f'{revision}:{name}'], cwd=ROOT)


def base_time():
    return read(START)['awake_ns'] / 1e9


def checkpoint(name, **fields):
    elapsed = awake() - base_time()
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_seconds=round(HARD - elapsed, 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f'{name}.json', row)
    print(name, row.get('status'), row['awake_seconds'], flush=True)
    return row


def configure():
    os.chdir(ROOT)
    harness.WORK, harness.OUT = WORK, OUT
    harness.configure()
    for directory in ('inputs', 'certificates', 'outputs'):
        (SOLVER / directory).mkdir(exist_ok=True)


def relname(path):
    return str(Path(path).relative_to(ROOT))


def receipt(path):
    return dict(pin(path), path=relname(path))


def check_file(path, expected):
    data = pin(path)
    assert data['sha256'] == expected['sha256'] and data['bytes'] == expected['bytes'], path


def verify_inputs():
    import pysolvers
    from sc1409_sat import SEED

    spec = read(RECORDS / 'PINS.json')
    initial = read(RECORDS / 'FREEZE_READY.json')
    early_bytes = git_bytes('e458c457d', f'{ARCHIVE}/PINS.json')
    assert sha256(early_bytes).hexdigest() == initial['pins']['sha256']
    assert sha256(git_bytes('e458c457d', f'{ARCHIVE}/PLAN.md')).hexdigest() == initial['plan']['sha256']
    early = json.loads(early_bytes)
    assert {key: x for key, x in early.items() if key != 'adapter_imports'} == {
        key: x for key, x in spec.items() if key != 'adapter_imports'}
    assert (RECORDS / 'PINS.json').read_bytes() == git_bytes('f04e7cc6a', f'{ARCHIVE}/PINS.json')
    assert (RECORDS / 'PLAN.md').read_bytes() == git_bytes('f04e7cc6a', f'{ARCHIVE}/PLAN.md')
    assert (RECORDS / 'INPUTS.json').read_bytes() == git_bytes('bd4336cd6', f'{ARCHIVE}/INPUTS.json')
    assert (RECORDS / 'STAGE1_SEAL.json').read_bytes() == git_bytes('e04ecee5d', f'{ARCHIVE}/STAGE1_SEAL.json')
    assert (spec['cadical_seed'], spec['distinct_text_cap'], spec['snapshot_reserve_seconds']) == (1409, 400, .8)
    assert SEED == 1409 and grading.MINIMUM == 1007 and grading.FLOOR == -2.46
    assert (spec['revision'], grading.EAGER) == ('bc9655da8ee3648ebab0106da239c1e366ccc0c1', 'E+P')
    assert grading.c1.GUARDS.resolve() == ROOT / spec['C1_guard']['path']

    dependencies = {item['path']: item for key in ('dependencies', 'adapter_imports', 'archived_direct_pins')
                    for item in spec[key]}
    for path, item in dependencies.items():
        check_file(ROOT / path, item)
    for module_path in (pysolvers.__file__, sys.executable):
        assert str(Path(module_path).resolve()) in dependencies
    for file_name in ('eg1547_run.py', 'eg1547_checks.py'):
        check_file(RECORDS / file_name, dependencies[f'scripts/{file_name}'])
    for asset in spec['assets']:
        check_file(ORIGINAL / 'assets' / Path(asset['path']).name, asset)
    for script in spec['solver_scripts']:
        check_file(ORIGINAL / script, dependencies[script])
    check_file(ORIGINAL / 'TIES.json', spec['tie_map'])
    check_file(ROOT / spec['C1_guard']['path'], spec['C1_guard'])
    manifest = read(INPUTS / 'MANIFEST.json')
    for name, entry in manifest.items():
        check_file(INPUTS / name, entry)
    core_path = 'results/tiecore_1310_20261111/TIE_CORE.json'
    assert (RECORDS / 'TIE_CORE.json').read_bytes() == git_bytes('1dc36f52e', core_path)
    return manifest, spec, dependencies


def pairs(classes):
    return {tuple(sorted(map(tuple, pair))) for group in classes for pair in combinations(group, 2)}


def prepare():
    manifest, spec, dependencies = verify_inputs()
    for name in ('scripts', 'assets', 'TIES.json'):
        target = SOLVER / name
        if not target.is_symlink():
            if target.is_dir():
                target.rmdir()
            target.symlink_to(ORIGINAL / name)

    full = read(ORIGINAL / 'TIES.json')
    core = read(RECORDS / 'TIE_CORE.json')
    assert core['lengths'] == full['lengths'] and sum(core['lengths']) == 1027
    assert core['coordinates'] == 'zero-based body clocks, published marker removed'
    assert sorted(map(tuple, (p for group in core['classes'] for p in group))) == [
        (b, i) for b, length in enumerate(core['lengths']) for i in range(length)]
    core_groups = sorted(group for group in core['classes'] if len(group) > 1)
    full_pairs, core_pairs = pairs(full['nonsingleton_classes']), pairs(core_groups)
    assert (len(full_pairs), len(core_pairs), len(core_groups)) == (793, 641, 133)
    assert core_pairs < full_pairs
    write(SOLVER / 'CORE_TIES.json', dict(nonsingleton_classes=core_groups,
                                        lengths=core['lengths'], source=receipt(RECORDS / 'TIE_CORE.json')))
    original_paths = manifest['solver/inputs/en0.txt']['source']
    marker = str(Path(original_paths).parents[1] / 'assets') + '/'
    packet_pins = {}
    for label in (*PLANTS, 'en1', 'en0-shuffle'):
        packet = ORIGINAL / 'inputs' / f'{label}.txt'
        destination = SOLVER / 'inputs' / packet.name
        raw = packet.read_text()
        assert raw.count(marker) == 2
        destination.write_text(raw.replace(marker, str(SOLVER / 'assets') + '/'))
        root = SOLVER / 'inputs' / f'{label}.root.json'
        if not root.is_symlink():
            root.symlink_to(ORIGINAL / 'inputs' / root.name)
        packet_pins[label] = dict(packet=receipt(destination), root=receipt(root))

    write(OUT / 'INPUT_PINS.json', dict(
        capture=manifest, packets=packet_pins, full_ties=receipt(SOLVER / 'TIES.json'),
        core_ties=receipt(SOLVER / 'CORE_TIES.json'),
        full_pairs=len(full_pairs), core_pairs=len(core_pairs), branch_only_pairs=len(full_pairs - core_pairs),
        freeze_git={'initial': 'e458c457d', 'preflight_correction': 'f04e7cc6a',
                    'input_seal': 'bd4336cd6', 'output_seal': 'e04ecee5d'},
        worker=dependencies['scripts/ct1544_worker.py'], engine=dependencies['scripts/kn25_1493_eager.py'],
        gate_controller=dependencies['scripts/eg1547_run.py'], watchdog=dependencies['scripts/ag1539_run.py'],
        selector=dependencies['scripts/pf1474_select.py'], grader=dependencies['scripts/ag1539_grade.py'],
        seed=spec['cadical_seed'], text_limit=spec['distinct_text_cap'],
        snapshot_reserve_seconds=spec['snapshot_reserve_seconds']))


def control_job(name, *args):
    output = WORK / 'outputs' / f'{name}.json'
    args = ('/usr/bin/env', '-C', SOLVER, 'PYTHONPATH=scripts', sys.executable, '-B',
            ROOT / 'scripts/tw1550_checks.py', args[0], output, *args[1:])
    return harness.Job(name, 150, tuple(map(str, args)))


def run_jobs(jobs, end, *, checks=False):
    rows = harness.run_jobs(jobs, end, resume_checks=checks)
    for name, row in rows.items():
        assert row['reaped']
        if (row['returncode'] != 0 and row['watchdog'] is None) or (checks and row['watchdog']):
            log = Path(row['log']['path']).read_text(errors='replace')
            raise RuntimeError(f'{name} failed ({row["returncode"]}, {row["watchdog"]}): {log[-3000:]}')
    return rows


def start_checks():
    end = base_time() + PREFLIGHT
    assert awake() < end
    checkpoint('START', status='RUNNING', **{'start_utc': read(START)['utc'],
               'start_free_bytes': read(START)['free_bytes'], 'hard_awake_seconds': HARD})
    checkpoint('STAGE0_START', status='RUNNING', awake_deadline=end)
    prepare()
    jobs = [control_job(f'check-{plant}-{arm}', 'formula', plant, arm)
            for plant in (*PLANTS, 'en1') for arm in TIE_FILES]
    jobs.append(control_job('check-roundtrip', 'roundtrip'))
    timings = run_jobs(jobs, end, checks=True)
    checks = {job.name: read(WORK / 'outputs' / f'{job.name}.json') for job in jobs}
    write(OUT / 'STAGE0_CHECKS.json', dict(checks=checks, timings=timings))
    checkpoint('STAGE0_CHECKS_DONE', status='PASS')


def search_job(label, arm, cap, name):
    def command(began):
        return list(map(str, ('/usr/bin/env', '-C', SOLVER, sys.executable, '-B',
                              'scripts/ct1544_worker.py', 'solve', f'inputs/{label}.txt',
                              f'inputs/{label}.root.json', f'outputs/{name}.json',
                              began + cap - .8, began, TIE_FILES[arm])))
    return SimpleNamespace(name=name, cap=cap, command=command)


def grade(label, arm, job, timing):
    grading.WORK = SOLVER
    stats, pool, chosen = grading.select(job.name, label, grading.EAGER, timing)
    snapshot = read(stats['solver_snapshot']['path']) if stats['solver_snapshot'] else {}
    groups = read(SOLVER / TIE_FILES[arm])['nonsingleton_classes']
    assert all(matches(row['witness']['plaintext'], groups) for row in pool)
    row = dict(stats, ties=arm, evaluable=bool(snapshot and stats['status'] in TERMINAL),
               initial_cnf=snapshot.get('initial_cnf'), tie_clauses=snapshot.get('initial_families', {}).get('copy_ties'),
               solver_conflicts=snapshot.get('sat', {}).get('conflicts'),
               best_correct=None, C1_correct=None, hit=False, wrong_pick=False, C1_equivalence=None,
               certificate_before_1500=stats['first_certificate_seconds'] is not None
               and stats['first_certificate_seconds'] < 1500)
    if label == 'en0-shuffle':
        row.update(silent=row['evaluable'] and chosen is None, wrong_pick=chosen is not None)
        return row

    case = load_case(grading.packet(label))
    planted = read(INPUTS / 'answers' / f'{label}.json')
    assert matches(planted['plaintext'], groups)
    reference = replay(case.packet(), planted)
    physical(case.packet(), planted, planted['plaintext'], case.names, case.moves)

    def residuals(flat):
        return [i for i, (a, b) in enumerate(zip(flat, reference, strict=True)) if a != b]

    row['best_correct'] = max((1027 - len(residuals(item['flat'])) for item in pool), default=None)
    if chosen:
        key = chosen['witness']
        flat = replay(case.packet(), key)
        physical(case.packet(), key, key['plaintext'], case.names, case.moves)
        assert flat == chosen['flat'] and text_hash(key['plaintext']) == stats['C1_pick_sha256']
        differences = residuals(flat)
        used = set(reference) | set(flat)
        changed = [i for i, (a, b) in enumerate(zip(planted['T'], key['T'], strict=True)) if a != b]
        correct = 1027 - len(differences)
        row.update(C1_correct=correct, hit=row['evaluable'] and correct >= grading.MINIMUM,
                   wrong_pick=correct < grading.MINIMUM,
                   C1_equivalence=dict(both_legal=True, both_satisfy_copy_ties=True, exact_messages=9,
                                       certified_residual_positions=differences,
                                       unused_move_rows=[i for i in changed if i not in used],
                                       used_move_rows=[i for i in changed if i in used],
                                       reset_changed=planted['q'] != key['q']))
    return row


def search_stage(name, cells, cap, end):
    assert awake() + cap + 1 < end
    checkpoint(f'{name}_START', status='RUNNING', cells=cells, cap_seconds=cap)
    jobs = [search_job(label, arm, cap, f'{name.lower()}-{arm}-{label}') for label, arm in cells]
    timings = run_jobs(jobs, end)
    runs = {(arm + '-' + label): grade(label, arm, job, timings[job.name])
            for (label, arm), job in zip(cells, jobs, strict=True)}
    return checkpoint(name, status='COMPLETE', runs=runs)


def pilot():
    required = read(OUT / 'STAGE0_CHECKS.json')
    assert len(required['checks']) == 7
    result = search_stage('PILOT', [('en1', 'full')], PILOT, base_time() + PREFLIGHT)
    run = result['runs']['full-en1']
    assert run['hit'] and run['C1_correct'] == 1027 and not run['wrong_pick']
    checkpoint('STAGE0', status='PASS', pilot=receipt(OUT / 'PILOT.json'),
               checks=receipt(OUT / 'STAGE0_CHECKS.json'))


def production():
    assert PLAN.read_bytes() == git_bytes('origin/main', relname(PLAN))
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    verify_inputs()
    for row in read(OUT / 'INPUT_PINS.json')['packets'].values():
        for info in row.values():
            verify(info)
    for key in ('full_ties', 'core_ties'):
        verify(read(OUT / 'INPUT_PINS.json')[key])
    end = base_time() + HARD - RESERVE
    full = search_stage('STAGE1', [(plant, 'full') for plant in PLANTS], CAP, end)['runs']
    first = 'fi0' if full['full-fi0']['hit'] and not full['full-en0']['hit'] else 'en0'
    second = next(plant for plant in PLANTS if plant != first)
    search_stage('STAGE2', [('en0-shuffle', 'full'), (first, 'core')], CAP, end)
    if awake() + CAP + 2 < end:
        search_stage('STAGE3', [(second, 'core')], CAP, end)
    else:
        checkpoint('STAGE3', status='DROPPED', reason='insufficient awake time for the frozen cap plus closeout',
                   missing=second, cap_seconds=CAP)


if __name__ == '__main__':
    configure()
    try:
        {'checks': start_checks, 'pilot': pilot, 'production': production}[sys.argv[1]]()
    except BaseException as error:
        checkpoint(f'{sys.argv[1].upper()}_ERROR', status='STOPPED',
                   error_type=type(error).__name__, detail=str(error))
        raise
