"""Freeze, validate and count ranked Noita opening guesses without fitting a key."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from hashlib import sha1, sha256
import math
from resource import RUSAGE_CHILDREN, getrusage
from statistics import median

from mk1961_practice import SPACE, build_template
from nc1957_model import audit
from nc1957_run import NAMES, file_hash, on_origin, parse, read, utc, write
from op1975_handoff import pattern_rows
from op1975_model import ARMS, GEN, OUT, ROOT, Sheet, awake, build, disk
from op1975_model import labels, native, ranked_bins, summarize, total_before
from op1975_toys import brute, oracle, truth_pattern
from os1967_cases import CORPORA, control, plant, prior, words
from os1967_filter import BASE, Census, statistics, weighted_histogram
from os1967_run import setup

STEP = 'results/openpattern_1975_20261128'
OLD = 'results/opensched_1967_20261128'
REPAIR = 'results/openpattern_1974_20261128'
RULE = OUT / 'RULE.json'
OWN = ('scripts/op1975_count.cpp', 'scripts/op1975_model.py', 'scripts/op1975_toys.py',
       'scripts/op1975_run.py', 'scripts/op1975_handoff.py')
PINS = (*OWN, f'{STEP}/PROOF_AUDIT.md', f'{REPAIR}/PROOF.md', f'{OLD}/RULE.json',
        f'{OLD}/HANDOFF.json', 'results/spacemove_1968_20261128/PROOF.md',
        *CORPORA.values(), *(f'scripts/{name}.py' for name in (
            'os1967_filter', 'os1967_cases', 'os1967_run', 'os1967_toys', 'mk1961_practice',
            'nc1957_run', 'nc1957_model', 'nc1957_geometry', 'nc1957_decks', 'cz1759_model',
            'el1774_model', 'fm1577_common', 'nj1775_model', 'ra1941_model')))
NEAR = 'results/spacefree_1965_20261127/NEAR.json'
K24 = 'results/joinlow_1966_20261128/K24_v2.json'
PILOT = {12: 285, 11: 55, 10: 55, 9: 35}
EYE = {12: 2200, 11: 160, 10: 160, 9: 120}
HARD = 10800
CLOSEOUT_RESERVE = 240
CPU_HOURS = 96


def utc_receipt(path, status, **fields):
    anchor = read(OUT / 'START.json')['awake_anchor']
    packet = dict(utc=utc(), awake_seconds=round(awake() - anchor, 3),
                  status=status, **fields)
    write(OUT / f'{path}.json', packet)
    print(path, status, packet['awake_seconds'], flush=True)
    return packet


def hard_end():
    return read(OUT / 'START.json')['awake_anchor'] + HARD


def tick():
    if awake() >= hard_end() - CLOSEOUT_RESERVE:
        raise TimeoutError('Awake budget reserved for repository closeout')


def seed(kind, number):
    label = f'openpattern-1975-v1/{kind}/{number}'
    return int.from_bytes(sha256(label.encode()).digest()[:8], 'big')


def repeat_prior(tokens):
    eligible = [token for token in tokens if 1 <= len(token) <= 12]
    counts = Counter(''.join(eligible))
    total = sum(counts.values())
    collision = Fraction(sum(n * n for n in counts.values()), total ** 2)
    escape = Fraction(1, 32)
    target = (collision - escape / 26) / (1 - escape)
    width = int(1 / target)
    assert 1 <= width and width + 1 < 26
    first = (target - Fraction(1, width + 1)) / (Fraction(1, width) - Fraction(1, width + 1))
    mix = [(width, (1 - escape) * first), (width + 1, (1 - escape) * (1 - first)),
           (26, escape)]
    assert sum(w for _, w in mix) == 1 and sum(w / m for m, w in mix) == collision
    return dict(letters=total, counts={c: counts[c] for c in 'abcdefghijklmnopqrstuvwxyz'},
                collision_probability=str(collision), mixture=[(m, str(w)) for m, w in mix])


def solver_rates():
    preferred = ROOT.parent / 'NoitaEyePuzzle-lane2' / NEAR
    path = preferred if preferred.is_file() else ROOT / NEAR
    data = read(path)
    assert data['k'] == 12
    cases = [case['solver'] for case in data['cases'].values()]
    completed = [case['cpu_seconds'] for case in cases if case['exhausted']]
    total = sum(case['cpu_seconds'] for case in cases)
    return dict(solver='sf1965-v1', rung='12 cells, move supplied, synthetic named-opening near misses',
                source=str(path), source_sha256=sha256(path.read_bytes()).hexdigest(),
                cases=len(cases), exhausted=len(completed), cpu_seconds=total,
                median_exhausted_cpu_seconds=median(completed),
                observed_rejections_per_cpu_hour=len(completed) * 3600 / total,
                effective_cpu_seconds_per_rejection=total / len(completed),
                withheld_move_solver='jc1966-v2', withheld_move_12_cell_rate=None,
                withheld_move_prior_receipt=K24)


def intake():
    tick()
    old = read(ROOT / REPAIR / 'STAGE0.json')
    toy = read(ROOT / REPAIR / 'STAGE1.json')
    handoff = read(ROOT / OLD / 'HANDOFF.json')
    rows = [row[:12] for row in handoff['canonical_openings']]
    for arm in ARMS:
        costs = handoff['rankings'][arm]
        current = Census(rows, costs, tick)
        base = Census(rows, costs, tick, filtered=False)
        assert statistics(current, base) == old['rows'][arm]
    binary = GEN / 'op1974_intake'
    build(binary, 'scripts/op1974_count.cpp')
    sheet = Sheet(toy['glyph_rows'], toy['toy_priors'], tick,
                  deck=toy['cards'], alphabet=toy['alphabet'])
    truth = toy['truth']
    report = native(sheet, sheet.wire(GEN / 'intake.wire', truth), awake() + 120, truth,
                    binary=binary)
    expected = brute(sheet, 3)
    for arm in ARMS:
        assert sum(report['hist'][arm].values()) == toy['arms'][arm]['native_total'] == 5463
        assert len(expected[arm]) == toy['arms'][arm]['brute_total'] == 5211
    witness = toy['witness']
    assert not oracle(sheet.glyphs, [[witness[i] for i in c] for c in sheet.cells], sheet.deck, 3)
    assert native(sheet, sheet.wire(GEN / 'intake-witness.wire', witness), awake() + 10,
                  witness, check=True, binary=binary)
    print('Intake replay matched both space-only priors and the unrepaired 5,463 / 5,211 toy')


def freeze():
    tick()
    assert read(OUT / 'STAGE1.json')['status'] == 'PASS'
    utc_receipt('STAGE2_START', 'BEFORE_FREEZE', raw_eye_reads=0, free_bytes=disk())
    old = read(ROOT / OLD / 'RULE.json')
    handoff = read(ROOT / OLD / 'HANDOFF.json')
    priors = {}
    for arm in ARMS:
        tokens = words(ROOT / CORPORA[arm[:2]])
        lengths = prior(tokens, 12)
        assert lengths['costs'] == old['prior'][arm]['costs'] == handoff['rankings'][arm]
        priors[arm] = {**lengths, **repeat_prior(tokens)}
    rates = solver_rates()
    utc_receipt('RULE', 'FROZEN_BEFORE_FRESH_PILOT_AND_EYE', raw_eye_reads=0,
                law=old['law'], framing=old['framing'], geometry=old['geometry'],
                eye=old['eye'], body_order=NAMES, depths=list(PILOT), priors=priors,
                conditions='Step 1974 PROOF rules 1–4 as audited in PROOF_AUDIT.md. '
                           'Pairwise placement only. Keep every admitted unnamed pattern '
                           'up to 26 ordinary classes. The 1968 shared-move test is outside '
                           'this relaxation and will not be used to discard full patterns.',
                prior_rule='Use the step 1967 quantized word-length hazards once per distinct '
                           'glyph-prefix node. For ordinary letters use an exchangeable '
                           'effective-alphabet mixture calibrated to the unigram repeat '
                           'probability in the same public tokens of length 1–12. Hold 1/32 '
                           'of the mixture at all 26 letters. Interpolate the remaining pair '
                           'collision moment between consecutive reciprocal alphabet sizes. '
                           'For ell ordinary nodes and b classes each pattern gets mixture '
                           'mass sum(weight * falling_factorial(width,b)/width**ell). '
                           'This ignores distance and word dependence after the word-length prior.',
                baseline='Prefix tree with word constraints and all ordinary partitions of '
                         'at most 26 classes. The conditional partition prior sums to one '
                         'per schedule, so its weighted mass equals the prefix-only schedule mass.',
                ranking='Descending exact rational weight, then increasing (word cost, ordinary '
                        'nodes, ordinary classes), then DFS schedule edge order from step 1967 '
                        '(ordinary child first) and lexicographic first-occurrence class labels. '
                        'First rank is one. Report exact conditional 50/90% counts.',
                caps=dict(hard_awake_seconds=HARD, closeout_reserve=CLOSEOUT_RESERVE, workers=1,
                          pilot_per_sheet_depth=PILOT, eye_per_depth=EYE),
                fallback='After a capped 12-cell count try 11 then 10 then 9 at fixed caps. '
                         'For every pilot also count 9 to permit a depth-matched median if needed. '
                         'A capped prefix is only a lower bound on survivors and mass. Upper '
                         'bound the unseen schedules with unrestricted ordinary partitions; '
                         'report coverage lower bounds from an optimistic top-weight envelope.',
                pilot_gate='The exact planted pattern in all eight fresh physical Separator16 '
                           'plants must pass at 12 cells even when the census caps. A cap leaves '
                           'rank unknown at that depth. W4 and L1249 are comparison sheets. '
                           'Select the first fully ranked EN and FI plants for handoff replay.',
                median='At a given depth, report medians across exact plants and the lower '
                       'middle plant ordered by total surviving patterns, breaking ties by case.',
                seeds={kind: [seed(kind, i) for i in range(1, 5)]
                       for kind in ('EN', 'FI', 'W4', 'L1249')},
                historical_exposure='Step 1967 canonically relabeled openings were used solely '
                                    'to reproduce schedule counts before freeze. Raw glyphs stay '
                                    'sealed until the fresh plant gate and origin freeze both pass.',
                portfolio=dict(cpu_hours=CPU_HOURS, wall_hours=48, workers=2, timings=rates),
                pins={path: file_hash(path) for path in PINS})


def frozen():
    result = read(RULE)
    commit = on_origin(str(RULE.relative_to(ROOT)), *OWN)
    assert all(file_hash(path) == value for path, value in result['pins'].items())
    return commit, result


def schedule_size(sheet):
    @lru_cache(None)
    def rec(state):
        return sum(math.prod(rec(c) for c in children) for _, _, _, children in sheet.edges[state])
    return rec(sheet.root)


def schedule_histogram(sheet, arm):
    """Exact schedule multiplicities by cost and number of ordinary nodes."""
    @lru_cache(None)
    def rec(state):
        result = Counter()
        for space_mask, en_cost, fi_cost, children in sheet.edges[state]:
            cost = (en_cost, fi_cost)[arm]
            letters = sheet.state_sizes[state] - space_mask.bit_count()
            term = {(cost, letters): 1}
            for child in children:
                expanded = Counter()
                for (base_cost, base_count), m in term.items():
                    for (next_cost, next_count), n in rec(child).items():
                        expanded[base_cost + next_cost, base_count + next_count] += m * n
                term = expanded
            result.update(term)
        return result
    return rec(sheet.root)


@lru_cache(None)
def partitions(n, classes):
    if n == 0:
        return int(classes == 0)
    if not 1 <= classes <= n:
        return 0
    return classes * partitions(n - 1, classes) + partitions(n - 1, classes - 1)


def baseline(sheet, arm):
    base = Census(sheet.glyphs, sheet.priors[arm]['costs'], tick, filtered=False)
    counts = base.coefficients(base.roots)
    base.clear()
    weights, denominator = weighted_histogram(counts)
    return sum(counts), Fraction(sum(weights), denominator)


def capped_bounds(sheet, arm, mass):
    schedules = schedule_histogram(sheet, ARMS.index(arm))
    upper = {}
    upper_mass = Fraction(0)
    for (score, letters), n in schedules.items():
        upper_mass += n * BASE ** score
        for classes in range(1, min(letters, sheet.alphabet) + 1):
            upper[score, letters, classes] = n * partitions(letters, classes)
    ordered = ranked_bins(upper, arm, sheet.priors)
    bounds = {}
    for pct in (50, 90):
        target = mass * pct / 100
        cumulative = 0
        for weight, _, count in ordered:
            if cumulative + weight * count >= target and weight:
                delta = (target - cumulative) / weight
                bounds[str(pct)] = bounds.get(str(pct), 0) + max(
                    1, (delta.numerator + delta.denominator - 1) // delta.denominator)
                break
            bounds[str(pct)] = bounds.get(str(pct), 0) + count
            cumulative += weight * count
        if not target:
            bounds[str(pct)] = 1
    return sum(upper.values()), upper_mass, bounds


def timings(guesses, rates):
    if guesses is None:
        return None
    if guesses == 0:
        return dict(guesses=0, effective_cpu_hours=0, median_only_cpu_hours=0, fits=True,
                    required_average_cpu_seconds=None)
    effective = guesses * rates['effective_cpu_seconds_per_rejection'] / 3600
    return dict(guesses=guesses, effective_cpu_hours=effective,
                median_only_cpu_hours=guesses * rates['median_exhausted_cpu_seconds'] / 3600,
                fits=effective <= CPU_HOURS, required_average_cpu_seconds=CPU_HOURS * 3600 / guesses)


def cpu():
    usage = getrusage(RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def measure(name, glyphs, priors, rate, depth, cap, *, truth=None, make_pack=False):
    tick()
    start, cpu_start = awake(), cpu()
    sheet = Sheet(glyphs, priors, tick)
    candidates = schedule_size(sheet)
    pack = GEN / name
    pack.mkdir(exist_ok=True)
    wire = pack / 'sheet.wire'
    known = None
    if truth is not None:
        known, prefixes_valid = sheet.truth(truth, SPACE)
        assert prefixes_valid and sheet.schedule.contains(
            [sum(1 << t for t, value in enumerate(body) if value == SPACE) for body in truth])
        assert native(sheet, sheet.wire(wire, known), min(hard_end(), awake() + 10),
                      known, check=True)
    print(f'{name}: {candidates:,} schedules / {len(sheet.nodes)} nodes / cap {cap} seconds', flush=True)
    report = native(sheet, sheet.wire(wire, known), min(hard_end() - CLOSEOUT_RESERVE, awake() + cap),
                    known, pack / 'index' if make_pack else None)
    # The handoff never needs the planted value vector.
    sheet.wire(wire)
    counted = report['status'] == 'EXACT'
    assert report['schedules'] <= candidates and (not counted or report['schedules'] == candidates)
    if counted and known is not None:
        assert report['truth']['retained']
    survived = sum(report['hist'][ARMS[0]].values())
    assert survived == sum(report['hist'][ARMS[1]].values())
    row = dict(case=name, depth=depth, status=report['status'], nodes=len(sheet.nodes),
               schedules=candidates, processed=report['schedules'],
               nonzero_schedules_processed=report['nonzero_schedules'], surviving_patterns=survived,
               truth_retained=True if known is not None else None,
               elapsed_awake=round(awake() - start, 4), child_cpu_seconds=round(cpu() - cpu_start, 4),
               arms={})
    packed_bins = {}
    for a, arm in enumerate(ARMS):
        ordered = ranked_bins(report['hist'][arm], arm, priors)
        mass, guesses = summarize(ordered)
        count_base, mass_base = baseline(sheet, arm)
        value = dict(prior_kept=float(mass / mass_base), unfiltered_schedules=count_base)
        if counted:
            value.update(guesses=guesses, portfolio={p: timings(n, rate) for p, n in guesses.items()})
            if known is not None:
                found = report['truth']
                key = found['costs'][a], found['letters'], found['classes']
                value['planted_rank'] = total_before(ordered, key) + found['within'][a] + 1
            if make_pack:
                packed_bins[arm] = [[*key, count, *report['index'][arm][key[:2]]]
                                    for _, key, count in ordered]
        else:
            upper_count, upper_mass, min_guesses = capped_bounds(sheet, arm, mass)
            assert survived <= upper_count and mass <= upper_mass <= mass_base
            value.update(upper_count=upper_count, prior_kept_upper=float(upper_mass / mass_base),
                         guesses_lower_bound=min_guesses,
                         portfolio_lower_bound={p: timings(n, rate) for p, n in min_guesses.items()})
        row['arms'][arm] = value
    if make_pack and counted:
        write(pack / 'ranked.json', dict(status='EXACT', total=survived, glyphs=glyphs,
                                        priors=priors, deck=sheet.deck, alphabet=sheet.alphabet,
                                        bins=packed_bins, body_order=NAMES))
        row['pack'] = str(pack.relative_to(OUT))
    else:
        wire.unlink()
        pack.rmdir()
    if known is not None:
        row['planted_pattern_sha256'] = sha256(bytes(n + 1 for n in truth_pattern(known))).hexdigest()
    print(name, row['status'], survived, f"{row['elapsed_awake']:.3f} seconds", flush=True)
    return row, known


def median_plants(rows, rates):
    result = {}
    for depth in PILOT:
        at_depth = [row for row in rows if row['depth'] == depth and row['status'] == 'EXACT']
        if not at_depth:
            continue
        item = dict(exact_plants=len(at_depth), surviving_patterns=median(
            row['surviving_patterns'] for row in at_depth), arms={})
        representative = sorted(at_depth, key=lambda row: (row['surviving_patterns'], row['case']))
        item['median_plant'] = representative[(len(at_depth) - 1) // 2]
        for arm in ARMS:
            values = [row['arms'][arm] for row in at_depth]
            guesses = {p: median(value['guesses'][p] for value in values) for p in ('50', '90')}
            item['arms'][arm] = dict(guesses=guesses, prior_kept=median(v['prior_kept'] for v in values),
                                     planted_rank=median(v['planted_rank'] for v in values),
                                     portfolio={p: timings(n, rates) for p, n in guesses.items()})
        result[str(depth)] = item
    return result


def validate_handoff(row, known, arm):
    pack = OUT / row['pack']
    rank = row['arms'][arm]['planted_rank']
    meta = read(pack / 'ranked.json')
    sheet = Sheet(meta['glyphs'], meta['priors'], tick)
    expected = truth_pattern(known)
    true_rows = [[expected[i] for i in nodes] for nodes in sheet.cells]
    (match,) = list(pattern_rows(pack, arm, rank, 1, min(awake() + 120, hard_end() - CLOSEOUT_RESERVE)))
    assert match['rank'] == rank and match['pattern'] == true_rows
    assert all(true_rows[i][t] == true_rows[j][u]
               for (i, t), (j, u) in match['forced_cross_body_equalities'])
    return dict(case=row['case'], depth=row['depth'], arm=arm, rank=rank,
                forced_cross_body_pairs=len(match['forced_cross_body_equalities']),
                matches=True, pattern_sha256=row['planted_pattern_sha256'])


def pilot():
    tick()
    origin, rule = frozen()
    utc_receipt('PILOT_START', 'START', freeze_on_origin=origin, raw_eye_reads=0, free_bytes=disk())
    build()
    frame = setup(rule)
    corpora = {kind: words(ROOT / path) for kind, path in CORPORA.items()}
    template = None
    rows, checks = [], []
    rates = rule['portfolio']['timings']
    for kind, arm in zip(('EN', 'FI', 'W4', 'L1249'), (*ARMS, None, None), strict=True):
        if arm is None and template is None:
            template = build_template(frame, tick)
        for i, key in enumerate(rule['seeds'][kind], 1):
            tick()
            if arm is None:
                glyphs, ranks, origin_info = control(frame, kind, template, key, tick)
            else:
                glyphs, ranks, origin_info = plant(frame, corpora[kind], key, tick)
            available = []
            depths = (12, 11, 10, 9)
            need_pack = arm is not None and not any(v['arm'] == arm for v in checks)
            for depth in depths:
                if depth in (11, 10) and any(row['status'] == 'EXACT' for row in available):
                    continue
                name = f'{kind}{i}-k{depth}'
                visible = labels(glyphs, depth)
                row, known = measure(name, visible, rule['priors'], rates, depth, PILOT[depth],
                                     truth=[r[:depth] for r in ranks] if arm else None,
                                     make_pack=need_pack)
                if 'pack' in row:
                    checks.append(validate_handoff(row, known, arm))
                    need_pack = False
                available.append(row)
            rows.append(dict(kind=kind, name=f'{kind}{i}', seed=key, generator=origin_info,
                             measurements=available))
            write(GEN / f'pilot-{kind}{i}.json', rows[-1])
    plants = [row for case in rows if case['kind'] in CORPORA for row in case['measurements']]
    assert sum(row['truth_retained'] for row in plants if row['depth'] == 12) == 8
    assert len(checks) == 2
    utc_receipt('STAGE2', 'PASS', raw_eye_reads=0, checks=checks, cases=rows,
                truth_retained_12=8, median_of_exact_plants=median_plants(plants, rates))


def eye():
    tick()
    origin, rule = frozen()
    assert read(OUT / 'STAGE2.json')['status'] == 'PASS'
    disk()
    build()
    utc_receipt('STAGE3_START', 'BEFORE_EYE_READ', frozen_on_origin=origin, raw_eye_reads=0)
    utc_receipt('EYE_ACCESS', 'ONE_PINNED_READ_FOR_NECESSARY_COUNTS', input=rule['eye'],
                pilot_sha256=file_hash(f'{STEP}/STAGE2.json'))
    frame = setup(rule)
    payload = (ROOT / rule['eye']['path']).read_bytes()
    assert sha1(f'blob {len(payload)}\0'.encode() + payload).hexdigest() == rule['eye']['frozen_blob']
    glyphs = parse(payload, frame)
    audit(glyphs, frame, False)
    legacy = read(ROOT / OLD / 'HANDOFF.json')
    assert labels(glyphs, 12) == [row[:12] for row in legacy['canonical_openings']]
    rows = []
    for depth in (12, 11, 10, 9):
        if depth in (11, 10) and any(row['status'] == 'EXACT' for row in rows):
            continue
        row, _ = measure(f'eyes-k{depth}', labels(glyphs, depth), rule['priors'],
                         rule['portfolio']['timings'], depth, EYE[depth], make_pack=True)
        if depth == 12:
            old = read(OUT / 'STAGE0.json')['rows']
            row['ratios_to_1967'] = dict(survivors=row['surviving_patterns'] / old['EN12']['survivors'],
                                         arms={})
            for arm, result in row['arms'].items():
                key = 'guesses' if row['status'] == 'EXACT' else 'guesses_lower_bound'
                row['ratios_to_1967']['arms'][arm] = {
                    pct: n / old[arm]['guesses'][pct] for pct, n in result[key].items()}
        rows.append(row)
        write(GEN / f'eye-k{depth}.json', row)
    utc_receipt('STAGE3', 'SEALED', raw_eye_reads=1, rows=rows, named_letters=0,
                readable_text=False, fitted_eye_keys=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('intake', 'freeze', 'pilot', 'eye'))
    args = parser.parse_args()
    {'intake': intake, 'freeze': freeze, 'pilot': pilot, 'eye': eye}[args.stage]()


if __name__ == '__main__':
    main()
