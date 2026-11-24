"""Replay DIGITMAP inputs and run the shared-naming puzzle controls and measurement."""
import ctypes
from collections import Counter
from datetime import datetime, timezone
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import random
import shutil
import signal
import sys
import time

import ortools
import digitmap_1740_run as previous
from digitmap_1740 import BANK, bank_stabilizers, compose, inverse, renamed, shape
from sn1741_solver import CAP, GROUPS, Group, components, shape_fits, solve

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/sharedname_1741_20261124'
GEN = ROOT / 'generated/sharedname_1741'
OLD = ROOT / 'results/digitmap_1740_20261124'
SIZES = (432, 250, 2)
FOOTPRINT = 5 * 2**30
DRAW_CAP = 8192
PLANTS = 10
POSITIVE_SEED = 1741100000
GENERIC_SEED = 1741200000
SHAPE_SEED = 1741300000
FRESH_SHAPE_SEED = 1741400000


def _json(value):
    return (json.dumps(value, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n').encode()


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    tmp = GEN / f'{path.name}.tmp'
    tmp.write_bytes(_json(value))
    tmp.replace(path)


def pin(path):
    data = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(data),
                sha256=hashlib.sha256(data).hexdigest())


def elapsed():
    start = read(OUT / 'START.json')
    return time.clock_gettime(time.CLOCK_UPTIME_RAW) - start['start_awake_clock']


def checkpoint(event, **details):
    now = elapsed()
    record = dict(event=event, utc=datetime.now(timezone.utc).isoformat(timespec='milliseconds'),
                  awake_seconds=round(now, 3), cpu_seconds=round(time.process_time(), 6), **details)
    with (OUT / 'CLOCK.jsonl').open('ab') as stream:
        stream.write(_json(record))
    print(_json(record).decode().strip(), flush=True)
    if now >= 9000:
        raise TimeoutError('SHAREDNAME1741 awake cap')


def guard():
    check = ctypes.CDLL(str(GEN / 'footprint.dylib')).sh1723_footprint_limit
    check.restype = ctypes.c_uint64
    assert check() == FOOTPRINT and signal.getitimer(signal.ITIMER_PROF)[0] > 0
    assert Path(sys.executable) == Path.home() / 'eyeloop/venv/bin/python'
    assert shutil.disk_usage(ROOT).free >= 6 * 2**30


def group_tables():
    full, affine_rows = bank_stabilizers()
    groups = {g: Group(g, tuple(tuple(p[:83]) for p in full[g])) for g in GROUPS}
    assert tuple(len(groups[g].actions) for g in GROUPS) == SIZES
    return groups, full, affine_rows


def known_answers(groups):
    checks = {}
    for index, (name, group) in enumerate(groups.items()):
        rng = random.Random(17410010 + index)
        naming = rng.sample(BANK, len(BANK))
        unname = inverse(naming)
        actions = {w: rng.randrange(len(group.actions)) for w in range(3)}
        maps = {w: tuple((x, unname[group.actions[g][naming[x]]]) for x in BANK)
                for w, g in actions.items()}
        positive = solve(group, maps, cap=60, hint=(naming, actions))
        assert positive['status'] == 'SAT'
        for w, arrows in maps.items():
            for i, j in combinations(range(83), 2):
                changed = list(arrows)
                changed[i], changed[j] = (i, arrows[j][1]), (j, arrows[i][1])
                if not group.allowed(changed):
                    break
            else:
                continue
            break
        else:
            raise AssertionError(f'No negative witness for {name}')
        bad = solve(group, maps | {w: tuple(changed)}, cap=60)
        assert bad['status'] == 'UNSAT'
        assert group.equivalent(naming, compose(group.actions[-1], naming))
        quotient = solve(group, {0: maps[0]}, cap=60, hint=(naming, {0: actions[0]}),
                         blocked=[naming])
        assert quotient['status'] == 'UNSAT'
        checks[name] = dict(positive=positive, switched_targets=[arrows[i], arrows[j]],
                            negative_window=w, negative=bad, normalizer_block=quotient)
    return checks


def stage0():
    frozen = read(OLD / 'STAGE0.json')
    assert [pin(ROOT / row['path']) for row in frozen['input_pins']] == frozen['input_pins']
    groups, full, affine_rows = group_tables()
    data = previous.window_data()
    artifacts = {}
    # Capture the historical writer in memory to avoid writing its receipts.
    original_writer = previous.write
    previous.write = lambda name, obj: artifacts.update({name: obj})
    try:
        previous.stage0(data, full, affine_rows)
    finally:
        previous.write = original_writer
    old_bytes = (OLD / 'STAGE0.json').read_bytes()
    regenerated = (json.dumps(artifacts['STAGE0'], sort_keys=True, indent=2) + '\n').encode()
    assert old_bytes == regenerated
    _, windows, _, maps, backbone, _ = data
    write(OUT / 'STAGE0.json', dict(
        prior_receipt=pin(OLD / 'STAGE0.json'), prior_input_pins=frozen['input_pins'],
        byte_exact=True, primary=[w['id'] for w in windows], backbone=backbone,
        arrow_counts=list(map(len, maps)),
        group_sha256={g: hashlib.sha256(_json(x.actions)).hexdigest() for g, x in groups.items()},
        groups={g: len(x.actions) for g, x in groups.items()}, known_answers=known_answers(groups),
        novelty=dict(no_exact_repeat=True, checked=[
            'notes/NAMING_NONAFFINE_20261103.md', 'notes/DIGIT_STABILIZER_REDTEAM_20261030.md',
            'notes/IDEA_MARATHON_4_20261027.md (P1)', 'notes/IDEAS.md (710-Q1)',
            'notes/PASSAGE_MAP_GROUP_STRUCTURE_20261029.md (AFF83 pilot)',
            'notes/AFFNAME2_20261107.md (AFFCOORD over F83)', 'data/research-map.json'],
            difference='One common naming for three global stabilizers of the truncated base-5 set.')))


def freeze():
    files = ('sn1741_solver.py', 'sn1741_run.py', 'sh1723_footprint.c', 'digitmap_1740.py',
             'digitmap_1740_run.py')
    write(OUT / 'PROTOCOL.json', dict(
        groups=dict(zip(GROUPS, SIZES)), python=sys.version.split()[0], ortools=ortools.__version__,
        code=[pin(ROOT / 'scripts' / name) for name in files], stage0=pin(OUT / 'STAGE0.json'),
        stage0_previous=pin(OLD / 'STAGE0.json'),
        solver='One worker CP-SAT. AllDifferent 83-site naming and one action ID per window. '
               'Exact per-window cycle/path packing and joint orbit contradictions are compiled '
               'as empty clauses. Constructive partial-cycle packing supplies singleton witnesses. '
               'SAT witnesses replayed by digit or modular arithmetic.',
        symmetry='G4-125 orders its 41 reflection pairs and their orientations. G2S/G3 fix '
                 'the image of glyph 0 to an orbit representative. Any further name samples '
                 'block the entire normalizer class by conjugating a generating set.',
        instance_cap_seconds=CAP, stage2_awake_cap_seconds=3600, footprint_bytes=FOOTPRINT,
        worker_count=1, pilot_n=PLANTS, draw_cap=DRAW_CAP,
        seeds=dict(positive=POSITIVE_SEED, generic=GENERIC_SEED, shape=SHAPE_SEED,
                   fresh_shape=FRESH_SHAPE_SEED),
        inputs='Pinned 18 S3 windows, IDs for step 1251 backbone, and the 26 best-repair '
               'runs of 1267. Stage 0 reproduces step 1740. Stage 1 reads the verified '
               'shapes/template, then uses synthetic joint packets only.',
        pilot_rule='Require all 10 supplied-witness positives to pass complete CP-SAT checks '
                   'and direct arithmetic, and at most 2 of 10 generic packets accepted. '
                   'Require determinate generic verdicts. Independent shape null rate is report-only.',
        generator='Step 1740 30-symbol shared copy/background source, common identity reset, '
                  'fixed reader per letter, emit before common-compose update. All 18 intervals '
                  'share one packet. Resample complete draws until each window has enough distinct '
                  'arrows. Thin each distinct arrow set uniformly to its exact Eye count. '
                  'The original window coordinates and their overlaps are fixed; arrow equality '
                  'and glyph coincidences are generated, not forced to match the Eye.',
        positives='Uniform 30 letter moves from the group, random readers and independent global '
                  'naming. For the reflection arm, use distinct reflection pairs for the 30 readers '
                  'and a deterministically 30-colored copy-role source with fresh letter names. '
                  'Window actions are the products of entrance charts. The witness is supplied '
                  'to the exact solver for acceptance, which is a consistency control.',
        generic='The matched 1740 floor-reader/free-move arm uses 30 readers floor(83a/30), '
                'with i.i.d. uniform permutations as complete updates in place of L1249 small '
                'perturbations. There is no conditioning on no doubles; only arrow count admission.',
        pilot_shape='Step 1740 independent per-window label embeddings preserving all directed '
                    'paths and cycles. A common whole-packet rename cannot change joint status.',
        source_order=['18 primary', '12 backbone', '26 repaired report-only'],
        unsat_rule='Delete windows until a subset-minimal known UNSAT core remains. '
                   'Recheck its single deletions and each one-window deletion from the full 18.',
        sat_rule='Save direct arithmetic-verified actions and naming. Seek up to four additional '
                 'normalizer-distinct namings and report caps. Use 20 fresh independently embedded '
                 'shape-matched nulls for each SAT branch. A common global relabel is an invariance control.',
        no_key_fit=True, gate_credit=0))


def fixed_roles(roles, windows, ordered, maps):
    count = 1 + max(map(max, roles))
    adjacent = [set() for _ in range(count)]
    for w, seq, arrows in zip(windows, ordered, maps, strict=True):
        chosen = {roles[w['i']][w['s'] + seq.index(arrow)] for arrow in arrows}
        assert len(chosen) == len(arrows)
        for color in chosen:
            adjacent[color].update(chosen - {color})
    left = set(range(count))
    colors = [None] * count
    neighbor_colors = [set() for _ in range(count)]
    while left:
        x = max(left, key=lambda u: (len(neighbor_colors[u]), len(adjacent[u]), -u))
        left.remove(x)
        colors[x] = min(set(range(30)) - neighbor_colors[x])
        for other in adjacent[x] & left:
            neighbor_colors[other].add(colors[x])
    return colors


def charts_and_bodies(source, readers, moves, windows):
    capture = {(w[b], w[t]) for w in windows for b, t in (('i', 's'), ('j', 't'))}
    lookup = tuple(bytes(p) + previous.TAIL for p in moves)
    charts, bodies = {}, []
    for i, body in enumerate(source):
        deck = bytes(range(256))
        glyphs = []
        for t, letter in enumerate(body):
            if (i, t) in capture:
                charts[i, t] = tuple(deck[:83])
            glyphs.append(deck[readers[letter]])
            deck = lookup[letter].translate(deck)
        bodies.append(tuple(glyphs))
    actions = {w['id']: compose(charts[w['j'], w['t']], inverse(charts[w['i'], w['s']]))
               for w in windows}
    return bodies, actions


def draw(seed, windows, background, roles, colors, counts, group=None):
    rng = random.Random(seed)
    num_roles = 1 + max(map(max, roles))
    reflection = group is not None and group.name == 'G4-125'
    for attempt in range(1, DRAW_CAP + 1):
        if reflection:
            color_names = rng.sample(range(30), 30)
            letters = [color_names[x] for x in colors]
            readers = [rng.choice(orbit) for orbit in rng.sample(group.orbits[:41], 30)]
        else:
            letters = rng.choices(range(30), k=num_roles)
            readers = rng.sample(BANK, 30) if group else [83 * a // 30 for a in range(30)]
        source = [tuple(letters[x] for x in row) for row in roles]
        moves = rng.choices(group.actions, k=30) if group else [rng.sample(BANK, 83) for _ in range(30)]
        bodies, actions = charts_and_bodies(source, readers, moves, windows)
        full = {w['id']: tuple(sorted(set(previous.arrow_sequence(bodies, w)))) for w in windows}
        if any(len(full[w]) < n for w, n in counts.items()):
            continue
        previous.audit_plant(source, readers, moves, bodies, windows, background)
        assert all(actions[w][a] == b for w, arrows in full.items() for a, b in arrows)
        maps = {w: tuple(sorted(rng.sample(full[w], n))) for w, n in counts.items()}
        name = rng.sample(BANK, 83)
        maps = {w: tuple(sorted(renamed(arrows, name))) for w, arrows in maps.items()}
        witness = None if group is None else (inverse(name), {w: group.index[p] for w, p in actions.items()})
        packet = bytes(name[x] for row in bodies for x in row)
        receipt = dict(seed=seed, attempts=attempt, packet_sha256=hashlib.sha256(packet).hexdigest(),
                       arrow_counts={w: len(row) for w, row in full.items()}, maps_sha256=digest(maps),
                       orbit_components=compact_components(maps), replayed_characters=len(packet))
        return maps, witness, receipt
    raise RuntimeError(f'Could not draw all windows at their frozen counts for seed {seed}')


def digest(value):
    return hashlib.sha256(_json(value)).hexdigest()


def compact_components(maps):
    return dict(sorted(Counter(map(len, components(maps))).items()))


def shape_null(seed, template):
    rng = random.Random(seed)
    maps = {}
    for w, arrows in template.items():
        vertices = sorted({v for a in arrows for v in a})
        labels = dict(zip(vertices, rng.sample(BANK, len(vertices))))
        maps[w] = tuple(sorted(renamed(arrows, labels)))
        assert shape(maps[w]) == shape(arrows)
    return maps


def pilot(groups, frozen):
    _, windows, ordered, maps, _, background = previous.window_data()
    assert _json(maps) == _json([w['arrows'] for w in frozen['candidates']])
    template = dict(enumerate(maps))
    counts = {i: len(a) for i, a in template.items()}
    roles = previous.source_classes(windows, background)
    colors = fixed_roles(roles, windows, ordered, maps)
    shape_rows = {}
    for name, group in groups.items():
        descriptions = {w['id']: {k: w[k] for k in ('cycle_lengths', 'open_path_arrows')}
                        for w in frozen['candidates']}
        shape_rows[name] = dict(
            menu=[dict(cycles=cycle, elements=len(ids)) for cycle, ids in sorted(group.cycles.items())],
            group_orbits=group.orbits,
            windows=[dict(window=w, compatible_types=sum(shape_fits(s, c) for c in group.cycles),
                          compatible_elements=sum(len(ids) for c, ids in group.cycles.items()
                                                  if shape_fits(s, c)))
                     for w, s in descriptions.items()])
    write(OUT / 'SHAPES.json', shape_rows)
    draws = [draw(GENERIC_SEED+i, windows, background, roles, colors, counts) for i in range(PLANTS)]
    nulls = [shape_null(SHAPE_SEED+i, template) for i in range(PLANTS)]
    report = {}
    for index, (name, group) in enumerate(groups.items()):
        checkpoint('pilot_group_start', group=name)
        positives = []
        for i in range(PLANTS):
            maps, witness, receipt = draw(POSITIVE_SEED+1000*index+i, windows, background,
                                          roles, colors, counts, group)
            positives.append(dict(receipt, solved=solve(group, maps, hint=witness)))
        generics = [dict(m[2], solved=solve(group, m[0])) for m in draws]
        controls = [dict(seed=SHAPE_SEED+i, maps_sha256=digest(m), solved=solve(group, m))
                    for i, m in enumerate(nulls)]
        a, b, c = (Counter(row['solved']['status'] for row in rows)
                   for rows in (positives, generics, controls))
        report[name] = dict(positives=positives, generic=generics, shape_null=controls,
                            counts=dict(positive=a, generic=b, shape_null=c),
                            passed=a['SAT'] == PLANTS and b['SAT'] <= 2 and not b['UNRESOLVED'])
        write(OUT / 'PILOT.json', report)
        checkpoint('pilot_group_complete', group=name, counts=report[name]['counts'])


def core(group, primary, cap):
    remaining = dict(primary)
    trace = []
    for w in primary:
        subset = {k: a for k, a in remaining.items() if k != w}
        row = solve(group, subset, cap=cap())
        trace.append(dict(removed=w, subset=list(subset), **row))
        if row['status'] == 'UNSAT':
            remaining = subset
    single_core = {w: solve(group, {k: a for k, a in remaining.items() if k != w}, cap=cap())
                   for w in remaining}
    full_deletions = {w: solve(group, {k: a for k, a in primary.items() if k != w}, cap=cap())
                      for w in primary}
    return dict(windows=list(remaining), certificate=solve(group, remaining, cap=cap()),
                steps=trace, drop_from_core=single_core, drop_from_full=full_deletions)


def repaired_maps(packet):
    contract = read(ROOT / previous.REPAIRED)['selections']['S3']
    runs = contract['unproven_literal_windows']
    assert len(runs) == 26
    edits = set(map(tuple, contract['best_edit_cells']))
    layouts = []
    for parent in contract['original_windows']:
        start = None
        for k in range(parent['n'] + 1):
            available = (k < parent['n'] and (parent['i'], parent['s'] + k) not in edits
                         and (parent['j'], parent['t'] + k) not in edits)
            if available:
                if start is None:
                    start = k
            elif start is not None:
                layouts.append((parent['id'], parent['i'], parent['j'], parent['s'] + start,
                                parent['t'] + start, k - start, start))
                start = None
    fields = ('parent_window', 'i', 'j', 's', 't', 'n', 'parent_offset')
    assert layouts == [tuple(row[f] for f in fields) for row in runs]
    maps, receipts = {}, []
    for row in runs:
        containing = [m for m in contract['full_closure_runs']
                      if m['i'] == row['i'] and m['j'] == row['j']
                      and m['s'] <= row['s'] and m['t'] <= row['t']
                      and m['s'] - m['t'] == row['s'] - row['t']
                      and row['s'] + row['n'] <= m['s'] + m['n']]
        saved = max(containing, key=lambda m: len(m['arrows']))['arrows']
        assert row['partial_map'] == saved
        actual = tuple(sorted(set(previous.arrow_sequence(packet, row))))
        assert set(actual) <= set(map(tuple, saved))
        maps[row['id']] = actual
        receipts.append(dict(row, explicit_arrows=actual, inherited_closure_arrows=len(saved)))
    return maps, receipts


def eye(groups):
    start = elapsed()
    powered = [g for g, row in read(OUT / 'PILOT.json').items() if row['passed']]

    def cap():
        remaining = min(3600 - (elapsed() - start), 9000 - elapsed() - 900)
        if remaining <= 0:
            raise TimeoutError('SHAREDNAME1741 Stage 2 awake cap')
        return min(CAP, remaining)

    if not powered:
        write(OUT / 'EYE.json', dict(powered=[], groups={}, reason='no powered groups'))
        return
    packet, windows, _, maps, backbone, _ = previous.window_data()
    primary = {w['id']: a for w, a in zip(windows, maps, strict=True)}
    repaired, repaired_windows = repaired_maps(packet)
    branches = dict(primary=primary, backbone={w: primary[w] for w in backbone}, repaired=repaired)
    summary = dict(powered=powered, groups={}, repaired_windows=repaired_windows,
                   components={k: compact_components(v) for k, v in branches.items()})
    for name in powered:
        checkpoint('eye_group_start', group=name)
        group = groups[name]
        report = {}
        summary['groups'][name] = report
        for branch_index, (branch, arrows) in enumerate(branches.items()):
            row = solve(group, arrows, cap=cap())
            report[branch] = row
            write(OUT / 'EYE.json', summary)
            checkpoint('eye_branch_verdict', group=name, branch=branch, status=row['status'])
            if row['status'] == 'SAT':
                samples = [row['naming']]
                further = []
                for _ in range(4):
                    sample = solve(group, arrows, cap=cap(), blocked=samples)
                    further.append(sample)
                    if sample['status'] != 'SAT':
                        break
                    assert all(not group.equivalent(n, sample['naming']) for n in samples)
                    samples.append(sample['naming'])
                nulls = [solve(group, shape_null(FRESH_SHAPE_SEED+100*branch_index+i, arrows), cap=cap())
                         for i in range(20)]
                row.update(distinct_namings_lower_bound=len(samples), further=further, shape_nulls=nulls)
            write(OUT / 'EYE.json', summary)
        if report['primary']['status'] == 'UNSAT':
            report['core'] = core(group, primary, cap)
            write(OUT / 'EYE.json', summary)
        checkpoint('eye_group_complete', group=name)


def check_freeze():
    protocol = read(OUT / 'PROTOCOL.json')
    amendment_path = OUT / 'REPAIR_REPLAY.json'
    amendment = read(amendment_path) if amendment_path.exists() else None
    for entry in protocol['code']:
        expected = entry
        if amendment is not None and entry == amendment['original_runner']:
            expected = amendment['amended_runner']
        assert pin(ROOT / entry['path']) == expected
    for label in ('stage0', 'stage0_previous'):
        p = protocol[label]
        assert pin(ROOT / p['path']) == p
    for p in read(OUT / 'STAGE0.json')['prior_input_pins']:
        assert pin(ROOT / p['path']) == p


def main():
    guard()
    stage = sys.argv[1]
    checkpoint(f'stage{stage}_guarded_start', footprint_limit_bytes=FOOTPRINT)
    if stage == '0':
        stage0()
        freeze()
    else:
        check_freeze()
        groups, _, _ = group_tables()
        hashes = read(OUT / 'STAGE0.json')['group_sha256']
        assert all(digest(g.actions) == hashes[g.name] for g in groups.values())
        if stage == '1':
            pilot(groups, read(OLD / 'STAGE0.json'))
        elif stage == '2':
            eye(groups)
        else:
            raise ValueError(stage)
    checkpoint(f'stage{stage}_complete', status='COMPLETE')


if __name__ == '__main__':
    main()
