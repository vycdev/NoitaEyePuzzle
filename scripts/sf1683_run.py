"""Meter, freeze and grade step 1683's synthetic practice-puzzle stages."""

from importlib.metadata import version
from hashlib import sha256
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, draw_row, read, replay, utc, write
from gp1581_runtime import pin, same_bytes
from lg1603_runtime import environment
from wd1579_run import resident

OUT = ROOT/'results/smoothfinish31_1683_20261123'
WORK = ROOT/'generated/smoothfinish31_1683'
LANE2 = ROOT.parent/'NoitaEyePuzzle-lane2'
LANE3 = ROOT.parent/'NoitaEyePuzzle-lane3'
ASSETS = ROOT/'generated/sf1593/assets'
CAPS = dict(setup=1800, build=180, exactness=240, pilot=2700, proposal=125, finish=240,
            english=900, finnish=2700, shuffle=1800)
LIMIT = 6*GIB
RESERVE = 180
CUTS = [86, 89, 103, 88, 119, 108, 103, 104, 99]
CONTROL_SEED = 168329


def origin_and_end():
    start = read(OUT/'START.json')
    return start['start_awake'], start['start_awake'] + start['hard_awake_seconds']


def checkpoint(label, status, **fields):
    now = awake()
    origin, end = origin_and_end()
    row = dict(utc=utc(), elapsed_awake_seconds=now-origin, remaining_awake_seconds=end-now,
               status=status, **fields)
    write(OUT/(label+'.json'), row)
    print(label, status, f'{now-origin:.3f} s', flush=True)
    return row


def begin(stage, limit, *, anchored=False):
    now = awake()
    origin, end = origin_and_end()
    stop = min((origin if anchored else now)+limit, end-RESERVE)
    if now >= stop:
        raise TimeoutError(f'Awake limit before stage {stage}')
    checkpoint(f'STAGE{stage}_START', 'RUNNING', deadline_awake=stop,
               disk_free_bytes=shutil.disk_usage(WORK).free)
    return stop


def child(tag, mode, stage_stop, cap, *args):
    output = WORK/'outputs'/(tag+'.json')
    prior = OUT/f'RUN_{tag}.json'
    if prior.is_file():
        return read(prior), read(output) if output.is_file() else {}, output
    free = shutil.disk_usage(WORK).free
    started, stamp = awake(), utc()
    stop = min(stage_stop, started+cap, origin_and_end()[1]-RESERVE)
    if free < LIMIT or stop-started < 1:
        code = 'DISK_FLOOR' if free < LIMIT else 'TIME_CAP'
        return checkpoint('RUN_'+tag, code, launched=False, free_bytes=free), {}, output
    env = environment()
    env.update({name: str(WORK/'tmp') for name in ('TMPDIR', 'TMP', 'TEMP')})
    env.update({name: str(WORK/'cache') for name in ('XDG_CACHE_HOME', 'PYTHONPYCACHEPREFIX',
                                                     'CLANG_MODULE_CACHE_PATH')})
    if mode in ('cr1657_ending.py', 'ef1662_ending.py'):
        command = [ROOT/'scripts'/mode, output, stop, *args]
    else:
        command = [ROOT/'scripts/sf1683_worker.py', mode, output, stop, *args]
    log = WORK/'logs'/(tag+'.log')
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    print('Launching', tag, stamp, flush=True)
    with log.open('x') as stream:
        proc = subprocess.Popen([str(PYTHON), '-B', *map(str, command)], cwd=ROOT, env=env,
                                stdout=stream, stderr=subprocess.STDOUT)
    usage, watchdog, peak, last = None, None, 0, started
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            peak = max(peak, resident(proc.pid))
            now = awake()
            if now >= stop or peak > LIMIT:
                watchdog = 'MEMORY_CAP' if peak > LIMIT else 'TIME_CAP'
                proc.kill()
                _, state, usage = os.wait4(proc.pid, 0)
                break
            if now-last >= 45:
                print('Running', tag, f'{now-started:.1f} s', flush=True)
                last = now
            sleep(.25)
    finally:
        if usage is None:
            proc.kill()
            _, state, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(state)
    peak = max(peak, usage.ru_maxrss)
    row = read(output) if output.is_file() else {}
    status = ('MEMORY_CAP' if peak > LIMIT else watchdog
              or ('ERROR' if proc.returncode else row.get('status', 'ERROR')))
    if status == 'ERROR':
        print(log.read_text()[-5000:], file=sys.stderr, flush=True)
    run = checkpoint('RUN_'+tag, status, launched=True, reaped=True, free_bytes=free,
                     cap_seconds=cap, started_utc=stamp, deadline_awake=stop,
                     awake_seconds=awake()-started, cpu_seconds=usage.ru_utime+usage.ru_stime,
                     peak_rss_bytes=peak, return_code=proc.returncode, watchdog=watchdog,
                     args=list(map(str, command)), output=pin(output) if output.is_file() else None)
    return run, row, output


def build_stage0():
    from random import Random
    from sf1683_checks import packet_for

    stop = begin(0, CAPS['setup'], anchored=True)
    rng = Random(168300)
    n, a = 31, 27
    q = rng.sample(range(n), n)
    rows = [draw_row(rng, n, 'W4') for _ in range(a)]
    text = [[rng.randrange(a) for _ in range(k)] for k in CUTS]
    crop, seed = WORK/'tmp/build-crop.json', WORK/'tmp/build-seed.json'
    write(crop, packet_for(n, text, q, rows))
    write(seed, dict(key=dict(q=q, T=rows)))
    run, row, _ = child('size31', 'build', stop, CAPS['build'], crop, seed, 6)
    assert run['status'] == 'BUILT', run['status']
    assert row['added_cnf']['clauses'] <= 1200 and run['peak_rss_bytes'] <= LIMIT
    return run, row


def verify(path, expected):
    actual = pin(path)
    if not same_bytes(actual, expected):
        raise ValueError(f'Input pin changed: {path}')
    return actual


def archived_proposal():
    from fm1577_common import legal
    from sf1683_proposal import match_counts

    archive = ROOT/'generated/tq1283/v2'
    stem = archive/'outputs/p29_en_known75'
    packet_path = archive/'inputs/p29_en_known75.json'
    warm_path, native_path = stem.with_suffix('.warm'), stem.with_suffix('.native_output')
    packet = read(packet_path)
    n, a = packet['n'], packet['a']
    readers = packet['readers']
    cuts = [next((i for i, letter in enumerate(body) if letter is None), len(body))
            for body in packet['crib']]
    crop = dict(crib=[body[:k] for body, k in zip(packet['crib'], cuts, strict=True)],
                ciphertext=[body[:k] for body, k in zip(packet['ciphertext'], cuts, strict=True)],
                sites=readers)
    warm = list(map(int, warm_path.read_text().split()))
    assert len(warm) == n*(a+1)
    key = dict(q=warm[:n], T=[warm[(x+1)*n:(x+2)*n] for x in range(a)])
    with native_path.open() as stream:
        assert next(stream).strip() == 'TQ1283 1'
        assert list(map(int, next(stream).split())) == [n, a, len(cuts)]
        selected_seconds = float(next(stream).split()[1])
        next(stream)
        finish_rows = [list(map(int, next(stream).split())) for _ in range(a)]
    assert all(legal(row, x, readers, 'L1249', n) for x, row in enumerate(key['T']))
    hits = sum(match_counts(crop, key))
    same = sum(a == b for a, b in zip(key['T'], finish_rows, strict=True))
    assert (hits, sum(cuts), same) == (706, 766, 25)
    return dict(matches=hits, supplied=sum(cuts), correct_rows=same, rows=a,
                annealer_selected_at_seconds=selected_seconds,
                input_pins=list(map(pin, (packet_path, warm_path, native_path))),
                call_path=['tq1283_v2_child.py', 'tq1283_soft.prepare', 'nh1266_soft.joint_relax',
                           'tq1283_search.cpp::roundsoft'],
                law='L1249 fixes row zero to identity and forbids all reader-to-reader consecutive repeats. Other rows enumerate identity, either three-cycle, and three pairings of two disjoint swaps. W4 has no implicit fixed row or reader-to-reader restriction and adds transpositions and four-cycles.')


def freeze():
    from sf1683_proposal import ITERATIONS, SEED, SMOOTH_SECONDS

    measured, size = build_stage0()
    archive = archived_proposal()
    prior = ROOT/'results/eagerfinish31_1662_20261123/FREEZE.json'
    prior_plan = read(prior)
    fallback_base = ROOT/'results/fallback770_1660_20261123'
    dev_base = ROOT/'results/rung800_1676_20261123'
    probe_path = ROOT/'results/rung800b_1678_20261123/PROBE780.json'
    dev, dev_inputs = read(dev_base/'DEVELOPMENT.json')['queries'], read(dev_base/'DEV_INPUTS.json')['inputs']
    probe = read(probe_path)['results']
    pilots = {}
    for tag, cut, stock in [('en0', 800, dev), ('fi0', 800, dev),
                             ('en1', 780, probe), ('fi1', 780, probe)]:
        prefix = stock[tag]['prefix']
        crop, key = prefix['cropped'], dev_inputs[tag]['opened_answer']
        pilots[f'{tag}-{cut}'] = dict(
            crop=verify(LANE3/crop['path'], crop), planted=verify(LANE3/key['path'], key),
            known=cut, stock_seconds=prefix['first_verified_awake_seconds'])
    row = read(fallback_base/'BENCH_PROTOCOL.json')['inputs']['trial-en0']
    stock = read(fallback_base/'STAGE2.json')['en0'][0]
    assert stock['arm'] == 'A'
    pilots['en0-770'] = dict(crop=verify(LANE3/row['crop']['path'], row['crop']),
                             planted=verify(LANE3/row['answer']['path'], row['answer']),
                             known=770, stock_seconds=stock['first_verified_prefix_seconds'])

    assets = {lang: [verify(ASSETS/Path(spec['path']).name, spec) for spec in specs]
              for lang, specs in prior_plan['assets'].items()}
    assert awake() < origin_and_end()[0]+CAPS['setup']
    plan = checkpoint(
        'FREEZE', 'FROZEN', radius=6, caps_awake_seconds=CAPS, crops=CUTS,
        resource_limits=dict(child_memory_bytes=LIMIT, min_free_disk_bytes=LIMIT,
                             max_children=1, numerical_threads=1),
        proposal=dict(seed=SEED, max_iterations=ITERATIONS, smoother_cap=SMOOTH_SECONDS,
                      cap_includes_rounding=CAPS['proposal'], loss='minimum 1266 forward surrogate loss',
                      projection='Maximize summed log marginal weight over all W4 permutations with 0, 2, 3 or 4 displaced sites, independently for every letter. Ties follow support size, positions, then derangement order. Match names by Hungarian assignment.',
                      masks='Use only exact reset and adjacent-glyph arc facts from the stock opening root, plus explicit known names and moves if any. No implicit L1249 row-zero or reader restriction.',
                      archive=archive),
        sat=dict(formula='1651 stock eager W4 prefix on all supplied crops, without other formula changes.',
                 radius='Six differing complete move rows out of all rows. Reset name permutation is free. Use exact row indicators and a sequential counter, and prefer seed arcs as phases.',
                 radius_choice='Use the largest allowed radius if the synthetic 31-card build adds at most 1200 clauses and stays within 6 GiB. For 27 rows the count is safe at this width.',
                 size31_build=measured['output'], size31_metrics={k: size[k] for k in
                        ('stock_cnf', 'added_cnf', 'forced_changed', 'forced_same')},
                 conflict_slice=240, stock_sat_seed=1409),
        pilot=dict(cases=pilots, control_case='en0-800', random_seed=CONTROL_SEED, random_proposal_cap=10,
                   gate='Open English 31 only if at least 3/5 proposals differ on at most six used planted move rows and the random control finds no verified crop key within the same 240s finish cap. A used row is applied before a subsequent emission in a full planted body. Also report all-row and prefix-used distances. Solver enforces the radius over all rows.',
                   metric='Compare times to first independently verified exact crop key, inclusive of building. Report proposal time separately and charge it to end-to-end time.'),
        targets=prior_plan['inputs'], predecessor_freeze=pin(prior), assets=assets,
        english_opened_key=pin(LANE2/'generated/eagerfinish31_1662/outputs/en_opened.json'),
        finnish_answer_commitment=prior_plan['answer_commitments']['fi'],
        acceptance='Stock ending after all nine crop replays. Only frozen C1 R2 plus exact independent encryption and decryption of all nine bodies passes. English must match the opened text. Finnish requires at least 1007 of 1027 correct and exact equivalence for residuals, graded after plant and conditional matched eager shuffle output seal. An exhausted shuffle with no C1 pick is silent.',
        no_key='A timed-out search says no key within six rows was found by the cap. This is no proof of absence. A completed radius-only SAT refutation excludes just the neighborhood.',
        ending_reserve_seconds=60,
        sources=[pin(ROOT/'scripts'/name) for name in ('sf1683_proposal.py', 'sf1683_worker.py',
                 'sf1683_checks.py', 'sf1683_prefix.py', 'sf1683_run.py', 'rx1254_soft.py',
                 'nh1266_soft.py', 'tq1283_soft.py', 'tq1283_search.cpp', 'cu1651_worker.py',
                 'ls1649_prefix.py', 'fm1577_encoding.py', 'cr1657_ending.py', 'ef1662_ending.py',
                 'lg1603_worker.py', 'pf1474_select.py')],
        versions={name: version(name) for name in ('numpy', 'scipy', 'python-sat')},
        scope='Synthetic practice only. No reads of protected cohorts or the Finnish answer unless the Stage 4 output seal permits grading.')
    checkpoint('STAGE0', 'PASS', freeze=pin(OUT/'FREEZE.json'), size_run=measured)
    return plan


def validate_frozen(plan):
    for spec in plan['sources']:
        if spec['path'] != 'scripts/sf1683_run.py':
            verify(ROOT/spec['path'], spec)
            continue
        amendment = OUT/'RUNNER_CORRECTION.json'
        if not amendment.is_file():
            verify(ROOT/spec['path'], spec)
            continue
        correction = read(amendment)
        assert correction['original'] == spec
        before = subprocess.check_output(['git', 'cat-file', 'blob', correction['original_git_blob']],
                                         cwd=ROOT)
        assert (len(before), sha256(before).hexdigest()) == (spec['bytes'], spec['sha256'])
        verify(ROOT/spec['path'], correction['replacement'])


def check_stage1(plan):
    stop = begin(1, CAPS['exactness'])
    worker, row, _ = child('tiny', 'tiny', stop, CAPS['exactness'])
    if worker['status'] != 'PASS':
        return checkpoint('STAGE1', 'STOP', worker=worker)
    return checkpoint('STAGE1', 'PASS', worker=worker, **{k: v for k, v in row.items() if k != 'status'})


def score_proposal(crop, proposal, truth):
    n = crop['n']
    assert sorted(proposal['q']) == list(range(n))
    all_errors = [x for x, (p, t) in enumerate(zip(proposal['T'], truth['T'], strict=True))
                  if p != t]
    used = {x for body in truth['plaintext'] for x in body[:-1]}
    prefix_used = {x for body in crop['crib'] for x in body[:-1]}
    return dict(errors_all_rows=len(all_errors), rows_all=len(truth['T']),
                errors_used_rows=len(used.intersection(all_errors)), rows_used=len(used),
                errors_prefix_used_rows=len(prefix_used.intersection(all_errors)),
                rows_prefix_used=len(prefix_used), errors_by_letter_index=all_errors)


def finish(tag, crop, proposal, radius, stop, cap):
    run, result, path = child(tag, 'finish', stop, cap, crop, proposal, radius)
    status = run['status']
    if status == 'SAT':
        assert replay(read(crop), result['certificate'], 'W4') == len(read(crop)['crib'])
    return (dict(worker=run, status=status, finish_seconds=result.get('elapsed_seconds')
                 if status in ('SAT', 'RADIUS_UNSAT') else run.get('awake_seconds'),
                 build_seconds=result.get('build_seconds'), sat=result.get('sat'),
                 added_cnf=result.get('added_cnf'), fn_proven=status == 'RADIUS_UNSAT',
                 forced_changed=result.get('forced_changed'),
                 crop_replays=9 if status == 'SAT' else 0), path)


def power_pilot(plan):
    stop = begin(2, CAPS['pilot'])
    output = {}
    radius = plan['radius']
    for tag, spec in plan['pilot']['cases'].items():
        crop = Path(spec['crop']['path'])
        guess_run, guess, proposal = child(f'{tag}-proposal', 'smooth', stop, CAPS['proposal'], crop)
        if guess_run['status'] != 'LEGAL':
            return checkpoint('STAGE2', 'STOP', failure=guess_run, partial=output)
        packet = read(crop)
        truth = read(spec['planted']['path'])
        assert replay(packet, truth | dict(plaintext=packet['crib']), 'W4') == 9
        score = score_proposal(packet, guess['key'], truth)
        row, _ = finish(f'{tag}-finish', crop, proposal, radius, stop, CAPS['finish'])
        output[tag] = dict(**score, matches=sum(guess['matches']), supplied=spec['known'],
                           smoother_passes=guess['passes'], smooth_run=guess_run,
                           stock_seconds=spec['stock_seconds'], finish=row,
                           inclusive_seconds=guess_run['awake_seconds']+row['worker'].get('awake_seconds', 0))
        checkpoint(f'PILOT_{tag}', row['status'], **output[tag])
        if row['status'] not in ('SAT', 'RADIUS_UNSAT', 'TIME_CAP'):
            return checkpoint('STAGE2', 'STOP', failure=row['worker'], partial=output)
    case = plan['pilot']['control_case']
    crop = Path(plan['pilot']['cases'][case]['crop']['path'])
    worker, guess, proposal = child('random-proposal', 'random', stop, 10, crop, CONTROL_SEED)
    if worker['status'] != 'LEGAL':
        return checkpoint('STAGE2', 'STOP', failure=worker, partial=output)
    null, _ = finish('random-finish', crop, proposal, radius, stop, CAPS['finish'])
    truth = read(plan['pilot']['cases'][case]['planted']['path'])
    control = dict(**score_proposal(read(crop), guess['key'], truth), matches=sum(guess['matches']),
                   key=worker['output'], finish=null)
    count = sum(row['errors_used_rows'] <= radius for row in output.values())
    raw = sum(row['errors_all_rows'] <= radius for row in output.values())
    passed = count >= 3 and null['status'] in ('RADIUS_UNSAT', 'TIME_CAP')
    return checkpoint('STAGE2', 'PASS' if passed else 'STOP', radius=radius,
                      cases=output, random_control=control, within_radius_used=count,
                      within_radius_all=raw, required_within_radius=3)


def target_path(plan, language, cell, kind):
    spec = plan['targets'][language][cell][kind]
    path = LANE2/spec['path']
    verify(path, spec)
    return path


def ending(tag, full, prefix, language, stop, *, eager=False):
    script = 'ef1662_ending.py' if eager else 'cr1657_ending.py'
    metrics = WORK/'outputs'/f'{tag}-metrics.json'
    extra = ('eager', metrics) if eager else (metrics,)
    plant_cap = CAPS[{'en': 'english', 'fi': 'finnish'}[language]]
    return child(tag, script, stop, CAPS['shuffle'] if eager else plant_cap,
                 full, prefix, ASSETS, language, *extra)


def plant_run(plan, lang, stop, *, ending_retry=False):
    language = {'en': 'english', 'fi': 'finnish'}[lang]
    crop = target_path(plan, lang, 'plant', 'crop')
    full = target_path(plan, lang, 'plant', 'full')
    guess_run, guess, proposal = child(f'{lang}31-proposal', 'smooth', stop,
                                       CAPS['proposal'], crop)
    summary = dict(proposal=guess_run, hits=sum(guess.get('matches', ())),
                   supplied=sum(CUTS), proposal_passes=guess.get('passes'))
    if guess_run['status'] != 'LEGAL':
        return summary | dict(status=guess_run['status']), None, None
    reserved = plan['ending_reserve_seconds']
    row, prefix = finish(f'{lang}31-finish', crop, proposal, plan['radius'], stop-reserved,
                         CAPS[language]-reserved)
    summary['finish'] = row
    if row['status'] != 'SAT':
        return summary | dict(status=row['status']), None, None
    ending_tag = f'{lang}31-ending' + ('-language-fix' if ending_retry else '')
    worker, result, result_path = ending(ending_tag, full, prefix, lang, stop)
    summary['ending'] = dict(worker=worker, rule=result.get('rule'),
                             endings_found=result.get('endings_found'))
    if worker['status'] == 'C1_PICK':
        selected = result['certificate']
        assert replay(read(full), selected, 'W4') == 9
        if result['rule'] == 'R2':
            return summary | dict(status='R2', exact_message_replays=9), prefix, result_path
        return summary | dict(status='OTHER_C1_RULE'), None, None
    return summary | dict(status=worker['status']), None, None


def opened_english(plan, *, ending_retry=False):
    stop = (read(OUT/'STAGE3_START.json')['deadline_awake'] if ending_retry
            else begin(3, CAPS['english']))
    row, _, full_path = plant_run(plan, 'en', stop, ending_retry=ending_retry)
    if row['status'] != 'R2':
        return checkpoint('STAGE3', 'STOP', result=row)
    opened = plan['english_opened_key']
    verify(Path(opened['path']), opened)
    truth = read(opened['path'])['certificate']['plaintext']
    result = read(full_path)['certificate']['plaintext']
    correct = sum(p == t for a, b in zip(result, truth, strict=True)
                  for p, t in zip(a, b, strict=True))
    return checkpoint('STAGE3', 'PASS' if correct == 1027 else 'STOP',
                      result=row, correct=correct, characters=1027)


def sealed_finnish(plan):
    from gp1581_grade import grade_plant

    stop = begin(4, CAPS['finnish'])
    seal_settings = checkpoint('FI_PROTOCOL', 'FROZEN', protocol=pin(OUT/'FREEZE.json'),
                               effective_plant_deadline_awake=stop,
                               finish_radius=plan['radius'], shuffle_cap=CAPS['shuffle'])
    row, crop_key, full_key = plant_run(plan, 'fi', stop)
    if row['status'] != 'R2':
        checkpoint('FI_SEAL', 'SEALED', result=row, answer_opened=False, shuffle='SKIPPED',
                   protocol=seal_settings)
        return checkpoint('STAGE4', row['status'], result=row, answer_opened=False,
                          shuffle='SKIPPED', finnish_read=False)
    shuffle_stop = begin('4_SHUFFLE', CAPS['shuffle'])
    shuffle_crop = target_path(plan, 'fi', 'shuffle', 'crop')
    assert replay(read(shuffle_crop), read(crop_key)['certificate'], 'W4') == 9
    shuffle_full = target_path(plan, 'fi', 'shuffle', 'full')
    run, result, _ = ending('fi31-shuffle', shuffle_full, crop_key, 'fi', shuffle_stop,
                            eager=True)
    silent = run['status'] == 'UNSAT' and result['exhausted'] and result['certificate'] is None
    shuffle = dict(status='SILENT_EXHAUSTED' if silent else run['status'], worker=run,
                   rule=result.get('rule'), endings_found=result.get('endings_found'))
    # The evaluator sees the answer only after both solver outputs are sealed.
    checkpoint('FI_SEAL', 'SEALED', result=row, shuffle=shuffle, crop_key=pin(crop_key),
               ending_key=pin(full_key), protocol=seal_settings)
    spec = plan['finnish_answer_commitment']
    answer_path = LANE2/spec['path']
    verify(answer_path, spec)
    public = target_path(plan, 'fi', 'plant', 'public')
    key = read(full_key)['certificate']
    grade = grade_plant(read(public), read(answer_path), key, key['plaintext'], sum(CUTS))
    passed = grade['passed'] and silent
    return checkpoint('STAGE4', 'PASS' if passed else 'UNRESOLVED', result=row, shuffle=shuffle,
                      grade=grade, answer_opened=True, finnish_read=grade['passed'])


def main():
    plan = read(OUT/'FREEZE.json') if (OUT/'FREEZE.json').is_file() else freeze()
    validate_frozen(plan)
    if sys.argv[1:] == ['--resume-after-english']:
        stage1, stage2, original = (read(OUT/f'STAGE{i}.json') for i in (1, 2, 3))
        assert stage2['status'] == 'PASS'
        held = read(OUT/'STAGE4.json')
        assert held['status'] == 'SKIPPED' and not held['answer_opened']
        checkpoint('STAGE4_INITIAL_HOLD', 'RETAINED', original=held)
        stage3 = original
        failed = original['result'].get('ending', {}).get('worker', {})
        if failed.get('status') == 'ERROR':
            assert failed['args'][-2] == 'english'
            checkpoint('STAGE3_ARGUMENT_ERROR', 'RETAINED', original=original)
            stage3 = opened_english(plan, ending_retry=True)
    else:
        assert not sys.argv[1:]
        stage1 = check_stage1(plan)
        stage2 = (power_pilot(plan) if stage1['status'] == 'PASS' else
                  checkpoint('STAGE2', 'SKIPPED', reason='Stage 1 exactness did not pass'))
        stage3 = (opened_english(plan) if stage2['status'] == 'PASS' else
                  checkpoint('STAGE3', 'SKIPPED', reason='Stage 2 power gate did not pass'))
    # The opened English control measures transfer. The task gates Finnish on
    # the five-plant power pilot and random control in Stage 2.
    stage4 = (sealed_finnish(plan) if stage2['status'] == 'PASS' else
              checkpoint('STAGE4', 'SKIPPED', reason='Stage 2 power gate did not pass',
                         answer_opened=False, shuffle='SKIPPED', finnish_read=False))
    past_en = read(ROOT/'results/cubefinish31_1654_20261123/GRADE_EN31.json')
    past_shuffle = read(ROOT/'results/eagerfinish31_1662_20261123/EN_SHUFFLE.json')
    assert past_en['status'] == 'READ' and past_en['score']['passed']
    assert past_shuffle['status'].startswith('SILENT_')
    passed = stage4['status'] == 'PASS'
    checkpoint('TRACKED_ROW', 'PASS' if passed else 'UNCHANGED', cards=31, letters=sum(CUTS),
               sealed_panel_reads=1+int(stage4['finnish_read']),
               exhausted_shuffles=1+int(isinstance(stage4.get('shuffle'), dict) and
                                        stage4['shuffle']['status'] == 'SILENT_EXHAUSTED'),
               wide_frontier_cards=31 if passed else 29, at_width_frontier_letters=sum(CUTS),
               separate_29_card_lowest_sealed_letters=800, eye_recovery_gate_credit=0,
               stages=[stage1['status'], stage2['status'], stage3['status'], stage4['status']])


if __name__ == '__main__':
    main()
