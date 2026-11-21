"""Run the SOFTTIE360 preflight under a bounded macOS child watchdog."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import ctypes
import os
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
LANE3 = ROOT.with_name('NoitaEyePuzzle-lane3')
WORK = ROOT / 'generated/st1555'
OUT = ROOT / 'results/softtie360_1555_20261121'
DEV = ROOT / 'results/tieblind360_1553_20261121'
CORE = ROOT / 'results/tiecore360_1549_20261121'
GEOMETRY = ROOT / 'results/eyegeom_1279_20261110/EYE_GEOMETRY.json'
PYTHON = Path.home() / 'eyeloop/venv/bin/python'
WORKER = ROOT / 'scripts/st1555_checks.py'
PLANTS = ('en0', 'en1', 'fi1', 'fi0')
NULL = 'en0-360-shuffle'
GIB = 1 << 30

from sc1409_replay_io import pin, read, verify, write


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def configure():
    for folder in ('tmp', 'cache', 'inputs', 'outputs', 'windows', 'replay'):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    (WORK / '.gitignore').write_text('*\n')
    for key in ('TMPDIR', 'TMP', 'TEMP'):
        os.environ[key] = str(WORK / 'tmp')
    for key in ('XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX', 'CLANG_MODULE_CACHE_PATH'):
        os.environ[key] = str(WORK / 'cache')
    for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
                'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
                'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
        os.environ[key] = '1'
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    sys.dont_write_bytecode = True
    assert ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0) == 0


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / 'START.json')['awake_clock']
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_seconds=round(12600 - elapsed, 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f'{name}.json', row)
    print(name, row.get('status', ''), row['awake_seconds'], flush=True)


def child(label, cap, command, deadline):
    from cn1420_run import resident

    command = list(map(str, command))
    free = shutil.disk_usage(WORK).free
    start = awake()
    assert free >= 6 * GIB and start + cap <= deadline, (label, free, deadline - start)
    log = WORK / 'tmp' / f'{label}.log'
    peak, watchdog = 0, None
    with log.open('w') as stream:
        proc = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                peak = max(peak, resident(proc.pid))
                waited, status, metrics = os.wait4(proc.pid, os.WNOHANG)
                if waited:
                    break
                if peak >= 4 * GIB or awake() >= start + cap:
                    watchdog = 'memory' if peak >= 4 * GIB else 'time'
                    proc.kill()
                    _, status, metrics = os.wait4(proc.pid, 0)
                    break
                time.sleep(.25)
            proc.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if proc.returncode is None:
                proc.kill()
                proc.wait()
    peak = max(peak, metrics.ru_maxrss)
    result = dict(command=command, awake_seconds=round(awake() - start, 3),
                  cap_seconds=cap, free_bytes_before=free, peak_rss_bytes=peak,
                  watchdog='memory' if peak >= 4 * GIB else watchdog,
                  returncode=proc.returncode, reaped=True, log=pin(log))
    write(WORK / 'outputs' / f'{label}.timing.json', result)
    assert not result['returncode'] and not result['watchdog'], (result, log.read_text()[-2500:])
    return result


def git_pin(path, revision):
    relative = path.relative_to(ROOT)
    blob = subprocess.check_output(['git', 'show', f'{revision}:{relative}'], timeout=15)
    record = pin(relative)
    assert record['sha256'] == sha256(blob).hexdigest(), path
    return record


def inputs():
    import pysolvers
    from sc1409_sat import SEED

    dev_pin = git_pin(DEV / 'PINS.json', '109543730')
    prior = read(DEV / 'PINS.json')
    solver, pipeline = prior['solver'], prior['pipeline']
    assert SEED == solver['native_seed'] == 1409
    assert Path(pysolvers.__file__).resolve() in {
        Path(record['path']).resolve() for record in solver['dependencies']}
    pinned = [verify(record) for field in ('dependencies', 'archives', 'historical')
              for record in solver[field]]
    pinned.extend(verify(solver[key]) for key in ('pins', 'actual_python', 'geometry',
                                                  'oracle_ties', 'original_plants', 'comparison'))
    pinned.extend(verify(item) for item in [pipeline['protocol'], *pipeline['source'],
                                            *pipeline['predecessors']])
    # The old verifier is a historical harness. The runtime uses the pinned
    # pipeline sources above and never accesses the historical verifier inputs.
    protocol = read(ROOT / pipeline['protocol']['path'])
    verifier = next(item for item in protocol['code_pins']
                    if item['path'] == 'scripts/tk1310_verify.py')
    history = subprocess.check_output(['git', 'log', '-1', '--format=%H', '--',
                                       pipeline['protocol']['path']], text=True, timeout=15).strip()
    archived_verifier = subprocess.check_output(['git', 'show', f"{history}:{verifier['path']}"],
                                                timeout=15)
    verifier_hash_matched = (sha256(archived_verifier).hexdigest() == verifier['sha256'])
    pinned.append(git_pin(DEV / 'STAGE1.json', '109543730'))
    stage = read(DEV / 'STAGE1.json')
    assets = [verify(dict(record, path=str(LANE3 / record['path'])))
              for record in solver['assets']]
    plants = {}
    for label in PLANTS:
        stem = f'{label}-360'
        archive = git_pin(DEV / f'BLIND_{label}.json', '109543730')
        spec = solver['plants'][stem]
        row = {key: verify(dict(record, path=str(LANE3 / record['path'])))
               for key, record in spec.items()}
        row['tie'] = verify(dict(archive, path=str(LANE3 / 'generated/tb1553/ties' / f'{stem}.json')))
        answer = solver['answers'][label]
        row['answer'] = verify(dict(answer, path=str(LANE3 / answer['path'])))
        plants[stem] = row
    shuffle = stage['shuffles']['en0']
    shuffle_packet = shuffle['shuffle']['packet']
    shuffle_tie = shuffle['tie_file']
    plants[NULL] = dict(packet=verify(dict(shuffle_packet, path=str(LANE3 / shuffle_packet['path']))),
                        root=plants['en0-360']['root'],
                        tie=verify(dict(shuffle_tie, path=str(LANE3 / shuffle_tie['path']))))
    spec = dict(seed=SEED, previous_pins=dev_pin, verified=pinned, assets=assets, cases=plants,
                verifier=dict(archived=verifier, historical_commit=history,
                              historical_match=verifier_hash_matched,
                              current=pin(verifier['path'])))
    write(OUT / 'PINS.json', spec)
    return spec


def stage0():
    deadline = read(OUT / 'START.json')['awake_clock'] + 1800
    assert awake() < deadline
    checkpoint('STAGE0_START', status='RUNNING')
    spec = inputs()
    sandbox = WORK / 'replay'
    for relative in ('scripts/tk1310_common.py', 'scripts/eg1279_priors.py', GEOMETRY.relative_to(ROOT)):
        dest = sandbox / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, dest)
        assert pin(dest)['sha256'] == pin(ROOT / relative)['sha256']
    native = sandbox / 'generated/tk1310'
    native.mkdir(parents=True, exist_ok=True)
    timings = {}
    for tag in ('detect', 'oracle'):
        timings[f'build-{tag}'] = child(f'build-{tag}', 60,
            ['clang++', '-O3', '-std=c++17', '-dynamiclib', ROOT / f'scripts/tk1310_{tag}.cpp',
             '-o', native / f'{tag}.dylib'], deadline)

    from cl1466_engine import load_case
    from sc1409_replay_io import text_hash

    for label, row in spec['cases'].items():
        case = load_case(row['packet']['path'])
        assert (case.n, case.a, case.readers) == (29, 27, [29 * x // 27 for x in range(27)])
        assert sum(x is not None for line in case.crib for x in line) == 360
        assert text_hash(case.ciphertext) == read(row['tie']['path'])['ciphertext_sha256']
        cipher = WORK / 'inputs' / f'{label}.cipher.json'
        write(cipher, case.ciphertext)
        timings[f'{label}-blind'] = child(f'{label}-blind', 90,
            [PYTHON, '-B', WORKER, 'blind', cipher, WORK / 'windows' / f'{label}.json', row['tie']['path']],
            deadline)
    timings['toy'] = child('toy', 40,
        [PYTHON, '-B', WORKER, 'toy', WORK / 'outputs/toy.json'], deadline)
    for label in spec['cases']:
        timings[f'{label}-formulas'] = child(f'{label}-formulas', 130,
            [PYTHON, '-B', WORKER, 'formula', label, WORK / 'outputs' / f'{label}.formula.json'], deadline)
    summarize(timings, spec)


def summarize(timings, spec):
    native = WORK / 'replay/generated/tk1310'
    formulas = {label: read(WORK / 'outputs' / f'{label}.formula.json') for label in spec['cases']}
    windows = {}
    for label in spec['cases']:
        path = WORK / 'windows' / f'{label}.json'
        row = read(path)
        windows[label] = {key: value for key, value in row.items()
                          if key not in {'window_pairs', 'background', 'archived_classes'}}
        windows[label]['file'] = pin(path)
    valid = all(row['frozen_partition_match'] and row['direct_closure_match'] for row in windows.values())
    valid &= all(row['all_on_matches_hard_blind'] and row['all_off_matches_untied'] for row in formulas.values())
    checkpoint('STAGE0', status='PASS' if valid else 'FAILED_CONTROL', windows=windows,
               formulas=formulas, toy=read(WORK / 'outputs/toy.json'), timings=timings,
               binaries={tag: pin(native / f'{tag}.dylib') for tag in ('detect', 'oracle')},
               stage1_admitted=valid)


def explain_en0():
    """Record the archived path obstruction without another solver call."""
    deadline = read(OUT / 'START.json')['awake_clock'] + 1800
    output = WORK / 'outputs/en0-archived-closure.json'
    timing = child('en0-archived-closure', 45,
                   [PYTHON, '-B', WORKER, 'archived-closure', 'en0-360', output], deadline)
    checkpoint('EN0_ARCHIVED_CLOSURE', status='REPRODUCED', timing=timing, **read(output))


if __name__ == '__main__':
    configure()
    if sys.argv[1:] == ['explain-en0']:
        explain_en0()
    else:
        assert not sys.argv[1:]
        stage0()
