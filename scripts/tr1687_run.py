"""Freeze, meter, and grade the 31-card synthetic top-row trials."""

import ctypes
from importlib.metadata import version
from math import prod
import os
from pathlib import Path
import resource
from secrets import token_hex
import shutil
import subprocess
import sys
from time import process_time, sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, replay, utc, write
from gp1581_runtime import pin, same_bytes
from wd1579_run import resident

WORK = ROOT/'generated/toprows31_1687'
OUT = ROOT/'results/toprows31_1687_20261123'
OLD1654 = ROOT/'results/cubefinish31_1654_20261123'
OLD1662 = ROOT/'results/eagerfinish31_1662_20261123'
LANE1 = ROOT.parent/'NoitaEyePuzzle'
ASSETS = LANE1/'generated/sf1593/assets'
FRESH = 'W4-31-FI1687-floor'
ARCHIVE = LANE1/'generated/smoothfinish31_1683/outputs/en31-proposal.json'
MAX_BYTES = 6*GIB
STAGE_SECONDS = (1200, 1200, 4500, 3600)
WORKER = ROOT/'scripts/tr1687_worker.py'
CONTROLLER_CPU_START = process_time()


def deadline():
    start = read(OUT/'START.json')
    return start['awake_start'] + start['hard_awake_seconds']


def disk_check():
    free = shutil.disk_usage(WORK).free
    if free < MAX_BYTES:
        raise OSError(f'{free:,} bytes free, below the 6 GiB disk floor')
    return free


def note(name, status, **fields):
    start = read(OUT/'START.json')
    now = awake()
    data = dict(status=status, utc=utc(), elapsed_awake_seconds=now-start['awake_start'],
                remaining_awake_seconds=deadline()-now, **fields)
    write(OUT/f'{name}.json', data)
    print(name, status, f"{data['elapsed_awake_seconds']:.2f}s", flush=True)
    return data


def stage(num, retry=False):
    now = awake()
    assert now < deadline()-120
    stop = min(deadline()-120, now + STAGE_SECONDS[num])
    attempt = '_RETRY' if retry else ''
    note(f'STAGE{num}{attempt}_START', 'RUNNING', budget_seconds=STAGE_SECONDS[num],
         free_bytes=disk_check(), deadline_awake=stop)
    return stop


def verified(spec):
    path = ROOT/spec['path']
    assert same_bytes(pin(path), spec), path
    return path


def worker(tag, mode, stop, *args):
    free_bytes = disk_check()
    assert awake() < stop < deadline()
    output = WORK/'outputs'/f'{tag}.json'
    log = WORK/'logs'/f'{tag}.log'
    assert not output.exists() and not log.exists()
    began, stamp = awake(), utc()
    print('Running', tag, 'at', stamp, flush=True)
    cmd = [PYTHON, '-B', WORKER, mode, output, stop, *args]
    rss, watchdog, usage = 0, None, None
    with log.open('x') as stream:
        child = subprocess.Popen(list(map(str, cmd)), cwd=ROOT, stdout=stream,
                                 stderr=subprocess.STDOUT, env=os.environ.copy())
    try:
        while True:
            pid, state, usage = os.wait4(child.pid, os.WNOHANG)
            if pid:
                break
            rss = max(rss, resident(child.pid))
            if rss >= MAX_BYTES or awake() >= stop:
                watchdog = 'MEMORY_CAP' if rss >= MAX_BYTES else 'TIME_CAP'
                child.kill()
                _, state, usage = os.wait4(child.pid, 0)
                break
            sleep(min(.5, max(.01, stop-awake())))
    finally:
        if usage is None:
            child.kill()
            _, state, usage = os.wait4(child.pid, 0)
        child.returncode = os.waitstatus_to_exitcode(state)
    data = read(output) if output.exists() else {}
    status = watchdog or ('ERROR' if child.returncode else data.get('status', 'ERROR'))
    record = note('RUN_'+tag, status, started_utc=stamp, mode=mode, awake_seconds=awake()-began,
                  cap_seconds=stop-began, cpu_seconds=usage.ru_utime+usage.ru_stime,
                  peak_rss_bytes=max(rss, usage.ru_maxrss), disk_free_bytes=free_bytes,
                  reaped=True, exit_code=child.returncode,
                  output=pin(output) if output.exists() else None)
    if status == 'ERROR':
        print(log.read_text()[-4000:], file=sys.stderr, flush=True)
    return record, data, output


def freeze():
    from tr1687_sat import ARM_SECONDS, EAGER_SECONDS, LADDER, LADDER_SECONDS, SMOOTH_SECONDS

    stop = stage(0)
    prior = read(OLD1662/'FREEZE.json')
    generator = OLD1654/'FI_FREEZE.json'
    settings = read(generator)
    for spec in [settings['source'], settings['detector'], *settings['inputs'], *settings['files']]:
        verified(spec)
    targets = {label: {variant: {key: pin(verified(spec)) for key, spec in specs.items()}
                       for variant, specs in prior['inputs'][label].items()}
               for label in ('en', 'fi')}
    assert targets['fi']['plant']['crop']['sha256'] == targets['fi']['shuffle']['crop']['sha256']
    opened = read(OLD1662/'EN_OPENED.json')
    assert opened['planted_key_match']
    en_key = pin(verified(opened['result']['worker']['output']))
    archived = read(ARCHIVE)
    window = archived['selection']
    assets = [pin(verified(spec)) for spec in prior['assets']['fi']]
    assert all((ROOT/spec['path']).parent == ASSETS for spec in assets)
    assert prior['caps_awake_seconds']['shuffle'] == EAGER_SECONDS
    files = [pin(ROOT/'scripts'/name) for name in
             ('tr1687_run.py', 'tr1687_worker.py', 'tr1687_smoother.py', 'tr1687_rank.py',
              'tr1687_sat.py', 'tr1687_checks.py', 'sf1683_proposal.py', 'ef1662_ending.py',
              'wd1579_lazy.py', 'fm1577_encoding.py', 'cp1589_worker.py', 'lg1603_worker.py')]
    plan = note('FREEZE', 'FROZEN', width=4, cards=31, known_letters=899,
                readers='floor(31*x/27), x=0..26', cuts=prior['cuts'],
                ranking=dict(
                    score='Float64 sum over displaced slots of log(max(arc_weight,1e-250)) minus the matching diagonal log weight. Converted from full pull arcs into move rows after the +1 advance.',
                    eligibility='Complete W4 permutations compatible with step 1683 exact opening arc mask. Include identity.',
                    tie_order='Identity, then support size, lexicographic support, lexicographic derangement.',
                    smoother='Step 1683 forward/backward update, 3 restarts, 160 passes each maximum. Take first lowest unrounded loss seen within 120 awake seconds.',
                    archived_en_diagnostic=dict(input=pin(ARCHIVE),
                                                restart=window['restart'], iteration=window['iteration']),
                    retained='Float64 weights, exact masks and all planted row ranks, including the archived English snapshot.'),
                domains=dict(ladder=LADDER, per_m_awake_seconds=LADDER_SECONDS,
                             full_formula='Eager legal completion for all nine bodies at once. Largest domains narrow arc unions before stock construction. Row-choice clauses enforce complete choices and a gate per smaller m. Retain learned clauses across rungs.',
                             stock_sat_seed=1409, conflicts_per_slice=240, whole_move_cubes=False),
                caps=dict(arm_seconds=ARM_SECONDS, smoother_seconds=SMOOTH_SECONDS,
                          smoother_worker_seconds=135, random_and_ranked_sat='Same allowance of 850 minus the elapsed smoother worker seconds',
                          stage_seconds=STAGE_SECONDS, eager_shuffle_seconds=EAGER_SECONDS,
                          maximum_opened_case_seconds=2*ARM_SECONDS,
                          maximum_sealed_shuffle_seconds=ARM_SECONDS+EAGER_SECONDS),
                random_control=dict(seeds=dict(en=1687011, fresh_fi=1687012, sealed_fi=1687013),
                                    rule='Independent uniform permutation of every eligible row domain using NumPy default_rng (PCG64). Same stock phases and entire SAT ladder.',
                                    gate='Control finds no key at or below the ranked winning m. A later witness inside that smaller cut also fails.'),
                acceptance='First legal full key with independent exact encryption and decryption of all nine bodies and full agreement with the 899 supplied letters.',
                opened_gate='Both opened plants must recover every plaintext letter within the frozen cap and both random controls must pass. Grade against the opened answers only after ranking and search outputs.',
                sealed_gate='Run both matched inputs only if the opened gate passes. Share rankings because the prefixes are byte-identical. If shuffle has no accepted key, run the frozen 1662 eager solver for 1800 s, with a phase-only plant crop hint when available. Any independently replayed shuffle key counts, including an eager witness without C1 selection. Caps are unresolved.',
                sealed_grading='Seal both search outputs and any eager output in a local Git commit before opening the Finnish answer. Grade an accepted plant key for exact plaintext and every used row. Preserve sealing if no plant key.',
                paths=targets, english_opened_answer=en_key, sealed_finnish_answer_commitment=prior['answer_commitments']['fi'],
                fresh_finnish=dict(id=FRESH, generation_plan=pin(generator), master_seed_hex=token_hex(32),
                                   generation='Unchanged 1654 generator and source law, with a new recorded 32-byte master seed and new task-local output paths. Opened development packet.'),
                predecessors=[pin(OLD1662/'FREEZE.json'), pin(OLD1662/'EN_OPENED.json'),
                              pin(OLD1662/'TRACKED_ROW.json'), pin(OLD1654/'FI_GENERATION.json')],
                assets=assets, files=files, python=sys.version,
                packages={name: version(name) for name in ('numpy', 'scipy', 'python-sat')},
                scope='Synthetic practice only. The 1654 public geometry summaries are used solely by the synthetic generator. No Eye ciphertext, private fixture, or later lane runs.')
    run, data, _ = worker('fresh-generate', 'generate', min(stop, awake()+120), OUT/'FREEZE.json')
    note('STAGE0', run['status'], fresh_generation=data, worker=run)
    return plan


def soundness(retry=False):
    stop = stage(1, retry=retry)
    if retry:
        plan = read(OUT/'FREEZE.json')
        updated = {'tr1687_checks.py', 'tr1687_run.py'}
        note('SOUNDNESS_AMENDMENT', 'FROZEN',
             reason='The independent literal test helper enumerates without fixed reset names or moves. Filter its projected keys by both types of pins before comparing to SAT. The retry gets a separate worker tag. Puzzle inputs, scores, budgets, solver and acceptance are unchanged.',
             original=[spec for spec in plan['files'] if Path(spec['path']).name in updated],
             amended=[pin(ROOT/'scripts'/name) for name in sorted(updated)])
    run, data, _ = worker('tiny-retry' if retry else 'tiny', 'tiny', stop)
    note('STAGE1' if run['status'] == 'PASS' else 'STAGE1_INITIAL_FAILURE',
         run['status'], worker=run, exactness=data)
    return run['status'] == 'PASS'


def rank(tag, plan, crop, stop, archived=False):
    tables = WORK/'outputs'/f'{tag}-tables.npz'
    archive = plan['ranking']['archived_en_diagnostic']
    args = (archive['restart'], archive['iteration']) if archived else ()
    run, result, output = worker(tag+'-rank', 'smooth', min(stop, awake()+135),
                                 crop, tables, plan['random_control']['seeds'][tag], *args)
    assert result.get('status') == 'RANKED', run['status']
    return dict(run=run, result=result, output=output, tables=tables)


def measure(tag, data, crop, answer, archived=False):
    import numpy as np
    from tr1687_rank import measure as rank_rows

    with np.load(data['tables']) as arrays:
        rows = rank_rows(arrays['weights'], arrays['mask'], answer, read(crop))
        history = (rank_rows(arrays['archived_weights'], arrays['mask'], answer, read(crop))
                   if archived and 'archived_weights' in arrays else None)
    if history is not None:
        assert [row['best_row'] for row in history] == read(ARCHIVE)['key']['T']
    used = [row for row in rows if row['used']]
    largest = max(row['rank'] for row in used)
    record = dict(used_rows=len(used), cover_m=largest,
                  cover_product=str(prod(min(largest, row['eligible']) for row in rows)),
                  missed={row['row']: row['rank'] for row in used if row['rank'] != 1},
                  prefix_used_rows=sum(row['prefix_used'] for row in rows), rows=rows,
                  archived=dict(cover_m=max(row['rank'] for row in history if row['used']),
                                missed={row['row']: row['rank'] for row in history
                                        if row['used'] and row['rank'] != 1}, rows=history)
                  if history is not None else None)
    stats = WORK/'outputs'/f'{tag}-row-ranks.json'
    write(stats, record)
    return record, pin(stats)


def grade(packet, accepted, answer):
    if accepted is None:
        return None
    assert replay(packet, accepted, 'W4') == len(packet['ciphertext']) == 9
    text, expect = accepted['plaintext'], answer['plaintext']
    used = {x for body in expect for x in body[:-1]}
    correct = sum(x == y for body, expected in zip(text, expect, strict=True)
                  for x, y in zip(body, expected, strict=True))
    used_errors = [x for x in sorted(used) if accepted['T'][x] != answer['T'][x]]
    return dict(correct=correct, expected=sum(map(len, expect)), used_errors=used_errors,
                used_rows=len(used), exact_plaintext=text == expect, exact_nine_replays=True)


def searched(tag, plan, full, ranking, kind, stop):
    cap = plan['caps']['arm_seconds'] - ranking['run']['awake_seconds']
    worker_receipt, result, output = worker(tag, 'search', min(stop, awake()+cap),
                                           full, ranking['output'], kind)
    keys = ('build_seconds', 'rounds', 'active_round', 'cnf', 'domain_clauses',
            'domain_variables', 'sat')
    summary = {k: result[k] for k in keys if k in result}
    summary['legal_key'] = result.get('certificate') is not None
    return dict(worker=worker_receipt, **summary), result, output


def opened(plan):
    stop = stage(2)
    en = plan['paths']['en']['plant']
    fresh = read(OUT/'STAGE0.json')['fresh_generation']
    paths = [(ROOT/en['full']['path'], ROOT/en['crop']['path'], plan['english_opened_answer']),
             (WORK/'inputs'/f'{FRESH}.json', WORK/'inputs'/f'{FRESH}-prefix.json',
              fresh['answer_commitment'])]
    outcomes = {}
    for tag, (full, crop, answer_pin) in zip(('en', 'fresh_fi'), paths, strict=True):
        assert awake() < stop
        ranked = rank(tag, plan, crop, stop, archived=tag == 'en')
        answer_data = read(verified(answer_pin))
        answer = answer_data['certificate'] if tag == 'en' else answer_data
        report, report_pin = measure(tag, ranked, crop, answer, archived=tag == 'en')
        stats = {k: report[k] for k in ('used_rows', 'prefix_used_rows', 'cover_m',
                                        'missed', 'cover_product')}
        if report['archived'] is not None:
            stats['archived'] = {k: report['archived'][k] for k in ('cover_m', 'missed')}
        note(tag.upper()+'_RANKS', 'MEASURED', **stats,
             all_ranks=report_pin, rank_tables=pin(ranked['tables']),
             proposal_matches=ranked['result']['proposal_matches'],
             smoother=ranked['result']['metrics'], runner=ranked['run'])
        primary, result, _ = searched(tag+'-top', plan, full, ranked, 'smoother', stop)
        control, random, _ = searched(tag+'-random', plan, full, ranked, 'random', stop)
        grading = grade(read(full), result.get('certificate'), answer)
        if random.get('certificate') is not None:
            assert replay(read(full), random['certificate'], 'W4') == 9
        m = result['rounds'][-1]['m'] if grading else None
        control_m = random['rounds'][-1]['m'] if random.get('certificate') else None
        smaller_key = control_m is not None and m is not None and (
            control_m <= m or all(row in options[:m] for row, options in
                                 zip(random['certificate']['T'], ranked['result']['random'], strict=True)))
        checked_control = control['worker']['status'] in ('SAT', 'DOMAINS_UNSAT', 'ROOT_UNSAT', 'TIME_CAP')
        gate = bool(grading and grading['exact_plaintext'] and checked_control and not smaller_key)
        outcomes[tag] = note(tag.upper()+'_PILOT', 'PASS' if gate else 'FAIL', ranks=stats,
                             ranked=primary, control=control, opened_grade=grading,
                             rank_seconds=ranked['run']['awake_seconds'], winning_m=m,
                             control_key_m=control_m, control_key_at_winning_m=smaller_key)
    return note('STAGE2', 'PASS' if all(row['status']=='PASS' for row in outcomes.values()) else 'STOP',
                pilots=outcomes)


def sealed(plan):
    from cf1583_worker import prefix_packet

    stop = stage(3)
    paths = plan['paths']['fi']
    plant, shuffle = (ROOT/paths[variant]['full']['path'] for variant in ('plant', 'shuffle'))
    crop = ROOT/paths['plant']['crop']['path']
    ranked = rank('sealed_fi', plan, crop, stop)
    plant_run, plant_result, _ = searched('sealed-plant', plan, plant, ranked, 'smoother', stop)
    shuffle_run, shuffle_result, _ = searched('sealed-shuffle', plan, shuffle, ranked, 'smoother', stop)
    key = plant_result.get('certificate')
    shuffled_key = shuffle_result.get('certificate')
    fallback = None
    if shuffled_key is None:
        prior = '-'
        if key is not None:
            prior = WORK/'outputs/sealed-plant-crop.json'
            query = prefix_packet(read(plant))
            prior_key = key | dict(plaintext=query['crib'])
            assert replay(query, prior_key, 'W4') == 9
            write(prior, dict(certificate=prior_key))
        metrics = WORK/'outputs/sealed-eager-metrics.json'
        eager_stop = min(stop-25, awake()+plan['caps']['eager_shuffle_seconds'])
        run, result, _ = worker('sealed-eager', 'eager', eager_stop, shuffle, ASSETS, prior, metrics)
        fallback = dict(worker=run, endings_found=result.get('endings_found'), rule=result.get('rule'),
                        exhausted=result.get('exhausted', False),
                        metrics=pin(metrics) if metrics.exists() else None)
        shuffled_key = result.get('certificate') or result.get('witness')
    if shuffled_key is not None:
        assert replay(read(shuffle), shuffled_key, 'W4') == 9
    silent = bool(shuffled_key is None and fallback and fallback['exhausted'])
    seal = note('SEALED_OUTPUTS', 'SEALED', plant=plant_run, shuffle=shuffle_run,
                eager=fallback, legal_shuffle_key=shuffled_key is not None, exhausted_shuffle=silent,
                rank=ranked['run'], ranking_tables=pin(ranked['tables']),
                committed_answer_pin=plan['sealed_finnish_answer_commitment'], answer_opened=False)
    seal_file = OUT/'SEALED_OUTPUTS.json'
    push_paths = [OUT, *(ROOT/spec['path'] for spec in plan['files']
                         if Path(spec['path']).name.startswith('tr1687_'))]
    subprocess.run(['git', 'add', '--', *map(str, push_paths)], cwd=ROOT, check=True)
    subprocess.run([PYTHON, '-B', ROOT/'scripts/check_artifact_budget.py'], cwd=ROOT, check=True)
    subprocess.run(['git', 'commit', '-m', 'Seal the Finnish 31-card top-row practice outputs'],
                   cwd=ROOT, check=True)
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    committed = subprocess.check_output(['git', 'show', f'{commit}:{seal_file.relative_to(ROOT)}'], cwd=ROOT)
    assert committed == seal_file.read_bytes()
    result = None
    if key is not None:
        assert awake() < stop
        answer = read(verified(plan['sealed_finnish_answer_commitment']))
        result = grade(read(plant), key, answer)
    passed = bool(result and result['exact_plaintext'] and not result['used_errors'] and silent)
    return note('STAGE3', 'PASS' if passed else 'UNRESOLVED' if not silent or not key else 'FAIL',
                seal_commit=commit, seal=pin(seal_file), answer_opened=result is not None,
                grade=result, legal_shuffle_key=seal['legal_shuffle_key'], exhausted_shuffle=silent)


def resources():
    runs = [read(path) for path in OUT.glob('RUN_*.json')]
    return note('RESOURCES', 'RECORDED', worker_count=len(runs),
                worker_cpu_seconds=sum(row['cpu_seconds'] for row in runs),
                worker_awake_seconds=sum(row['awake_seconds'] for row in runs),
                controller_cpu_seconds=process_time()-CONTROLLER_CPU_START,
                peak_rss_bytes=max((row['peak_rss_bytes'] for row in runs), default=0),
                ending_free_disk_bytes=shutil.disk_usage(WORK).free,
                all_workers_reaped=all(row['reaped'] for row in runs))


def environment():
    for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        os.environ[key] = '1'
    for key in ('TMPDIR', 'TMP', 'TEMP'):
        os.environ[key] = str(WORK/'tmp')
    for key in ('XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX', 'CLANG_MODULE_CACHE_PATH'):
        os.environ[key] = str(WORK/'cache')
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'


def main():
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    environment()
    part, = sys.argv[1:]
    if part == 'setup':
        freeze()
    elif part in ('soundness', 'soundness-retry'):
        assert read(OUT/'STAGE0.json')['status'] == 'PASS'
        assert soundness(retry=part == 'soundness-retry')
    elif part == 'pilots':
        assert read(OUT/'STAGE1.json')['status'] == 'PASS'
        plan = read(OUT/'FREEZE.json')
        outcome = opened(plan)
        if outcome['status'] == 'PASS':
            sealed(plan)
        else:
            note('STAGE3', 'SKIPPED_OPENED_GATE', answer_opened=False, sealed_plant_run=False,
                 matched_shuffle_run=False)
        resources()
    else:
        raise ValueError(part)


if __name__ == '__main__':
    main()
