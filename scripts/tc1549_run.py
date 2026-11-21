"""Pin, check and compare the branch-robust Noita copy ties."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import json
import os
import shutil
import subprocess
import sys

import ag1539_grade as grade
import ag1539_run as harness
from cr1413_common import geometry, recipe
from cr1413_prepare import selected_classes
from ct1544_run import closure
from ct1544_worker import matches
from ds1484_packets import legal_row, replay
from lf1458_family import make_context
from sc1409_replay_io import pin, read, verify, write
from tc1549_worker import ARCHIVE, OUT, WORK, local_case

ROOT = Path.cwd()
LANE1 = ROOT.with_name('NoitaEyePuzzle')
HANDOFF = Path('results/tiecore_1310_20261111/TIE_CORE.json')
PLANTS = ('en0', 'en1', 'fi1', 'fi0')
SHUFFLE = 'shuffle-360'
TIES = OUT / 'CORE_TIES.json'
PINS = OUT / 'PINS.json'
PYTHON = Path.home() / 'eyeloop/venv/bin/python'
WORKER = Path('scripts/tc1549_worker.py')
SOLVE_REVISION = 'aaba6c81fae8659b6cca4b60c593457055336b48'
ARCHIVE_REVISION = 'bc9655da8ee3648ebab0106da239c1e366ccc0c1'
awake, utc = harness.awake, harness.utc
HARD = 14400
GIB = 1 << 30


def start():
    return read(OUT / 'START.json')['awake_clock']


def cutoff():
    # Reserve the final 40 awake minutes for verification and publication.
    return min(start() + HARD - 2400, awake() + (
        datetime(2026, 11, 21, 11, 0, tzinfo=timezone.utc) - datetime.now(timezone.utc)).total_seconds())


def checkpoint(name, **fields):
    elapsed = awake() - start()
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3), remaining_seconds=round(HARD - elapsed, 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f'{name}.json', row)
    print(name, row['utc'], row.get('status', ''), row['awake_seconds'], flush=True)
    return row


def configure():
    harness.WORK = grade.WORK = WORK
    harness.OUT = grade.OUT = OUT
    harness.START = OUT / 'START.json'
    grade.SHUFFLE = SHUFFLE
    grade.answer = lambda label: WORK / 'answers' / f'{label.rsplit("-", 1)[0]}.json'
    harness.configure()
    (WORK / '.gitignore').write_text('*\n')


def pinned_git(path, revision):
    data = subprocess.check_output(('git', 'show', f'{revision}:{path}'), timeout=15)
    actual = pin(path)
    assert actual['sha256'] == sha256(data).hexdigest(), path
    return dict(actual, revision=revision)


def on_lane1(spec):
    return verify(dict(spec, path=str(LANE1 / spec['path'])))


def retain(spec, target, *, link=False):
    source = on_lane1(spec)
    if link:
        if not target.exists():
            target.symlink_to(source['path'])
        assert target.resolve() == Path(source['path']).resolve()
    else:
        shutil.copyfile(source['path'], target)
    return dict(source=source, local=verify(dict(spec, path=str(target))))


def all_pairs(groups):
    return {tuple(sorted(map(tuple, pair))) for group in groups for pair in combinations(group, 2)}


def group_stats(groups):
    sizes = Counter(map(len, groups))
    return dict(classes=len(groups), tied_pairs=sum(n * count * (count - 1) // 2 for count, n in sizes.items()),
                spanning_equalities=1027 - len(groups), tied_classes=len(groups) - sizes[1],
                tied_positions=1027 - sizes[1])


def partition_indices(groups, positions):
    result = {tuple(cell): i for i, group in enumerate(groups) for cell in group}
    assert set(result) == positions and sum(map(len, groups)) == len(positions)
    return result


def prepare():
    manifest_file = ARCHIVE / 'INPUTS.json'
    controls = read(ARCHIVE / 'STAGE0.json')['controls']
    assert pin(manifest_file) == read(ARCHIVE / 'STAGE0.json')['inputs']
    spec = read(manifest_file)
    previous = read(ARCHIVE / 'MANIFEST_CORRECTION.json')
    assert previous['original'] == pin(manifest_file)
    assert previous['plant_ciphertext_sha256'] == spec['plants']['en0']['ciphertext_sha256']
    assert previous['incorrect_row'] == spec['labels']['en0-360']
    spec['labels']['en0-360'] = previous['corrected_row']
    scripts = [verify(item) for item in spec['frozen_scripts'] + spec['copy_recipe']]
    archive_pins = {
        str(p): pinned_git(p, ARCHIVE_REVISION) for p in (
            ARCHIVE / 'STAGE2.json', ARCHIVE / 'MANIFEST_CORRECTION.json',
            Path('scripts/ct1544_run.py'), Path('scripts/ag1539_run.py'),
            Path('scripts/ag1539_grade.py'), Path('scripts/pf1474_common.py'))}
    archive_pins['scripts/ct1544_worker.py'] = pinned_git(Path('scripts/ct1544_worker.py'), SOLVE_REVISION)
    archive_pins[str(HANDOFF)] = pinned_git(HANDOFF, 'HEAD')
    g = geometry()
    full, full_ties, _ = selected_classes(g, recipe())
    archived_tie = read(verify(spec['tie_map'])['path'])
    rebuilt = dict(branch='S3', lengths=g['lengths'], classes=len(full), windows=g['S3']['windows'],
                   repaired_cells=g['S3']['edit_cells'], nonsingleton_classes=full_ties)
    assert archived_tie == rebuilt
    build_check = WORK / 'inputs/rebuilt_full_ties.json'
    write(build_check, rebuilt)
    assert build_check.read_bytes() == (ARCHIVE / 'TIES.json').read_bytes()
    core = read(HANDOFF)
    assert core['body_order'] == g['body_order'] and core['lengths'] == g['lengths']
    assert core['coordinates'] == 'zero-based body clocks, published marker removed'
    positions = {(b, t) for b, n in enumerate(g['lengths']) for t in range(n)}
    full_index = partition_indices(full, positions)
    partition_indices(core['classes'], positions)
    full_pairs, original_core_pairs = all_pairs(full), all_pairs(core['classes'])
    assert (len(full_pairs), len(original_core_pairs), len(core['classes'])) == (793, 641, 724)
    used = []
    for group in core['classes']:
        parts = {}
        for body, clock in group:
            parts.setdefault(full_index[body, clock], []).append([body, clock])
        used.extend(parts.values())
    used.sort()
    core_index = partition_indices(used, positions)
    core_pairs = all_pairs(used)
    assert core_pairs == original_core_pairs & full_pairs
    broken = [group for group in full if len({core_index[tuple(p)] for p in group}) > 1]
    core_ties = [group for group in used if len(group) > 1]
    write(TIES, dict(body_order=g['body_order'], lengths=g['lengths'],
                     scope=core['scope'], source=pin(HANDOFF), nonsingleton_classes=core_ties))
    assets = [retain(item, WORK / 'assets' / Path(item['path']).name, link=True) for item in spec['assets']]
    import pysolvers
    assert Path(pysolvers.__file__).resolve() in {Path(item['path']).resolve() for item in scripts}
    files = {}
    for label in (*(f'{tag}-360' for tag in PLANTS), SHUFFLE):
        files[label] = {field: retain(spec['labels'][label][field], WORK / 'inputs' / name)
                        for field, name in (('packet', f'{label}.txt'), ('root', f'{label}.root.json'))}
    for field, name in (('input', 'archive.txt'), ('root', 'archive.root.json')):
        files['archive-' + field] = retain(controls['archive'][field], WORK / 'inputs' / name)
    by_plant = {}
    for tag in PLANTS:
        files[tag + '-answer'] = retain(spec['plants'][tag]['answer'], WORK / 'answers' / f'{tag}.json')
        case = local_case(grade.packet(f'{tag}-360'))
        truth = read(grade.answer(f'{tag}-360'))
        assert len(replay(case.packet(), truth)) == 1027 and matches(truth['plaintext'], core_ties)
        assert matches(truth['plaintext'], full_ties)
        assert (case.n, case.a, len(case.ciphertext)) == (29, 27, 9)
        assert [body.index(None) for body in case.crib] == spec['prefixes']['360']
        mask = {(b, t) for b, body in enumerate(case.crib) for t, x in enumerate(body) if x is not None}
        assert len(mask) == 360
        fixed_core = closure(case.crib, core_ties)
        fixed_full = closure(case.crib, full_ties)
        assert fixed_core == fixed_full
        by_plant[tag] = dict(core=group_stats(used), full=group_stats(full),
                             branch_only_pairs=len(full_pairs - core_pairs),
                             full_classes_split=len(broken),
                             full_classes_split_touching_crib=sum(any(tuple(p) in mask for p in group)
                                                                   for group in broken),
                             full_classes_losing_all_ties=sum(all(len(used[core_index[tuple(p)]]) == 1 for p in group)
                                                               for group in broken),
                             core_crib_classes=len({core_index[p] for p in mask}),
                             full_crib_classes=len({full_index[p] for p in mask}),
                             implied_positions=sum(x is not None for body in fixed_core for x in body),
                             nominal=360, dropped_core_pairs=len(original_core_pairs - core_pairs))
    write(PINS, dict(inputs=pin(manifest_file), assets=assets, dependencies=scripts, archive=archive_pins,
                     geometry=verify(spec['geometry']), rebuilt_full=pin(build_check),
                     ties=pin(TIES), files=files))
    return by_plant


def roundtrip():
    label = 'en0-360'
    prior = read(ARCHIVE / 'STAGE2.json')['runs'][f'main-{label}-tied']
    pool = on_lane1(prior['certificate_file'])
    with Path(pool['path']).open() as stream:
        certificate = next(row for line in stream if
                           (row := json.loads(line))['text_sha256'] == prior['C1_pick_sha256'])
    case = local_case(grade.packet(label))
    harness.controller.verify_certificate(case, certificate)
    key = certificate['witness']
    assert matches(key['plaintext'], read(TIES)['nonsingleton_classes'])
    lines = make_context(case.readers)['encrypt']
    assert lines(key['plaintext'], key, case.n) == case.ciphertext
    moves = key['T'].copy()
    for letter in range(1, case.a):
        identity = list(range(case.n))
        if moves[letter] == identity or not legal_row(identity, letter, case.readers, case.n):
            continue
        altered = moves.copy()
        altered[letter] = identity
        changed = lines(key['plaintext'], dict(key, T=altered), case.n)
        bad_messages = [i for i, (a, b) in enumerate(zip(changed, case.ciphertext, strict=True)) if a != b]
        if bad_messages:
            return dict(label=label, certificate_sha256=certificate['text_sha256'], pool=pool,
                        exact_messages=9, characters=1027, altered_legal_row=letter,
                        altered_replay='FAIL', changed_message_indices=bad_messages)
    raise AssertionError('No used legal identity replacement changed the ciphertext')


def child(name, cap, command, end):
    assert shutil.disk_usage(WORK).free >= 6 * GIB
    job = SimpleNamespace(name=name, cap=cap, command=lambda launched: [
        str(arg) for arg in (PYTHON, '-B', WORKER, *command(launched))])
    [timing] = harness.run_jobs([job], end).values()
    assert timing['reaped'] and timing['free_bytes_before'] >= 6 * GIB
    return timing


def stage0():
    end = start() + 1800
    assert awake() < end
    checkpoint('STAGE0_START', status='RUNNING', stage_awake_deadline=end)
    counts = prepare()
    round_trip = roundtrip()
    timings, checks = {}, {}
    for name, args, cap in [('digest', ('digest',), 180), *[
            (f'{tag}-{arm}', ('check', tag, arm), 120)
            for tag in PLANTS for arm in ('core', 'full', 'none')]]:
        dest = WORK / 'outputs' / f'{name}.check.json'
        timings[name] = child(name, cap, lambda _, args=args: (args[0], dest, *args[1:]), end)
        assert timings[name]['returncode'] == 0 and timings[name]['watchdog'] is None, name
        checks[name] = read(dest)
    assert awake() < end
    checkpoint('STAGE0', status='PASS', counts=counts, checks=checks, known_key_roundtrip=round_trip,
               timing=timings, pins=pin(PINS))


def frozen_inputs():
    for path in (OUT / 'PLAN.md', TIES, PINS, OUT / 'STAGE0.json', WORKER, Path(__file__).relative_to(ROOT)):
        pinned_git(path, 'origin/main')
    spec = read(PINS)
    verify(spec['ties'])
    for entry in spec['assets']:
        verify(entry['local'])
    for item in spec['dependencies']:
        verify(item)
    for item in spec['archive'].values():
        verify(item)
    for label in (*(tag + '-360' for tag in PLANTS), SHUFFLE):
        for item in spec['files'][label].values():
            verify(item['local'])
    return spec


def search(label, cap, end, spec):
    name = f'core-{label}'
    output = WORK / 'outputs' / f'{name}.json'
    timing = child(name, cap, lambda t: (
        'solve', grade.packet(label), grade.root(label), output, t + cap - .8, t, TIES), end)
    with patch.object(grade, 'load_case', local_case):
        selected = grade.select(name, label, grade.EAGER, timing)
    stats, pool, _ = selected
    groups = read(TIES)['nonsingleton_classes']
    assert all(matches(entry['witness']['plaintext'], groups) for entry in pool)
    if output.exists():
        raw = read(output)
        stats.update(initial_cnf=raw['initial_cnf'], root_fixed=raw['root_fixed'],
                     tie_clauses=raw['initial_families']['copy_ties']['clauses'])
    grade.seal(name.upper(), {name: selected})
    if label != SHUFFLE:
        verify(spec['files'][label.split('-')[0] + '-answer']['local'])
    row = grade.grade(selected)
    row['residual_positions'] = None
    if selected[2] and label != SHUFFLE:
        truth = replay(local_case(grade.packet(label)).packet(), read(grade.answer(label)))
        picked = selected[2]['flat']
        row['residual_positions'] = [i for i, (a, b) in enumerate(zip(truth, picked, strict=True)) if a != b]
        assert row['C1_correct'] == 1027 - len(row['residual_positions'])
        row['certified_equivalent'] = True
    if label == SHUFFLE:
        row['shuffle_silent'] = bool(row['solver_snapshot'] and row['shuffle_silent'])
    checkpoint(name.upper(), **row)
    return row


def stage1():
    end = cutoff()
    assert awake() < end
    spec = frozen_inputs()
    checkpoint('STAGE1_START', status='RUNNING', solver_awake_deadline=end, plan=pin(OUT / 'PLAN.md'))
    runs, skipped = {}, {}
    for tag in PLANTS:
        if tag == 'fi0':
            if runs['en0']['best_correct'] is None or runs['en0']['best_correct'] <= 949:
                skipped |= dict(fi0='EN0 pilot stayed at or below 949', shuffle='EN0 pilot stop')
                break
            if awake() + 1200 + 900 + 60 >= end:
                skipped[tag] = 'Time reserve for shuffle and closeout'
                continue
        if awake() + 1200 + 45 >= end:
            skipped[tag] = 'Insufficient awake time for the full cap'
            continue
        runs[tag] = search(tag + '-360', 1200, end, spec)
    if 'shuffle' not in skipped:
        if awake() + 900 + 45 < end:
            runs['shuffle'] = search(SHUFFLE, 900, end, spec)
        else:
            skipped['shuffle'] = 'Insufficient awake time for the full cap'
    reads = sum(row['hit'] for tag, row in runs.items() if tag != 'shuffle')
    wrong = sum(row['wrong_pick'] for row in runs.values())
    silent = runs.get('shuffle', {}).get('shuffle_silent')
    keeps = (reads >= 3 or all(runs.get(tag, {}).get('hit') for tag in ('en0', 'en1', 'fi1'))) and not wrong and silent
    if keeps:
        verdict = 'KEEPS'
    elif reads <= 1:
        verdict = 'LOSES'
    elif reads < 3:
        verdict = 'PARTIAL'
    else:
        verdict = 'UNCONFIRMED'
    checkpoint('STAGE1', status='COMPLETE', verdict=verdict, reads=reads, wrong_picks=wrong,
               silent_shuffle=silent, skipped=skipped, runs=runs)


if __name__ == '__main__':
    configure()
    action = sys.argv[1]
    try:
        {'stage0': stage0, 'stage1': stage1}[action]()
    except BaseException as error:
        checkpoint(action.upper() + '_ERROR', status='ERROR', error=repr(error))
        raise
