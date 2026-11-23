"""Run the opened 29-card comparison and the fresh 31-card English practice test."""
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
from ls1649_prefix import INITIAL, MARGIN
from sm1645_run import CUTS, FI1, NAMES, solver_packet
from wd1579_run import resident

WORK = ROOT / 'generated/lengthstaged1649'
OUT = ROOT / 'results/lengthstaged31_1649_20261123'
LANE1 = ROOT.parent / 'NoitaEyePuzzle'
ARCHIVE = ROOT / 'results/freshgate960_1605_20261122'
FRESH = 'W4-31-EN1649-floor'
CAPS = {29: 300, 31: 600, 'shuffle': 300}
DISPATCH_CAP = 2400
RSS_CAP = 6*GIB
OLD = ROOT / 'results/stagedmessages31_1645_20261123'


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
            if awake() >= stop or peak >= RSS_CAP:
                cap = 'MEMORY_CAP' if peak >= RSS_CAP else 'TIME_CAP'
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
    status = ('MEMORY_CAP' if peak >= RSS_CAP else cap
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
    old_freeze = read(OLD/'FREEZE.json')
    local = {Path(spec['path']).name: spec for spec in old_freeze['files']
             if spec['path'].startswith('generated/stagedmessages1645/inputs/')}
    copies = []
    for crop, expected in [(False, q), (True, prefix_packet(q))]:
        dst = input_path(FI1, crop)
        spec = local[dst.name]
        src = ROOT/spec['path']
        verify(src, spec)
        assert read(src) == expected
        shutil.copyfile(src, dst)
        copies.append(verify(dst, spec))
    openings = [length for _, _, length in read(public)['openings']]
    assert len(openings) == 36 and max(openings) <= INITIAL
    return dict(packet=str(public), answer=str(answer), answer_commitment=a, input_pins=pinned,
                local_copies=copies, shared_opening_max=max(openings))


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
    run, exact, _ = child('exactness', 'ls1649_checks.py', min(deadline(), awake()+120),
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
    files = [ROOT/'scripts'/name for name in ('ls1649_run.py', 'ls1649_prefix.py', 'ls1649_checks.py',
                                               'ls1649_generate.py', 'sm1645_run.py', 'sm1645_checks.py',
                                               'sm1645_prefix.py', 'sm1645_ending.py')]
    checkpoint('FREEZE', status='FROZEN', known_letters=sum(CUTS), known_by_body=dict(zip(NAMES, CUTS)),
               withheld_letters=sum(LENGTHS)-sum(CUTS), caps=CAPS, timed_dispatch_cap_seconds=DISPATCH_CAP,
               rss_cap_bytes=RSS_CAP, fresh_id=FRESH, eager_start=CUTS, staged_start=[INITIAL]*9, margin=MARGIN,
               activation='Replay all nine crops. Extend every failing frontier through its first mismatch plus eight letters.',
               inclusive='Process startup, formula build, solve, replay, and any ending search share the cap.',
               stage3='Always run 31-card eager. Run 31-card length only if the paired speed trigger passes.',
               unassigned='Use the assigned edge in each one-hot matrix. All key entries must be resolved and legal.',
               comparison='Both C1 grades pass and length time to verified prefix <= 0.75 * eager time.',
               refutation='Re-encode the active subset and validate a Glucose proof via MiniSAT RUP.',
               shuffle='Per qualifying 31-card arm, reuse and replay its identical crop key as an ending hint. Require completed search and record any legal or readable witness.',
               language_source=source, detector=pin(detector), fi1=fi,
               files=list(map(pin, files+[input_path(FI1), input_path(FI1, True)])),
               inherited_dependencies=dependencies, generator_dependencies=generator['files'])
    return True


def prefix_summary(raw, start):
    fields = ('status', 'build_seconds', 'initial_cnf', 'current_cnf', 'sat', 'active_by_body', 'active_letters', 'calls_since_solve',
              'solves', 'extensions', 'refutation')
    return {key: raw.get(key) for key in fields} | dict(
        time_to_verified_seconds=round(raw['verified_at_awake']-start, 6) if raw.get('verified_at_awake') else None)


def search(tag, label, arm, language, cap, prior=None):
    begin(tag.upper(), cards=29 if label == FI1 else 31, cap_seconds=cap)
    start = awake()
    stop = min(start+cap, deadline())
    prefix_run, ending_run, ending_path, ending, raw = None, None, None, {}, {}
    if prior is None:
        prefix_run, raw, prior = child(tag+'-prefix', 'ls1649_prefix.py', stop, input_path(label, True),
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
                         awake_seconds=round(awake()-start, 6), start_awake=start, deadline_awake=stop, prefix=prefix, prefix_run=prefix_run,
                         ending=view, ending_run=ending_run, cpu_seconds=round(
                             sum(run['cpu_seconds'] for run in (prefix_run, ending_run) if run is not None), 6))
    return receipt, prior, ending_path


def grade(record, ending, packet, answer):
    raw = read(ending) if ending is not None and ending.exists() else {}
    key = raw.get('certificate') if record['status'] == 'C1_PICK' else None
    return grade_plant(packet, answer, key, key['plaintext'] if key else None, 899)


def seal(name, runs):
    checkpoint(name, status='SEALED', outputs={
        arm: {stage: row[stage]['output'] if row[stage] is not None else None
              for stage in ('prefix_run', 'ending_run')} for arm, row in runs.items()})


def panel():
    frozen = read(OUT/'FREEZE.json')
    assert frozen['status'] == 'FROZEN' and not (OUT/'PAIRED_START.json').exists()
    for spec in frozen['files'] + frozen['inherited_dependencies'] + frozen['generator_dependencies']:
        verify(ROOT/spec['path'], spec)

    begin('PAIRED', known=899, caps={arm: CAPS[29] for arm in ('eager', 'length')})
    pair, endings = {}, {}
    dispatched = 0.

    def run(tag, label, arm, language, cap, prior=None):
        nonlocal dispatched
        assert dispatched + cap <= DISPATCH_CAP, (dispatched, cap)
        row, prefix, ending = search(tag, label, arm, language, cap, prior)
        dispatched += min(cap, row['awake_seconds'])
        return row, prefix, ending

    for arm in ('eager', 'length'):
        pair[arm], _, endings[arm] = run(f'fi29_{arm}', FI1, arm, 'fi', CAPS[29])
    seal('PAIR_SEAL', pair)
    spec = frozen['fi1']
    packet, answer_path = read(spec['packet']), Path(spec['answer'])
    verify(answer_path, spec['answer_commitment'])
    answer = read(answer_path)
    grades = {arm: grade(pair[arm], endings[arm], packet, answer) for arm in pair}
    times = {arm: pair[arm]['prefix']['time_to_verified_seconds'] for arm in pair}
    fraction = (1 - times['length']/times['eager']) if all(t is not None for t in times.values()) else None
    pass_pair = all(g['passed'] for g in grades.values()) and fraction is not None and fraction >= .25
    checkpoint('PAIRED', status='PASS' if pass_pair else 'SPEED_TRIGGER_MISSED', grades=grades,
               times_to_verified_seconds=times, relative_prefix_time_reduction=fraction,
               awarded_gate_credit=0, opened=True)

    begin('GENERATION', known=899)
    generation, generated, _ = child('generate', 'ls1649_generate.py', min(deadline(), awake()+120))
    checkpoint('GENERATION', status=generation['status'], details=generated)
    if generation['status'] != 'PASS':
        checkpoint('STAGE3', status='GENERATOR_INCOMPLETE', attempted=[], timed_dispatch_seconds=dispatched)
        return
    for spec in generated['worker_inputs'] + generated['public_packets']:
        verify(ROOT/spec['path'], spec)

    arms = ('eager', 'length') if pass_pair else ('eager',)
    begin('STAGE3', known=899, arms=arms, cap_seconds=CAPS[31])
    pilot, priors, endings = {}, {}, {}
    for arm in arms:
        pilot[arm], priors[arm], endings[arm] = run(f'en31_{arm}', FRESH, arm, 'en', CAPS[31])
    seal('PILOT_SEAL', pilot)
    public = read(WORK/'inputs'/f'{FRESH}-public.json')
    selected = [arm for arm in arms if pilot[arm]['status'] == 'C1_PICK']
    scores = {arm: None for arm in arms}
    if selected:
        spec = generated['answer_commitment']
        answer_path = ROOT/spec['path']
        verify(answer_path, spec)
        answer = read(answer_path)
        for arm in selected:
            scores[arm] = grade(pilot[arm], endings[arm], public, answer)
    checkpoint('PILOT_GRADE', status='GRADED' if selected else 'NO_SELECTION', grades=scores,
               all_worker_inputs_opened=True, answer_opened_after_output_seal=bool(selected),
               awarded_gate_credit=0)

    shuffles = {}
    for arm in arms:
        if not (scores[arm] and scores[arm]['passed']):
            continue
        label = FRESH+'-shuffle'
        assert read(input_path(FRESH, True)) == read(input_path(label, True))
        shuffle, _, ending = run(f'shuffle31_{arm}', label, arm, 'en', CAPS['shuffle'], priors[arm])
        seal(f'SHUFFLE_SEAL_{arm}', {arm: shuffle})
        if shuffle['status'] == 'UNSAT' and shuffle['ending']['exhausted']:
            verdict = ('RULED_OUT' if shuffle['ending']['endings_found'] == 0
                       else 'COMPLETED_WITH_LEGAL_ENDINGS')
        elif shuffle['status'] == 'C1_PICK':
            verdict = 'SELECTED_ENDING'
        else:
            verdict = 'UNRESOLVED'
        shuffles[arm] = dict(status=verdict, completed_zero_endings=verdict == 'RULED_OUT',
                             endings_found=shuffle['ending']['endings_found'])

    checkpoint('STAGE3', status='MEASURED', attempted=list(arms),
               qualifying=[arm for arm in arms if scores[arm] and scores[arm]['passed']], shuffles=shuffles,
               timed_dispatch_seconds=round(dispatched, 6), awarded_gate_credit=0)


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
