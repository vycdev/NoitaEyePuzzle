"""Run the single-worker origin search on the pinned synthetic practice panel."""
import ctypes
from hashlib import file_digest
import os
from pathlib import Path
import shutil
import subprocess
import sys
from time import process_time, sleep

from fm1577_common import GIB, ROOT, awake, read, replay, utc, write

OUT = ROOT/'results/origindfs31_1673_20261123'
WORK = ROOT/'generated/origindfs31_1673'
OLD = ROOT/'results/nativeperm31_1671_20261123'
CUBES = ROOT/'results/cube31_1651_20261123'
ENGINE = WORK/'od1673_search'
CUTS = [86, 89, 103, 88, 119, 108, 103, 104, 99]
CAPS = dict(duplication=1200, fi29=900, en31=1800, fi31=4800, fi31_shuffle=1800)
STAGES = dict(fi29='STAGE2', en31='STAGE3', fi31='STAGE4', fi31_shuffle='STAGE4_SHUFFLE')
STOCK = dict(fi29_eager_prefix=224.630892, en31_flat_eager_cap=600.069,
             en31_recursive_prefix=1793.080, en31_full_read=1796.791,
             fi31_recursive_cap=1920.180, fi31_resume_cap=2700,
             en31_eager_shuffle_exhausted=933.454)


def pin(path):
    path = Path(path)
    with path.open('rb') as stream:
        return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                    bytes=os.fstat(stream.fileno()).st_size, sha256=file_digest(stream, 'sha256').hexdigest())


def checkpoint(name, status, **fields):
    now = awake()
    start = read(OUT/'START.json')['start_awake']
    row = dict(utc=utc(), status=status, elapsed_awake_seconds=now-start,
               remaining_awake_seconds=start+14400-now, **fields)
    write(OUT/(name+'.json'), row)
    print(name, status, f'{now-start:.3f} awake s', flush=True)
    return row


def begin(stage, budget=None, required_after=0):
    now = awake()
    hard = read(OUT/'START.json')['start_awake']+14400
    deadline = hard-required_after-90 if budget is None else now+budget
    if now >= deadline or deadline+required_after+89 > hard:
        raise TimeoutError(f'Insufficient awake time for {stage}')
    checkpoint(stage+'_START', 'RUNNING', deadline_awake=deadline, budget_awake_seconds=budget)
    return deadline


def environment():
    env = os.environ.copy()
    for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        env[name] = '1'
    for name in ('TMPDIR', 'TEMP', 'TMP'):
        env[name] = str(WORK/'tmp')
    env.update(XDG_CACHE_HOME=str(WORK/'cache'), PYTHONDONTWRITEBYTECODE='1')
    return env


def worker(tag, command, deadline):
    began = awake()
    log = WORK/(tag+'.log')
    with log.open('wb') as stream:
        proc = subprocess.Popen([str(arg) for arg in command], cwd=ROOT, env=environment(),
                                stdout=stream, stderr=subprocess.STDOUT)
    usage = None
    watchdog = False
    try:
        while True:
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            remaining = deadline-awake()
            if remaining <= 0:
                watchdog = True
                proc.kill()
                _, status, usage = os.wait4(proc.pid, 0)
                break
            sleep(min(.1, remaining))
    finally:
        if usage is None:
            proc.kill()
            _, status, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(status)
    return dict(awake_seconds=awake()-began, cpu_seconds=usage.ru_utime+usage.ru_stime,
                peak_rss_bytes=usage.ru_maxrss, exit=proc.returncode, watchdog=watchdog,
                reaped=True, log=pin(log))


def verified_pins():
    recorded = read(OLD/'START.json')
    retained = ('fi29_crop', 'fi29_opened_answer', 'en31_crop', 'fi31_crop', 'fi31_full',
                'fi31_public', 'fi31_shuffle_crop', 'fi31_shuffle_full', 'c1_guards',
                'lm_fi', 'S_fi', 'stock_fi29', 'stock_en31', 'recursive_en31',
                'prior_en_shuffle', 'finnish_generation', 'english_generation',
                'source_ef1662_ending', 'source_lg1603_worker', 'source_fm1577_common',
                'source_np1671_worker', 'source_gp1581_grade',
                'source_cu1651_checks', 'source_ef1662_checks', 'source_jf1667_checks',
                'source_sm1645_checks', 'source_pf1474_select', 'source_lr1434_score')
    pins = {name: recorded['inputs'][name] for name in retained}
    for tag in ('fi29', 'en31'):
        cube = read(CUBES/f'RUN_{tag}_cube-prefix.json')
        pins[f'cube1651_{tag}'] = cube['output']
    assert all(pin(ROOT/entry['path']) == entry for entry in pins.values())
    assert pins['fi31_crop']['sha256'] == pins['fi31_shuffle_crop']['sha256']
    return pins, recorded['answer_commitments_from_generation']['fi31']


def freeze(pins, answer, build):
    checkpoint(
        'FREEZE', 'FROZEN', caps_awake_seconds=CAPS, stock_awake_seconds=STOCK,
        width=4, readers='floor(n*x/27)', cards=[29,31], cuts=CUTS, supplied_letters=sum(CUTS),
        pins=pins, unopened_fi31_answer_commitment=answer, worker_limit=1,
        engine=pin(ENGINE), build=build, compile='clang++ -std=c++20 -O2 -Wall -Wextra -pedantic',
        source={name: pin(ROOT/'scripts'/name) for name in ('od1673_search.cpp', 'od1673_run.py')},
        order='Clock ascending across all messages. Within a clock, higher total crop frequency of the previous letter first, then original message order. Stationary pull first, then ascending source.',
        learning='Conflict backjumping on pull-cell proofs. Four recent direct conflicts of 2 to 6 decisions per anchor assignment, only for fully supplied packets.',
        pass_rule=('Full nine-crop replay for both opened gates. Finnish uses the remaining plant time for the 1671 stock ending and C1. Commit the decision hash before grading. '
                   'A qualifying certified Finnish reading and zero legal shuffle keys at exhaustion or cap records 2/2 practice reads; report capped shuffle separately.'),
        scope='Synthetic practice only. No owner recovery-gate credit.'
    )


def encode(path, packet, *, names=None, cells=None):
    n, a = packet['n'], packet['a']
    messages = len(packet['ciphertext'])
    assert 2 <= n <= 32 and len(packet['sites']) == a and len(packet['crib']) == messages
    assert n*a+sum(map(len, packet['crib'])) < 2048
    assert len(set(packet['sites'])) == a and all(0 <= s < n for s in packet['sites'])
    if names is None:
        names = packet['names']
    if cells is None:
        cells = [(x, t, s) for x, row in packet['moves'] for t, s in enumerate(row)]
    assert all(0 <= site < n and 0 <= glyph < n for site, glyph in names)
    assert all(0 <= x < a and 0 <= t < n and 0 <= s < n for x, t, s in cells)
    lines = [f'{n} {a} {messages}', ' '.join(map(str, packet['sites'])), str(len(names))]
    lines.extend(f'{site} {glyph}' for site, glyph in names)
    lines.append(str(len(cells)))
    lines.extend(f'{x} {t} {s}' for x, t, s in cells)
    for crib, cipher in zip(packet['crib'], packet['ciphertext'], strict=True):
        lines.append(str(len(crib)))
        lines.extend(f'{-1 if x is None else x} {glyph}' for x, glyph in zip(crib, cipher, strict=True))
    path.write_text('\n'.join(lines)+'\n')


def solve(tag, packet, deadline, mode, **options):
    data = WORK/(tag+'.txt')
    keys = WORK/(tag+'.jsonl')
    info = WORK/(tag+'_engine.json')
    encode(data, packet, **options)
    metrics = worker(tag, [ENGINE, mode, data, keys, info, deadline-.70], deadline)
    if metrics['exit']:
        raise RuntimeError(f'{tag}: {metrics}, {Path(metrics["log"]["path"]).read_text()[-2000:]}')
    result = read(info)
    candidates = []
    import json
    with keys.open() as stream:
        for line in stream:
            candidate = json.loads(line) | dict(sites=packet['sites'])
            assert replay(packet, candidate, 'W4') == len(packet['crib'])
            candidates.append(candidate)
    assert len(candidates) == result['keys']
    return metrics | result | dict(key_output=pin(keys)), candidates


def exactness(deadline, pins):
    from ef1662_checks import literal_keys
    from np1671_worker import tiny_cases, wrong_row
    from sm1645_checks import packet

    baseline = read(OLD/'STAGE1.json')['exactness']['cases']
    cases = {}
    extras = [
        ('six_card_three_cycle', packet([2, 5, 4, 1, 0, 3], [[0, 4, 2, 1, 3, 5]], [[0]*12, [0]*8])),
        ('seven_card_four_cycle', packet([3, 4, 0, 1, 6, 2, 5], [[3, 1, 2, 5, 0, 4, 6]], [[0]*13, [0]*9])),
    ]
    for name, query in [*tiny_cases(), *extras]:
        began = awake()
        assert began < deadline
        expected, count = literal_keys(query)
        run, keys = solve('tiny_'+name, query, deadline, 'all')
        actual = {(tuple(key['q']), tuple(map(tuple, key['T']))): tuple(map(tuple, key['plaintext']))
                  for key in keys}
        assert run['status'] == ('EXHAUSTED' if expected else 'UNSAT'), (name, run['status'])
        assert len(actual) == len(keys) and actual == expected, (name, len(actual), len(expected))
        if name in baseline:
            assert (count, len(keys)) == (baseline[name]['literal_key_tuples'], baseline[name]['matching_keys'])
        cases[name] = dict(cards=query['n'], literal_key_tuples=count, matching_keys=len(keys),
                           exactness_awake_seconds=awake()-began, worker=run)
    assert len(cases) == 16 and len(baseline) == 14
    assert all(cases[name]['matching_keys'] == 0 for name in ('shuffle_empty', 'fully_supplied_impossible_shuffle'))

    query = read(ROOT/pins['fi29_crop']['path'])
    answer = read(ROOT/pins['fi29_opened_answer']['path'])
    planted = dict(q=answer['q'], T=answer['T'], plaintext=query['crib'], sites=query['sites'])
    assert all(plain[:len(known)] == known for plain, known in zip(answer['plaintext'], query['crib'], strict=True))
    assert replay(query, planted, 'W4') == 9
    archive = read(ROOT/pins['cube1651_fi29']['path'])['certificate']
    assert replay(query, archive, 'W4') == 9
    wrong_key, (letter, message, emission) = wrong_row(query, planted)

    cells = [(x, t, s) for x, row in enumerate(planted['T']) for t, s in enumerate(row)]
    changed = next((letter, t, source) for t, source in enumerate(wrong_key['T'][letter])
                   if source != planted['T'][letter][t])
    one_cell = [changed if (x, t) == changed[:2] else (x, t, source) for x, t, source in cells]
    bad_row = [(x, t, s) for x, row in enumerate(wrong_key['T']) for t, s in enumerate(row)]
    checks = {}
    for label, pin_cells, expected in (('planted', cells, 'SAT'), ('one_cell', one_cell, 'UNSAT'),
                                       ('one_legal_wrong_row', bad_row, 'UNSAT')):
        run, candidates = solve('known_'+label, query, deadline, 'first', names=list(enumerate(planted['q'])),
                                cells=pin_cells)
        assert run['status'] == expected, (label, run)
        if candidates:
            assert candidates == [planted]
        checks[label] = run

    return checkpoint('STAGE1', 'PASS', cases=cases, known_checks=checks, planted_replayed_messages=9,
                      cube1651_replayed_messages=9, changed_cell=dict(zip(('letter', 'site', 'source'), changed)),
                      legal_wrong_row=dict(letter=letter, first_mismatch_body=message+1,
                                           first_mismatch_emission=emission+1))


def prefix(tag, pin_entry, deadline):
    began = awake()
    packet = read(ROOT/pin_entry['path'])
    assert list(map(len, packet['crib'])) == CUTS and packet['a'] == 27 and not packet['names'] and not packet['moves']
    assert packet['sites'] == [packet['n']*x//27 for x in range(27)]
    assert all(isinstance(x, int) for line in packet['crib'] for x in line)
    run, candidates = solve(tag, packet, deadline, 'first')
    run['inclusive_awake_seconds'] = awake()-began
    run['nodes_per_cpu_second'] = run['nodes']/max(run['cpu_seconds'], 1e-9)
    run['nodes_per_awake_second'] = run['nodes']/max(run['inclusive_awake_seconds'], 1e-9)
    frequencies = [sum(row.count(x) for row in packet['crib']) for x in range(27)]
    counts = run['letter_nodes']
    run['letter_profile'] = [
        dict(letter=x, frequency=frequencies[x], nodes=counts[x], deepest=run['letter_deepest_depth'][x])
        for x in sorted(range(27), key=lambda x: (-counts[x], x))
    ]
    certificate = None
    if candidates:
        assert run['status'] == 'SAT' and len(candidates) == 1
        certificate = WORK/(tag+'_certificate.json')
        write(certificate, dict(certificate=candidates[0]))
        run['certificate'] = pin(certificate)
        run['replayed_messages'] = 9
    return run, certificate


def ending(tag, deadline, entry, certificate, pins, shuffle=False):
    output = WORK/(tag+'_result.json')
    metrics = WORK/(tag+'_metrics.json')
    assets = Path(pins['lm_fi']['path']).parent
    assert shutil.disk_usage(WORK).free >= 6*GIB
    resources = worker(tag, [sys.executable, '-B', ROOT/'scripts/ef1662_ending.py', output,
                            deadline-.55, ROOT/entry['path'], certificate, assets, 'fi',
                            'eager' if shuffle else 'stock', metrics], deadline)
    decision = read(output) if output.exists() else {}
    for key in (decision.get('certificate'), decision.get('witness')):
        if key is not None:
            assert replay(read(ROOT/entry['path']), key, 'W4') == 9
    status = 'TIME_CAP' if resources['watchdog'] else decision.get('status', 'ERROR')
    if resources['exit'] and not resources['watchdog']:
        raise RuntimeError(f'{tag}: {resources}')
    if status == 'RUNNING':
        status = 'TIME_CAP'
    return resources | dict(status=status, evidence=pin(output) if output.exists() else None,
                            ending_metrics=pin(metrics) if metrics.exists() else None,
                            legal_endings=decision.get('endings_found'), c1_rule=decision.get('rule'),
                            selected=decision.get('certificate') is not None), output


def commit_seal():
    path = OUT/'FI31_SEAL.json'
    subprocess.run(['git', 'add', str(path)], check=True, cwd=ROOT, env=environment())
    subprocess.run([sys.executable, '-B', 'scripts/check_artifact_budget.py'], check=True, cwd=ROOT,
                   env=environment())
    subprocess.run(['git', 'commit', '-m', 'Seal step 1673 Finnish practice decision', '--', str(path)],
                   check=True, cwd=ROOT, env=environment())
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True, cwd=ROOT).strip()


def finnish(pins, answer, deadline):
    run, cert = prefix('fi31', pins['fi31_crop'], deadline)
    ending_run, output = None, None
    status = run['status']
    if cert is not None and awake() < deadline-.7:
        ending_run, output = ending('fi31_ending', deadline, pins['fi31_full'], cert, pins)
        status = ending_run['status']
    elif cert is not None:
        status = 'TIME_CAP'
    seal = checkpoint('FI31_SEAL', 'SEALED', decision=status,
                      prefix_certificate=run.get('certificate'), prefix_engine=pin(WORK/'fi31_engine.json'),
                      ending=ending_run['evidence'] if ending_run else None, freeze=pin(OUT/'FREEZE.json'))
    grade, seal_commit = None, None
    if status == 'C1_PICK':
        seal_commit = commit_seal()
        from gp1581_grade import grade_plant

        assert pin(output) == seal['ending']
        assert pin(ROOT/answer['path']) == answer
        key = read(output)['certificate']
        grade = grade_plant(read(ROOT/pins['fi31_public']['path']), read(ROOT/answer['path']),
                            key, key['plaintext'], sum(CUTS))
        status = 'PASS' if grade['passed'] else 'GRADE_FAILED'
    checkpoint('STAGE4', status, prefix=run, ending=ending_run, seal_commit=seal_commit, grade=grade)
    return status, cert


def main():
    os.environ.update(environment())
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    began = process_time()
    assert read(OUT/'STAGE0.json')['status'] == 'PASS'
    pins, answer = verified_pins()

    deadline = begin('STAGE1', required_after=sum(CAPS[k] for k in STAGES))
    build = worker('build', ['clang++', '-std=c++20', '-O2', '-Wall', '-Wextra', '-pedantic',
                             ROOT/'scripts/od1673_search.cpp', '-o', ENGINE], deadline)
    assert build['exit'] == 0, (WORK/'build.log').read_text()
    exactness(deadline, pins)
    freeze(pins, answer, build)
    result = {}
    for tag, following in (('fi29', 8400), ('en31', 6600)):
        stage = STAGES[tag]
        deadline = begin(stage, CAPS[tag], required_after=following)
        run, cert = prefix(tag, pins[f'{tag}_crop'], deadline)
        status = 'PASS' if cert is not None else run['status']
        checkpoint(stage, status, worker=run, stock_awake_seconds=STOCK)
        result[tag] = status
        if status != 'PASS':
            break
    if result.get('en31') == 'PASS':
        deadline = begin('STAGE4', CAPS['fi31'], required_after=CAPS['fi31_shuffle'])
        result['fi31'], cert = finnish(pins, answer, deadline)
        if result['fi31'] == 'PASS':
            deadline = begin('STAGE4_SHUFFLE', CAPS['fi31_shuffle'])
            shuffle, _ = ending('fi31_shuffle', deadline, pins['fi31_shuffle_full'], cert, pins, shuffle=True)
            status = shuffle['status']
            silent = (shuffle['legal_endings'] == 0 and not shuffle['selected']
                      and status in ('UNSAT', 'TIME_CAP'))
            result['fi31_shuffle'] = status
            checkpoint('STAGE4_SHUFFLE', status, worker=shuffle, zero_key_shuffle=silent)
    for tag, stage in STAGES.items():
        if tag not in result:
            result[tag] = 'UNATTEMPTED'
            checkpoint(stage, 'UNATTEMPTED', awake_seconds=0, cpu_seconds=0,
                       reason='Preceding gate did not pass.')
    reads = 1 + int(result['fi31'] == 'PASS')
    control = read(OUT/'STAGE4_SHUFFLE.json')
    checkpoint(
        'TRACKED_ROW', 'RECORDED', date='2026-11-23', step=1673,
        solver='Name-free lazy starting-position DFS', width=4, readers='floor(n*x/27)', cards=[29,31],
        supplied_letters=sum(CUTS), stage_statuses=result, c1_reads_this_step=reads-1,
        total_distinct_sealed_reads_at_31=reads, exhausted_shuffles_at_31=1+int(
            control['status'] == 'UNSAT' and control.get('zero_key_shuffle', False)),
        frontier_cards=31 if control.get('zero_key_shuffle') else 29, caps_awake_seconds=CAPS,
        owner_recovery_gate_credit=0, controller_cpu_seconds=process_time()-began
    )


if __name__ == '__main__':
    main()
