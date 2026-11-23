"""Run and checkpoint the bounded 29-card comparison and conditional 31-card pilot."""
from pathlib import Path
import os
import resource
import shutil
import signal
import subprocess
import sys
from time import sleep

from cf1583_worker import prefix_packet
from fm1577_common import GIB, LENGTHS, PYTHON, ROOT, awake, read, replay, utc, write
from gp1581_grade import grade_plant
from gp1581_runtime import pin, same_bytes
from lg1603_runtime import environment
from wd1579_run import resident

WORK = ROOT / 'generated/stagedmessages1645'
OUT = ROOT / 'results/stagedmessages31_1645_20261123'
LANE1 = ROOT.parent / 'NoitaEyePuzzle'
ARCHIVE = ROOT / 'results/freshgate960_1605_20261122'
FI1 = 'W4-29-FI1-floor'
FRESH = 'W4-31-EN1645-floor'
CUTS = [86, 89, 103, 88, 119, 108, 103, 104, 99]
NAMES = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
CAPS = {'eager': 300, 'staged': 300, 'pilot': 480, 'shuffle': 180}


def checkpoint(name, **parts):
    start = read(OUT / 'START.json')
    elapsed = awake() - start['start_awake']
    row = dict(utc=utc(), elapsed_awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(start['hard_awake_seconds']-elapsed, 3), **parts)
    write(OUT / f'{name}.json', row)
    print(name, row.get('status', ''), f'{elapsed:.2f}s', flush=True)
    return row


def deadline():
    start = read(OUT / 'START.json')
    return start['start_awake'] + start['hard_awake_seconds']


def check_disk():
    free = shutil.disk_usage(WORK).free
    if free < 6*GIB:
        raise OSError('Free disk is below the required 6 GiB')
    return free


def begin(name, **parts):
    if awake() >= deadline():
        raise TimeoutError('Measured awake deadline reached before ' + name)
    return checkpoint(f'{name}_START', status='RUNNING', free_bytes=check_disk(), **parts)


def env():
    result = environment()
    result.update({var: str(WORK / 'tmp') for var in ('TMPDIR', 'TMP', 'TEMP')})
    result.update({var: str(WORK / 'cache') for var in ('XDG_CACHE_HOME', 'CLANG_MODULE_CACHE_PATH',
                                                     'PYTHONPYCACHEPREFIX')})
    return result


def child(tag, script, stop, *args):
    free = check_disk()
    started, stamp = utc(), awake()
    output = WORK / 'outputs' / (tag+'.json')
    log = WORK / 'logs' / (tag+'.log')
    if stamp >= stop-.4:
        return dict(status='TIME_CAP', launched=False, awake_seconds=0, cpu_seconds=0), {}, output
    assert not output.exists() and not log.exists()
    command = [str(PYTHON), '-B', str(ROOT/'scripts'/script), str(output), str(stop), *map(str, args)]
    with log.open('x') as stream:
        worker = subprocess.Popen(command, env=env(), cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
    cap, peak, reaped = None, 0, False
    try:
        while True:
            pid, code, usage = os.wait4(worker.pid, os.WNOHANG)
            if pid:
                reaped = True
                break
            peak = max(peak, resident(worker.pid))
            if awake() >= stop or peak >= 4*GIB:
                cap = 'MEMORY_CAP' if peak >= 4*GIB else 'TIME_CAP'
                worker.kill()
                _, code, usage = os.wait4(worker.pid, 0)
                reaped = True
                break
            sleep(min(.15, max(.01, stop-awake())))
    finally:
        if not reaped:
            worker.kill()
            _, code, usage = os.wait4(worker.pid, 0)
        worker.returncode = os.waitstatus_to_exitcode(code)
    elapsed = awake()-stamp
    peak = max(peak, usage.ru_maxrss)
    raw = read(output) if output.exists() else {}
    status = ('MEMORY_CAP' if peak >= 4*GIB else cap
              or ('ERROR' if worker.returncode else raw.get('status', 'ERROR')))
    record = checkpoint('RUN_'+tag, status=status, started_utc=started, launched=True, reaped=True,
                        exit=worker.returncode, awake_seconds=round(elapsed, 6),
                        cpu_seconds=round(usage.ru_utime+usage.ru_stime, 6), free_disk_bytes=free,
                        peak_rss_bytes=peak, deadline_awake=stop, output=pin(output) if output.exists() else None)
    if status == 'ERROR':
        print(log.read_text()[-4000:], file=sys.stderr, flush=True)
    return record, raw, output


def verify(path, expected):
    got = pin(path)
    if not same_bytes(got, expected):
        raise ValueError(f'Published bytes differ for {got["path"]}')
    return got


def solver_packet(public, crib):
    assert public['copy_ties'] == [] and public['known_letter_masks']['899'] == CUTS
    assert sum(CUTS) == 899 and list(map(len, public['ciphertext'])) == list(LENGTHS)
    assert public['a'] == 27 and public['sites'] == [public['n']*x//27 for x in range(27)]
    assert all(len(row) == n and all(x is not None for x in row[:cut]) and all(x is None for x in row[cut:])
               for row, cut, n in zip(crib, CUTS, LENGTHS, strict=True))
    return dict(n=public['n'], a=public['a'], sites=public['sites'], names=[], moves=[],
                ciphertext=public['ciphertext'], crib=crib, lm='-', source_model='-')


def input_path(label, crop=False):
    return WORK / 'inputs' / (label + ('-prefix' if crop else '') + '.json')


def setup_fi():
    manifest = read(ARCHIVE / 'STAGE1.json')
    p, c, a = manifest['packets'][FI1], manifest['cribs']['899'][FI1], manifest['answers'][FI1]
    assert p['path'] == f'generated/fg1605/public/{FI1}.json'
    assert c['path'] == f'generated/fg1605/rungs/899/cribs/{FI1}.json'
    assert a['path'] == f'generated/fg1605/sealed/{FI1}.answer.json'
    public, wrapper, answer = [LANE1 / spec['path'] for spec in (p, c, a)]
    pinned = [verify(path, spec) for path, spec in ((public, p), (wrapper, c))]
    q = solver_packet(read(public), read(wrapper)['crib'])
    assert q['n'] == 29
    write(input_path(FI1), q)
    write(input_path(FI1, True), prefix_packet(q))
    return dict(packet=str(public), answer=str(answer), answer_commitment=a, input_pins=pinned)


def stock_pins(langs):
    pins = {spec['path']: spec for spec in read(ARCHIVE/'PINS.json')['files']}
    selected = [path for path in pins if path.startswith('scripts/') or path.endswith('GUARD_THRESHOLDS.json')
                or Path(path).name.startswith('pysolvers.')]
    rows = [verify(ROOT/path, pins[path]) for path in selected]
    for lang in langs:
        for stem in ('S', 'lm'):
            name = f'{stem}_{lang}.bin'
            path = f'generated/sf1593/assets/{name}'
            src = LANE1 / path
            verify(src, pins[path])
            dst = WORK / 'assets' / name
            shutil.copyfile(src, dst)
            rows.append(verify(dst, pins[path]))
    return rows


def preflight():
    begin('EXACTNESS')
    run, exact, _ = child('exactness', 'sm1645_checks.py', min(deadline(), awake()+120),
                          WORK/'tmp/exactness.drup')
    checkpoint('EXACTNESS', status=run['status'], details=exact)
    if run['status'] != 'PASS':
        return False
    begin('FREEZE')
    fi = setup_fi()
    dependencies = stock_pins(('fi', 'en'))
    generator = read(ARCHIVE/'GENERATOR.json')
    for spec in generator['files']:
        verify(ROOT/spec['path'], spec)
    source = read(ARCHIVE/'SOURCES.json')['books']['EN0']
    source_path = Path(source['body']['path'])
    assert source_path == LANE1/'generated/fg1605/sources/75438/body.txt'
    verify(source_path, source['body'])
    detector = LANE1/'generated/fg1605/cache/tk1310_detect.dylib'
    verify(detector, generator['detector']['build'])
    files = [ROOT/'scripts'/name for name in ('sm1645_run.py', 'sm1645_prefix.py', 'sm1645_ending.py',
                                               'sm1645_checks.py', 'sm1645_generate.py')]
    checkpoint('FREEZE', status='FROZEN', known_letters=sum(CUTS), known_by_body=dict(zip(NAMES, CUTS)),
               withheld_letters=sum(LENGTHS)-sum(CUTS), caps=CAPS, timed_dispatch_cap_seconds=1260,
               eager_start=list(range(1, 10)), staged_start=[5, 6, 8],
               activation='Add the first failed inactive crop in original message order after replaying all nine.',
               unassigned='Use the assigned edge in each one-hot matrix. All key entries must be resolved and legal.',
               comparison='Both C1 grades pass and staged time to verified prefix <= 0.75 * eager time.',
               refutation='Re-encode the active subset and validate a Glucose proof via MiniSAT RUP.',
               shuffle='Reuse and replay the verified crop key. Require completed UNSAT with zero legal endings.',
               language_source=source, detector=pin(detector), fi1=fi,
               files=list(map(pin, files+[input_path(FI1), input_path(FI1, True)])),
               inherited_dependencies=dependencies, generator_dependencies=generator['files'])
    return True


def prefix_summary(raw, start):
    fields = ('status', 'build_seconds', 'initial_cnf', 'current_cnf', 'sat', 'active',
              'solves', 'activations', 'refutation')
    return {key: raw.get(key) for key in fields} | dict(
        time_to_verified_seconds=round(raw['verified_at_awake']-start, 6) if raw.get('verified_at_awake') else None)


def search(tag, label, arm, language, cap, limit, prior=None):
    begin(tag.upper(), cards=29 if label == FI1 else 31, cap_seconds=cap)
    start = awake()
    stop = min(start+cap, deadline(), start+limit)
    prefix_run, ending_run, ending_path, ending, raw = None, None, None, {}, {}
    if prior is None:
        prefix_run, raw, prior = child(tag+'-prefix', 'sm1645_prefix.py', stop, input_path(label, True),
                                       arm, WORK/'tmp'/(tag+'.drup'))
        prefix = prefix_summary(raw, start)
    else:
        prefix = dict(status='REUSED_VERIFIED_CROP', time_to_verified_seconds=None)
    prefix_pass = (prefix_run is None or prefix_run['status'] == 'SAT') and awake() < stop
    if prefix_pass:
        cert = read(prior)['certificate']
        checked = replay(read(input_path(label, True)), cert, 'W4')
        assert checked == 9
        prefix['parent_replayed_crops'] = checked
        ending_run, ending, ending_path = child(tag+'-ending', 'sm1645_ending.py', stop,
                                                input_path(label), prior, WORK/'assets', language)
    status = (ending_run['status'] if ending_run is not None else
              prefix_run['status'] if prefix_run is not None else 'TIME_CAP')
    if status == 'SAT' or (status in {'C1_PICK', 'UNSAT', 'UNSAT_CHECKED'} and awake() > stop):
        status = 'TIME_CAP'
    view = {k: ending.get(k) for k in ('status', 'rule', 'endings_found', 'seed_legal', 'first_seconds',
                                       'exhausted', 'pool')}
    view['witness_present'] = ending.get('witness') is not None
    receipt = checkpoint(tag.upper(), status=status, cap_seconds=cap, arm=arm,
                         awake_seconds=round(awake()-start, 6), prefix=prefix, prefix_run=prefix_run,
                         ending=view, ending_run=ending_run, cpu_seconds=round(
                             sum(run['cpu_seconds'] for run in (prefix_run, ending_run) if run is not None), 6))
    return receipt, prior, ending_path


def grade(record, ending, packet, answer):
    raw = read(ending) if ending is not None and ending.exists() else {}
    key = raw.get('certificate') if record['status'] == 'C1_PICK' else None
    return grade_plant(packet, answer, key, key['plaintext'] if key else None, 899)


def panel():
    frozen = read(OUT/'FREEZE.json')
    assert frozen['status'] == 'FROZEN' and not (OUT/'PAIRED_START.json').exists()
    for spec in frozen['files'] + frozen['inherited_dependencies'] + frozen['generator_dependencies']:
        verify(ROOT/spec['path'], spec)
    begin('PAIRED', known=899, caps={arm: CAPS[arm] for arm in ('eager', 'staged')})
    remaining = 1260.
    pair, prefix_paths, endings = {}, {}, {}
    for arm in ('eager', 'staged'):
        pair[arm], prefix_paths[arm], endings[arm] = search(arm, FI1, arm, 'fi', CAPS[arm], remaining)
        remaining -= pair[arm]['awake_seconds']
    checkpoint('PAIR_SEAL', status='SEALED', prefix={arm: pair[arm]['prefix_run']['output'] for arm in pair},
               endings={arm: pair[arm]['ending_run']['output'] if pair[arm]['ending_run'] else None for arm in pair})
    spec = frozen['fi1']
    packet, answer_path = read(spec['packet']), Path(spec['answer'])
    verify(answer_path, spec['answer_commitment'])
    answer = read(answer_path)
    grades = {arm: grade(pair[arm], endings[arm], packet, answer) for arm in pair}
    times = {arm: pair[arm]['prefix']['time_to_verified_seconds'] for arm in pair}
    fraction = (1 - times['staged']/times['eager']) if all(t is not None for t in times.values()) else None
    pass_pair = all(g['passed'] for g in grades.values()) and fraction is not None and fraction >= .25
    checkpoint('PAIRED', status='PASS' if pass_pair else 'STOP', grades=grades, times_to_verified_seconds=times,
               staged_relative_time_reduction=fraction, awarded_gate_credit=0, opened=True)
    if not pass_pair:
        checkpoint('DECISION', status='STOP_AT_29', pilot_attempted=False, shuffle_attempted=False,
                   timed_awake_seconds=round(1260-remaining, 6))
        return

    begin('GENERATION', known=899)
    generation, generated, _ = child('generate', 'sm1645_generate.py', min(deadline(), awake()+120))
    checkpoint('GENERATION', status=generation['status'], details=generated)
    if generation['status'] != 'PASS':
        checkpoint('DECISION', status='GENERATOR_BLOCKED', pilot_attempted=False, shuffle_attempted=False,
                   timed_awake_seconds=round(1260-remaining, 6))
        return
    for spec in generated['worker_inputs']:
        verify(ROOT/spec['path'], spec)
    pilot, prior, ending = search('pilot', FRESH, 'staged', 'en', CAPS['pilot'], remaining)
    remaining -= pilot['awake_seconds']
    checkpoint('PILOT_SEAL', status='SEALED', prefix=pilot['prefix_run']['output'],
               ending=pilot['ending_run']['output'] if pilot['ending_run'] else None)
    public = read(WORK/'inputs'/f'{FRESH}-public.json')
    spec = generated['answer_commitment']
    answer_path = ROOT/spec['path']
    verify(answer_path, spec)
    score = grade(pilot, ending, public, read(answer_path))
    checkpoint('PILOT_GRADE', status='PASS' if score['passed'] else 'STOP', grade=score,
               opened=True, answer_opened_after_output_seal=True, awarded_gate_credit=0)
    if not score['passed']:
        checkpoint('DECISION', status='STOP_AT_31', pilot_attempted=True, shuffle_attempted=False,
                   timed_awake_seconds=round(1260-remaining, 6))
        return
    assert read(input_path(FRESH, True)) == read(input_path(FRESH+'-shuffle', True))
    shuffle, _, ending = search('shuffle', FRESH+'-shuffle', 'staged', 'en', CAPS['shuffle'], remaining, prior)
    remaining -= shuffle['awake_seconds']
    silent = (shuffle['status'] == 'UNSAT' and shuffle['ending']['exhausted']
              and shuffle['ending']['endings_found'] == 0 and not shuffle['ending']['witness_present'])
    checkpoint('DECISION', status='QUALIFYING_PILOT_AND_SILENT_SHUFFLE' if silent else 'STOP_AT_SHUFFLE',
               pilot_attempted=True, shuffle_attempted=True, completed_silent_shuffle=silent,
               timed_awake_seconds=round(1260-remaining, 6))


def main():
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    def stop(signum, _frame):
        raise SystemExit(128+signum)

    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, stop)
    action, = sys.argv[1:]
    if action == 'preflight':
        if not preflight():
            raise SystemExit(1)
    elif action == 'panel':
        panel()
    else:
        raise ValueError(action)


if __name__ == '__main__':
    main()
