"""Run the frozen 31-card practice panel with one metered worker at a time."""
from collections import Counter
from pathlib import Path
import os
import resource
import shutil
import signal
import subprocess
import sys
from time import sleep

from cb1654_worker import CONFLICT_LEVELS, DEPTH, MARGIN, PER_LETTER, STALL_SECONDS, TOP_LETTERS
from cf1583_worker import prefix_packet
from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from gp1581_grade import grade_plant
from gp1581_runtime import pin, same_bytes
from lg1603_runtime import environment
from wd1579_run import resident

WORK = ROOT/'generated/cube1654'
OUT = ROOT/'results/cubefinish31_1654_20261123'
PREV = ROOT/'results/cube31_1651_20261123'
OLD = ROOT/'results/lengthstaged31_1649_20261123'
EN_INPUTS = ROOT/'generated/lengthstaged1649/inputs'
ASSETS = ROOT.parent/'NoitaEyePuzzle/generated/sf1593/assets'
CROP33 = ROOT/'generated/cube1651/outputs/W4-33-EN1651-derived-floor-prefix.json'
EN = 'W4-31-EN1649-floor'
FI = 'W4-31-FI1654-floor'
CUTS = [86, 89, 103, 88, 119, 108, 103, 104, 99]
CAPS = dict(en31=1920, en31_shuffle=600, fi31=1920, fi31_shuffle=600, en33=2160)
DISPATCH_CAP = 4800
RSS_CAP = 6*GIB


def finish():
    start = read(OUT/'START.json')
    return start['start_awake']+start['hard_awake_seconds']


def checkpoint(name, status, **fields):
    now = awake()
    start = read(OUT/'START.json')
    row = dict(utc=utc(), elapsed_awake_seconds=round(now-start['start_awake'], 6),
               remaining_awake_seconds=round(finish()-now, 6), status=status, **fields)
    write(OUT/(name+'.json'), row)
    print(name, status, f"{row['elapsed_awake_seconds']:.2f}s", flush=True)
    return row


def free_disk():
    return shutil.disk_usage(WORK).free


def begin(name, **fields):
    if awake() >= finish():
        raise TimeoutError('Measured awake deadline reached before '+name)
    return checkpoint(name+'_START', 'RUNNING', free_bytes=free_disk(), **fields)


def child(tag, script, deadline, *args):
    output = WORK/'outputs'/(tag+'.json')
    log = WORK/'logs'/(tag+'.log')
    disk, began, launched = free_disk(), awake(), utc()
    if disk < 6*GIB or began >= deadline-MARGIN:
        reason = 'DISK_FLOOR' if disk < 6*GIB else 'TIME_CAP'
        return checkpoint('RUN_'+tag, reason, launched=False, awake_seconds=0, cpu_seconds=0,
                          free_disk_bytes=disk), {}, output
    assert not output.exists() and not log.exists()
    env = environment()
    env.update({key: str(WORK/'tmp') for key in ('TMPDIR', 'TMP', 'TEMP')})
    env.update({key: str(WORK/'cache') for key in ('XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX',
                                                 'CLANG_MODULE_CACHE_PATH')})
    cmd = [PYTHON, '-B', ROOT/'scripts'/script, output, deadline, *args]
    peak, reaped, watchdog = 0, False, None
    with log.open('x') as stream:
        proc = subprocess.Popen(list(map(str, cmd)), cwd=ROOT, env=env,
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
    elapsed = awake()-began
    row = read(output) if output.exists() else {}
    peak = max(peak, usage.ru_maxrss)
    status = ('MEMORY_CAP' if peak >= RSS_CAP else watchdog
              or ('ERROR' if proc.returncode else row.get('status', 'ERROR')))
    if status == 'ERROR':
        print(log.read_text()[-4000:], file=sys.stderr, flush=True)
    record = checkpoint('RUN_'+tag, status, launched=True, reaped=True, exit=proc.returncode,
                        script=script, started_utc=launched, deadline_awake=deadline,
                        awake_seconds=elapsed, free_disk_bytes=disk,
                        cpu_seconds=usage.ru_utime+usage.ru_stime, peak_rss_bytes=peak,
                        output=pin(output) if output.exists() else None)
    return record, row, output


def verify(spec):
    path = ROOT/spec['path']
    actual = pin(path)
    assert same_bytes(actual, spec), f'Byte mismatch for {path}'
    return actual


def validate_packets(label, inputs, source):
    pins = {Path(p['path']).name: p for p in source['worker_inputs']+source['public_packets']}
    paths = {kind: inputs/(label+suffix+'.json') for kind, suffix in
             [('full', ''), ('crop', '-prefix'), ('public', '-public')]}
    verified = {kind: verify(pins[p.name]) for kind, p in paths.items()}
    crop, full, public = (read(paths[kind]) for kind in ('crop', 'full', 'public'))
    assert crop == prefix_packet(full) and crop['n'] == 31 and crop['a'] == 27
    assert list(map(len, crop['crib'])) == CUTS
    assert not (crop['names'] or crop['moves'])
    assert crop['sites'] == [31*x//27 for x in range(27)]
    assert public['ciphertext'] == full['ciphertext']
    return paths, verified


def validated_panel(label, inputs, source):
    plant, plant_pins = validate_packets(label, inputs, source)
    null, null_pins = validate_packets(label+'-shuffle', inputs, source)
    assert same_bytes(plant_pins['crop'], null_pins['crop'])
    for cut, left, right in zip(CUTS, read(plant['full'])['ciphertext'], read(null['full'])['ciphertext'], strict=True):
        assert left != right and Counter(left[cut:]) == Counter(right[cut:])
        assert all(x != y for line in (left, right) for x, y in zip(line, line[1:]))
    return plant, null, dict(plant=plant_pins, shuffle=null_pins)


def freeze():
    begin('FREEZE')
    previous = read(PREV/'FREEZE.json')
    generation = read(OLD/'GENERATION.json')['details']
    _, _, inputs = validated_panel(EN, EN_INPUTS, generation)
    archived_33 = read(PREV/'LONGJOB_PROPOSAL.json')['jobs'][1]['input']
    en_assets = read(PREV/'EN31_INPUTS.json')['assets']
    assets = {lang: [verify(p) for p in specs] for lang, specs in
              [('en', en_assets), ('fi', previous['fi_assets'])]}
    root = WORK/'inputs/en31_root_order.json'
    old_plan = read(PREV/'EN31_CUBE.json')['prefix']['split_variables']
    write(root, [[r['letter'], r['site'], r['literal']] for r in old_plan])
    dependencies = [verify(p) for p in previous['inherited_dependencies']+previous['files']]
    checkpoint('FREEZE', 'FROZEN', caps=CAPS, hard_awake_seconds=10800, max_workers=1,
               dispatch_ceiling=DISPATCH_CAP, known_letters=sum(CUTS), cuts=CUTS,
               memory_ceiling_bytes=RSS_CAP, disk_floor_bytes=6*GIB,
               root_rule=dict(depth=DEPTH, per_letter=PER_LETTER, top_letters=TOP_LETTERS,
                              english_expected_order=pin(root), order='Stationary first. Step 1651 root lookahead and exact EN order.'),
               repartition=dict(stall_awake_seconds=STALL_SECONDS, conflicts=CONFLICT_LEVELS,
                                trigger='After a complete round with zero closures, re-split cubes deferred at 2048 when at least 60 awake seconds have elapsed since the latest closure or their birth.',
                                lookahead='Same ranking on extra propagation under the cube, excluding its assigned indicators. Retry the original conflict ladder on descendants, with the same incremental solver.',
                                proof='No dropped branch without a propagation conflict or UNSAT. A parent is refuted when all its descendants are refuted. A replayed descendant witness solves its ancestors.'),
               exactness='The four 1649 finite cases. Force recursive partitions, compare every terminal projection with SAT and literal truth, check every pruned prefix with separate Glucose.',
               rule='Cap includes build, partition, solving, parent replay and the stock ending if applicable. Reap the only child before launching another. Spend at most 4800 summed arm seconds. Any global truncation is recorded.',
               shuffle='Follow step 1651: replay and reuse the byte-identical crop certificate, then run the pinned stock ending/C1 in its own capped arm. Count only an exhausted abstention or root UNSAT as silent. If EN caps without a qualifying reading, skip the Finnish and 33-card stages.',
               grade='Seal results (including the matched shuffle if attempted) before opening the planted answer. A qualifying reading is a C1 choice with >=1007 correct letters, a legal nine-message replay, and certified residual equivalence.',
               diagnostic='33-card crop only if both plants read, both shuffles are silent, >3000 awake seconds remain and the entire 2160 second dispatch cap is available. Prefix replay only.',
               inputs=inputs, evaluator_commitment=generation['answer_commitment'], assets=assets,
               crop33=archived_33, source_protocol='Finnish uses the same 1649 source projection and W4 draw with fresh 32-byte entropy and a separately frozen disjoint book.',
               files=dependencies+[pin(ROOT/'scripts'/f'cb1654_{name}.py') for name in ('worker', 'checks', 'run')])


def arm(tag, paths, language, spent, prior=None, expected=None, prefix_only=False):
    cap = CAPS[tag]
    begin(tag.upper(), cap_seconds=cap)
    start = awake()
    stop = min(start+cap, start+DISPATCH_CAP-spent, finish())
    if stop <= start+MARGIN:
        return checkpoint(tag.upper(), 'DISPATCH_CAP', cap_seconds=cap, awake_seconds=0,
                          cpu_seconds=0), None, None
    prefix_run = ending_run = ending_path = None
    prefix, ending = {}, {}
    if prior is None:
        prefix_run, result, prior = child(tag+'_prefix', 'cb1654_worker.py', stop, paths['crop'],
                                          *([expected] if expected else []))
        prefix = {k: v for k, v in result.items() if k != 'certificate'}
        verification = prefix.get('verified_at_awake')
        prefix['time_to_verified_seconds'] = verification-start if verification is not None else None
        status = prefix_run['status']
    else:
        prefix = {'status': 'REUSED_IDENTICAL_CROP', 'reused': pin(prior)}
        status = 'SAT'
    if status == 'SAT':
        assert replay(read(paths['crop']), read(prior)['certificate'], 'W4') == 9
        prefix['parent_replayed_crops'] = 9
        if not prefix_only:
            status = 'TIME_CAP'
            if awake() < stop-MARGIN:
                ending_run, ending, ending_path = child(tag+'_ending', 'sm1645_ending.py', stop,
                                                        paths['full'], prior, ASSETS, language)
                status = ending_run['status']
        if awake() > stop:
            status = 'TIME_CAP'
    workers = [p for p in (prefix_run, ending_run) if p is not None]
    selection = {k: ending.get(k) for k in ('status', 'rule', 'endings_found', 'seed_legal', 'first_seconds',
                                            'exhausted', 'pool')}
    selection['witness_present'] = ending.get('witness') is not None
    return checkpoint(tag.upper(), status, cap_seconds=cap, effective_cap_seconds=stop-start,
                      awake_seconds=awake()-start, cpu_seconds=sum(p['cpu_seconds'] for p in workers),
                      prefix=prefix, ending=selection, prefix_run=prefix_run, ending_run=ending_run), prior, ending_path


def sealed(name, **runs):
    return checkpoint(name, 'SEALED', runs={
        tag: {key: run[key]['output'] if run.get(key) and run[key].get('output') else None
              for key in ('prefix_run', 'ending_run')}
        for tag, run in runs.items() if run is not None})


def grade(tag, plant, null, answer, language, spent, expected=None):
    result, prefix, ending_path = arm(tag, plant, language, spent, expected=expected)
    spent += result['awake_seconds']
    null_result, shuffle = None, 'UNATTEMPTED'
    if result['status'] == 'C1_PICK':
        null_result, _, _ = arm(tag+'_shuffle', null, language, spent, prior=prefix)
        spent += null_result['awake_seconds']
        if null_result['status'] == 'UNSAT' and null_result['ending']['exhausted']:
            shuffle = 'COMPLETED_SILENT'
        elif null_result['status'] == 'C1_PICK':
            shuffle = 'SELECTED_ENDING'
        else:
            shuffle = 'UNRESOLVED'
    seal = sealed(tag.upper()+'_SEAL', plant=result, shuffle=null_result)
    score = None
    snippets = None
    if result['status'] == 'C1_PICK':
        verify(seal['runs']['plant']['ending_run'])
        certificate = read(ending_path)['certificate']
        verify(answer)
        score = grade_plant(read(plant['public']), read(ROOT/answer['path']), certificate,
                            certificate['plaintext'], sum(CUTS))
        if score['passed']:
            alphabet = 'abcdefghijklmnopqrstuvwxyz '
            snippets = [''.join(alphabet[x] for x in body[cut:]) for cut, body in
                        zip(CUTS, certificate['plaintext'], strict=True)]
    return checkpoint('GRADE_'+tag.upper(), 'READ' if score and score['passed'] else 'NO_QUALIFYING_READING',
                      plant_status=result['status'], shuffle_status=shuffle, score=score,
                      answer_opened=score is not None, withheld_practice_text=snippets,
                      timed_dispatch_seconds=spent, gate_credit=0)


def english():
    begin('STAGE2', language='en', cards=31, known_letters=899)
    frozen = read(OUT/'FREEZE.json')
    for spec in frozen['files']+frozen['assets']['en']:
        verify(spec)
    assert read(OUT/'STAGE1.json')['status'] == 'PASS'
    source = read(OLD/'GENERATION.json')['details']
    plant, null, _ = validated_panel(EN, EN_INPUTS, source)
    root = ROOT/verify(frozen['root_rule']['english_expected_order'])['path']
    result = grade('en31', plant, null, source['answer_commitment'], 'en', 0, expected=root)
    checkpoint('STAGE2', 'MEASURED', outcome=result)


def exactness():
    begin('STAGE1', cap_seconds=120)
    run, data, _ = child('exactness', 'cb1654_checks.py', min(finish(), awake()+120))
    checkpoint('STAGE1', run['status'], results=data, worker=run)


def main():
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    def terminate(signum, _frame):
        raise SystemExit(128+signum)

    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, terminate)
    action, = sys.argv[1:]
    {'freeze': freeze, 'exactness': exactness, 'english': english}[action]()


if __name__ == '__main__':
    main()
