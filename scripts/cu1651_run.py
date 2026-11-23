"""Measure the one-worker practice cube panel and keep answers evaluator-only."""
from pathlib import Path
import os
import resource
import shutil
import signal
import subprocess
import sys
from time import sleep

from cf1583_worker import prefix_packet
from cu1651_worker import CONFLICT_LEVELS, DEPTH, PER_LETTER, TOP_LETTERS
from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from gp1581_grade import grade_plant
from gp1581_runtime import pin, same_bytes
from lg1603_runtime import environment
from wd1579_run import resident

WORK = ROOT / 'generated/cube1651'
OUT = ROOT / 'results/cube31_1651_20261123'
LANE1 = ROOT.parent / 'NoitaEyePuzzle'
ASSETS = LANE1 / 'generated/sf1593/assets'
ARCHIVE = ROOT / 'results/freshgate960_1605_20261122'
OLD = ROOT / 'results/lengthstaged31_1649_20261123'
INPUTS = ROOT / 'generated/lengthstaged1649/inputs'
STAGED = ROOT / 'generated/stagedmessages1645/inputs'
FI = 'W4-29-FI1-floor'
EN = 'W4-31-EN1649-floor'
CUTS = [86, 89, 103, 88, 119, 108, 103, 104, 99]
CAPS = dict(fi29_cube=450, en31_cube=1200, en31_eager=1200, shuffle31_cube=300)
DISPATCH_CAP = 2400
RSS_CAP = 6*GIB


def finish():
    start = read(OUT/'START.json')
    return start['start_awake'] + start['hard_awake_seconds']


def checkpoint(name, **fields):
    now = awake()
    start = read(OUT/'START.json')
    row = dict(utc=utc(), elapsed_awake_seconds=round(now-start['start_awake'], 6),
               remaining_awake_seconds=round(finish()-now, 6), **fields)
    write(OUT/(name+'.json'), row)
    print(name, row.get('status', ''), f"{row['elapsed_awake_seconds']:.2f}s", flush=True)
    return row


def free_disk():
    free = shutil.disk_usage(WORK).free
    if free < 6*GIB:
        raise OSError(f'{free} bytes free, below the 6 GiB floor')
    return free


def begin(name, **fields):
    if awake() >= finish():
        raise TimeoutError('Measured awake deadline reached before '+name)
    return checkpoint(name+'_START', status='RUNNING', free_bytes=free_disk(), **fields)


def worker_env():
    env = environment()
    env.update({key: str(WORK/'tmp') for key in ('TMPDIR', 'TMP', 'TEMP')})
    env.update({key: str(WORK/'cache') for key in ('XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX',
                                                   'CLANG_MODULE_CACHE_PATH')})
    return env


def child(tag, script, deadline, *args):
    output = WORK/'outputs'/(tag+'.json')
    log = WORK/'logs'/(tag+'.log')
    disk, began, launched = free_disk(), awake(), utc()
    if began >= deadline-.4:
        return dict(status='TIME_CAP', launched=False, awake_seconds=0, cpu_seconds=0), {}, output
    assert not output.exists() and not log.exists()
    command = [PYTHON, '-B', ROOT/'scripts'/script, output, deadline, *args]
    peak, reaped, watchdog = 0, False, None
    with log.open('x') as stream:
        proc = subprocess.Popen(list(map(str, command)), cwd=ROOT, env=worker_env(),
                                stdout=stream, stderr=subprocess.STDOUT)
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                reaped = True
                break
            peak = max(peak, resident(proc.pid))
            if awake() >= deadline or peak >= RSS_CAP:
                watchdog = 'MEMORY_CAP' if peak >= RSS_CAP else 'TIME_CAP'
                proc.kill()
                _, state, usage = os.wait4(proc.pid, 0)
                reaped = True
                break
            sleep(min(.25, max(.01, deadline-awake())))
    finally:
        if not reaped:
            proc.kill()
            _, state, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(state)
    row = read(output) if output.exists() else {}
    status = watchdog or ('ERROR' if proc.returncode else row.get('status', 'ERROR'))
    if status == 'ERROR':
        print(log.read_text()[-4000:], file=sys.stderr)
    record = checkpoint('RUN_'+tag, status=status, launched=True, reaped=True, exit=proc.returncode,
                        script=script, started_utc=launched, deadline_awake=deadline,
                        awake_seconds=round(awake()-began, 6), free_disk_bytes=disk,
                        cpu_seconds=round(usage.ru_utime+usage.ru_stime, 6),
                        peak_rss_bytes=max(peak, usage.ru_maxrss),
                        output=pin(output) if output.exists() else None)
    return record, row, output


def verify(path, expected):
    actual = pin(path)
    if not same_bytes(actual, expected):
        raise ValueError(f'Published bytes differ for {actual["path"]}')
    return actual


def packet_paths(label):
    return [INPUTS/(label+suffix+'.json') for suffix in ('-prefix', '')]


def check_packet(label, expected, cards):
    paths = packet_paths(label)
    pins = [verify(p, expected[p.name]) for p in paths]
    crop, full = map(read, paths)
    assert crop == prefix_packet(full) and crop['n'] == cards
    assert list(map(len, crop['crib'])) == CUTS
    assert crop['sites'] == [cards*x//crop['a'] for x in range(crop['a'])]
    assert not (crop['names'] or crop['moves'])
    return pins


def check_assets(language):
    old = read(ARCHIVE/'PINS.json')['files']
    pins = {p['path']: p for p in old}
    asset_paths = [f'generated/sf1593/assets/{stem}_{language}.bin' for stem in ('S', 'lm')]
    return [verify(LANE1/p, pins[p]) for p in asset_paths]


def preflight():
    begin('FREEZE')
    prior = read(OLD/'FREEZE.json')
    fi = prior['fi1']
    local = {Path(p['path']).name: p for p in fi['local_copies']}
    fi_pins = check_packet(FI, local, 29)
    staged_pins = [verify(STAGED/p.name, local[p.name]) for p in packet_paths(FI)]
    inherited = [verify(ROOT/p['path'], p) for p in prior['files']
                 if Path(p['path']).name in {'ls1649_prefix.py', 'ls1649_checks.py', 'sm1645_prefix.py',
                                             'sm1645_ending.py', 'sm1645_checks.py'}]
    for expected in read(ARCHIVE/'PINS.json')['files']:
        path = expected['path']
        if path.startswith('scripts/') or path.endswith('GUARD_THRESHOLDS.json') or Path(path).name.startswith('pysolvers.'):
            inherited.append(verify(ROOT/path, expected))
    generation = read(OLD/'GENERATION.json')['details']
    checkpoint('FREEZE', status='FROZEN', cuts=CUTS, known=sum(CUTS), caps=CAPS,
               timed_dispatch_cap=DISPATCH_CAP, max_workers=1, rss_cap_bytes=RSS_CAP,
               depth=DEPTH, top_letters=TOP_LETTERS, per_letter=PER_LETTER,
               selection='Both polarity root probes must propagate. Rank by (1+positive trail length)*(1+negative trail length), then known frequency descending, letter and site ascending.',
               split='Per-site complement of the advance-only inverse diagonal, stationary before moved, lexicographic.',
               partition='Prune unit-refuted subtrees, then give each survivor the same conflict budget per round. All calls share the original solver and its learned clauses.',
               conflict_levels=list(CONFLICT_LEVELS), repetition='Repeat final level if needed.',
               timing='Fix the choice rule before any recovery dispatch and write each root-ranked variable list before the first cube solve. Charge process start, build, lookahead, cubing, both replays and ending to the arm.',
               global_budget='Actual elapsed recovery dispatch, with the 300-second shuffle reserved if both 31-card controls trigger and the global cap would truncate eager.',
               comparison='Run 31-card cube only after the opened FI1 C1 grade passes; run eager and the shuffle if the 31-card cube emits a C1 pick. Grade English after both arms and the shuffle are sealed.',
               shuffle='Recheck the identical 899-letter crop certificate, then use it only as a hint in the unchanged stock ending solver. Completed abstention or refutation qualifies.',
               grade='C1 pick, at least 98% correct full text, at least 1007/1027, both independent physical replays of all nine, and equivalent residuals.',
               exactness='Four step-1649 tiny cases. Independent eager Glucose checks every dropped assumption prefix or cube.',
               fi_worker_inputs=fi_pins, staged_identical_inputs=staged_pins,
               fi_assets=check_assets('fi'), fi1_evaluator_commitment=fi['answer_commitment'],
               en_worker_commitments=generation['worker_inputs'],
               en_evaluator_commitment=generation['answer_commitment'],
               inherited_dependencies=inherited,
               files=[pin(ROOT/'scripts'/ name) for name in ('cu1651_run.py', 'cu1651_worker.py', 'cu1651_checks.py')])

    begin('STAGE1', cap_seconds=120)
    run, data, _ = child('exactness', 'cu1651_checks.py', min(finish(), awake()+120))
    checkpoint('STAGE1', status=run['status'], details=data, worker=run)


def run_arm(tag, label, language, spent, prior=None, reserve=0):
    cap = CAPS[tag]
    arm = 'eager' if tag.endswith('_eager') else 'cube'
    if DISPATCH_CAP-spent <= reserve:
        return checkpoint(tag.upper(), status='NOT_RUN_GLOBAL_CAP', cap_seconds=cap), None, None
    begin(tag.upper(), cap_seconds=cap, arm=arm)
    start = awake()
    stop = min(start+cap, start+DISPATCH_CAP-spent-reserve, finish())
    crop, full = packet_paths(label)
    prefix_run, ending_run, raw, ending, ending_path = None, None, {}, {}, None
    if prior is None:
        if arm == 'cube':
            prefix_run, raw, prior = child(tag+'-prefix', 'cu1651_worker.py', stop, crop)
        else:
            prefix_run, raw, prior = child(tag+'-prefix', 'ls1649_prefix.py', stop,
                                           crop, 'eager', WORK/'tmp'/(tag+'.drup'))
    prefix = {k: v for k, v in raw.items() if k != 'certificate'}
    verification = raw.get('verified_at_awake')
    prefix['time_to_verified_seconds'] = verification-start if verification is not None else None
    passed = prefix_run is None or prefix_run['status'] == 'SAT'
    if passed:
        prefix['parent_replayed_crops'] = replay(read(crop), read(prior)['certificate'], 'W4')
        assert prefix['parent_replayed_crops'] == 9
        if prefix_run is None:
            prefix.update(status='REUSED_IDENTICAL_CROP', reused=pin(prior))
        if awake() < stop-.4:
            ending_run, ending, ending_path = child(tag+'-ending', 'sm1645_ending.py', stop,
                                                    full, prior, ASSETS, language)
    status = ending_run['status'] if ending_run else prefix_run['status'] if prefix_run else 'TIME_CAP'
    if status == 'SAT' or (status in {'C1_PICK', 'UNSAT', 'UNSAT_CHECKED'} and awake() > stop):
        status = 'TIME_CAP'
    workers = [p for p in (prefix_run, ending_run) if p is not None]
    view = {k: ending.get(k) for k in ('status', 'rule', 'endings_found', 'seed_legal', 'first_seconds',
                                       'exhausted', 'pool')}
    view['witness_present'] = ending.get('witness') is not None
    return checkpoint(tag.upper(), status=status, arm=arm, cap_seconds=cap, effective_cap_seconds=stop-start,
                      start_awake=start, deadline_awake=stop, awake_seconds=awake()-start,
                      cpu_seconds=sum(p['cpu_seconds'] for p in workers),
                      peak_rss_bytes=max((p.get('peak_rss_bytes', 0) for p in workers), default=0),
                      prefix=prefix, prefix_run=prefix_run, ending=view, ending_run=ending_run), prior, ending_path


def seal(name, **runs):
    return checkpoint(name, status='SEALED', runs={
        name: {s: run[s]['output'] if run.get(s) and run[s].get('output') else None
               for s in ('prefix_run', 'ending_run')} for name, run in runs.items()})


def grade(arm, ending, public, answer):
    if arm['status'] != 'C1_PICK':
        return None
    cert = read(ending)['certificate']
    return grade_plant(read(public), read(answer), cert, cert['plaintext'], 899)


def panel():
    exact, frozen = map(read, (OUT/'STAGE1.json', OUT/'FREEZE.json'))
    if exact['status'] != 'PASS':
        checkpoint('STAGE2', status='NOT_RUN_EXACTNESS_FAILED', attempted=0)
        checkpoint('STAGE3', status='NOT_RUN_EXACTNESS_FAILED', attempted=0)
        return
    for spec in frozen['files'] + frozen['inherited_dependencies'] + frozen['fi_worker_inputs'] + frozen['fi_assets']:
        verify(ROOT/spec['path'], spec)
    begin('STAGE2', known=899, cards=29)
    fi, _, ending = run_arm('fi29_cube', FI, 'fi', 0.)
    spent = fi['awake_seconds']
    seal('FI29_SEAL', fi29_cube=fi)
    prior = read(OLD/'FREEZE.json')['fi1']
    score = None
    if fi['status'] == 'C1_PICK':
        answer = Path(prior['answer'])
        verify(answer, prior['answer_commitment'])
        verify(Path(prior['packet']), prior['input_pins'][0])
        score = grade(fi, ending, prior['packet'], answer)
    passes = bool(score and score['passed'])
    checkpoint('STAGE2', status='PASS' if passes else 'NO_QUALIFYING_READING', attempted=1,
               grading=score, answer_accessed_by_evaluator=score is not None, timed_dispatch_seconds=spent,
               awarded_gate_credit=0)
    if not passes:
        checkpoint('STAGE3', status='NOT_RUN_PILOT_TRIGGER_MISSED', attempted=[],
                   cube='UNATTEMPTED', eager='UNATTEMPTED', shuffle='UNATTEMPTED',
                   english_answer_opened=False, timed_dispatch_seconds=spent)
        return

    begin('STAGE3', known=899, cards=31)
    generation = read(OLD/'GENERATION.json')['details']
    expected = {Path(p['path']).name: p for p in generation['worker_inputs']}
    en_pins = check_packet(EN, expected, 31)
    en_assets = check_assets('en')
    checkpoint('EN31_INPUTS', status='VERIFIED', inputs=en_pins, assets=en_assets)
    cube, prefix, ending = run_arm('en31_cube', EN, 'en', spent)
    spent += cube['awake_seconds']
    runs, endings = {'cube': cube}, {'cube': ending}
    shuffle = None
    if cube['status'] == 'C1_PICK':
        eager, _, eager_ending = run_arm('en31_eager', EN, 'en', spent, reserve=CAPS['shuffle31_cube'])
        spent += eager.get('awake_seconds', 0)
        runs['eager'], endings['eager'] = eager, eager_ending
        label = EN+'-shuffle'
        shuffle_pins = check_packet(label, expected, 31)
        assert same_bytes(shuffle_pins[0], en_pins[0])
        shuffle, _, _ = run_arm('shuffle31_cube', label, 'en', spent, prior=prefix)
        spent += shuffle.get('awake_seconds', 0)
        runs['shuffle'] = shuffle
    seal('EN31_SEAL', **runs)
    scores = {}
    if cube['status'] == 'C1_PICK':
        ans = generation['answer_commitment']
        answer = ROOT/ans['path']
        verify(answer, ans)
        p, = [row for row in generation['public_packets'] if Path(row['path']).name == EN+'-public.json']
        public = ROOT/p['path']
        verify(public, p)
        scores = {arm: grade(runs[arm], path, public, answer) for arm, path in endings.items()}
    shuffle_outcome = 'UNATTEMPTED'
    if shuffle:
        view = shuffle.get('ending', {})
        if shuffle['status'] == 'UNSAT' and view['exhausted']:
            shuffle_outcome = 'COMPLETED_SILENT' if view['endings_found'] else 'RULED_OUT'
        elif shuffle['status'] == 'C1_PICK':
            shuffle_outcome = 'SELECTED_ENDING'
        else:
            shuffle_outcome = 'UNRESOLVED'
    checkpoint('STAGE3', status='MEASURED', attempted=list(runs), scores=scores,
               cube=cube['status'], eager=runs.get('eager', {}).get('status', 'UNATTEMPTED'),
               shuffle=shuffle_outcome, english_answer_opened=bool(scores),
               timed_dispatch_seconds=spent, awarded_gate_credit=0)


def main():
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    def terminate(signum, _frame):
        raise SystemExit(128+signum)

    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, terminate)
    action, = sys.argv[1:]
    {'preflight': preflight, 'panel': panel}[action]()


if __name__ == '__main__':
    main()
