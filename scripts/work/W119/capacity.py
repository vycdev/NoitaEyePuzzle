#!/usr/bin/env python3
"""Measure edit-identification power with naturally available residual label pairs."""

import argparse
import random
import time
from collections import Counter, defaultdict
from itertools import product

from anchored_nulls import GEOMETRIES
from boundary import (
    EXTENT, GENERATED, RESULTS, Site, digest, entries_from_rows, file_record, insert_arrows,
    load, open_brute, open_detector, read_bodies, save, score_packet, selector, simple_report,
)
from graft import diagnostic
from literal import check_histograms, independent_catalogue, kernel, literal_indices, verify_packet
from phase_neutral import ARMS, scramble_flank
from plants import fill_body, make_packet, story


PER_ARM = 72
SEEDS = {'pair': (119831226, 119931226), 'source': (120031226, 120131226)}


def paths(law):
    stem = 'capacity' if law == 'pair' else 'source_capacity'
    return {
        'packets': GENERATED / f'{stem}_packets.json', 'answers': GENERATED / f'{stem}_answers.json',
        'predictions': GENERATED / f'{stem}_predictions.json',
        'input': RESULTS / f'{stem}_input.json', 'seal': RESULTS / f'{stem}_seal.json',
        'grade': RESULTS / f'{stem}.json',
    }


def weighted(items, rng):
    total = sum(weight for _, weight in items)
    if total == 0:
        return None
    roll = rng.randrange(total)
    for value, weight in items:
        if roll < weight:
            return value
        roll -= weight
    raise AssertionError('weighted choice exhausted')


def fits(seq, allocated, cell, name):
    return all(i not in allocated or seq[i] != name for i in (cell - 1, cell + 1))


def allowed_pairs(sequences, assigned, capacities, physical, charts, law, rng):
    forward, inverse = charts
    usable = [Counter({x: n for x, n in left.items() if n and fits(seq, fixed, p, x)})
              for seq, fixed, left, p in zip(sequences, assigned, capacities, physical)]
    a, b = usable
    new_left = [(x, n) for x, n in a.items() if x not in forward]
    new_right = [(y, n) for y, n in b.items() if y not in inverse]
    if law == 'source':
        old_choices = [(x, a[x]) for x, y in forward.items() if b[y]]
        chosen = weighted(old_choices + (new_left if new_right else []), rng)
        if chosen is None:
            return None
        partner = forward[chosen] if chosen in forward else weighted(new_right, rng)
        return chosen, partner
    options = [((x, y), a[x] * b[y]) for x, y in forward.items()]
    no_mapping = object()
    options.append((no_mapping, sum(n for _, n in new_left) * sum(n for _, n in new_right)))
    chosen = weighted(options, rng)
    if chosen is no_mapping:
        return weighted(new_left, rng), weighted(new_right, rng)
    return chosen


def capacity_trace(scaffold, intervals, hist, kind, law, rng):
    site = Site('fixture', *intervals, 'left')
    sequences = [scaffold[name].copy() for name in site.names]
    pair_coords = site.coords(EXTENT)
    rel = literal_indices(kind, 0, EXTENT)
    # The first corrected phase pair uses one of the two first physical cells.
    variable = rel if kind == 'substitution' else rel[1:]
    variable_phys = [(pair_coords[0][i], pair_coords[1][j]) for i, j in variable]
    assigned = []
    capacities = []
    for side, (name, lo, hi) in enumerate(intervals):
        fixed = set(range(12)) | set(range(lo - EXTENT, hi + 1))
        fixed.difference_update(pair[side] for pair in variable_phys)
        assigned.append(fixed)
        capacities.append(hist[name] - Counter(sequences[side][i] for i in sorted(fixed)))
    fixed_core = site.core(scaffold)
    if kind != 'substitution':
        i, j = rel[0]
        anchor = [(sequences[0][pair_coords[0][i]], sequences[1][pair_coords[1][j]])]
    else:
        anchor = []
    charts = insert_arrows(fixed_core + anchor)
    assert charts is not None
    for physical in variable_phys:
        choice = allowed_pairs(sequences, assigned, capacities, physical, charts, law, rng)
        if choice is None:
            return None
        charts = insert_arrows([choice], *charts)
        assert charts is not None
        for i, (cell, glyph) in enumerate(zip(physical, choice)):
            sequences[i][cell] = glyph
            capacities[i][glyph] -= 1
            assigned[i].add(cell)
    packet = scaffold.copy()
    for seq, (name, lo, hi) in zip(sequences, intervals):
        fragment = seq[lo - EXTENT:hi + 1]
        packet[name], _ = fill_body(hist[name], seq[:12], fragment, lo - EXTENT, rng)
    check_histograms(packet, hist)
    return packet


def true_registration(packet, intervals, kind):
    site = Site('truth', *(tuple(item) for item in intervals), 'left')
    core = site.core(packet)
    a, b = [tuple(packet[name][p] for p in side) for name, side in zip(site.names, site.coords(EXTENT))]
    rel = literal_indices(kind, 0, EXTENT)
    assert not kernel(core + [(a[0], b[0])])
    assert kernel(core + [(a[i], b[j]) for i, j in rel])
    return sum((a[i], b[j]) in core for i, j in rel if min(i, j) >= 8)


def generate(law):
    started = time.perf_counter()
    files = paths(law)
    layout_seed, case_seed = SEEDS[law]
    hist = {name: Counter(seq) for name, seq in read_bodies().items()}
    rng = random.Random(layout_seed)
    grid = list(product(range(4), range(2), range(PER_ARM)))
    layouts = {}
    for geo, (label, names, base, excess) in enumerate(GEOMETRIES):
        jitter = range(-4, 5) if geo == 0 else range(5)
        for row in range(PER_ARM):
            starts = [p + rng.choice(jitter) for p in base]
            layouts[geo, row] = {'names': names, 'starts': starts, 'repeat_excess': excess,
                                 'block': row % 2, 'geometry': label}
    rng.shuffle(grid)
    packets = {}
    truth = {}
    missing = 0
    for serial, (arm_i, geo, row) in enumerate(grid, 1):
        arm, layout = ARMS[arm_i], layouts[geo, row]
        kind = 'substitution' if arm == 'anchored_decoy' else arm
        seed = case_seed + 1000 * arm_i + 100 * geo + row
        own_rng = random.Random(seed)
        scaffold, intervals, _, _ = make_packet(kind, layout, hist, own_rng, 0)
        for attempts in range(1, 1001):
            packet = capacity_trace(scaffold, intervals, hist, kind, law, own_rng)
            if packet is not None:
                break
        found = packet is not None
        learned = None
        if found:
            if arm == 'anchored_decoy':
                packet, _ = scramble_flank(packet, intervals, own_rng)
            else:
                learned = true_registration(packet, intervals, kind)
        else:
            missing += 1
        id_ = f'M{serial:03}'
        if found:
            packets[id_] = packet
        truth[id_] = {'arm': arm, 'geometry': layout['geometry'], 'site': intervals, 'layout_index': row,
                      'actual_event': story(kind, row), 'seed': seed, 'attempts': attempts, 'generated': found,
                      'fully_outer_core_occurrences_before_overlap': learned}
    assert len({digest(packet) for packet in packets.values()}) == len(packets)
    report = {'packets': save(files['packets'], packets, compact=True),
              'answers': save(files['answers'], truth, compact=True), 'missing': missing,
              'wall_seconds': round(time.perf_counter() - started, 6)}
    save(files['input'], report)
    print(report, flush=True)


def score(law):
    started = time.perf_counter()
    files = paths(law)
    packets = load(files['packets'])
    brute = open_brute()
    result = {}
    with open_detector() as detector:
        for number, (id_, packet) in enumerate(packets.items(), 1):
            cuts, selected = selector(detector, packet)
            independent_catalogue(brute, packet, cuts, selected)
            entries = entries_from_rows(selected)
            standard = score_packet(packet, entries)
            verify_packet(packet, entries, standard)
            alternative = diagnostic(packet, entries, standard, report_candidates=True)
            result[id_] = {'catalogue': entries, 'cuts': cuts, 'standard': simple_report(standard),
                           'alternate': alternative, 'packet_sha256': digest(packet),
                           'standard_dispositions': [[*key, val] for key, val in standard['status'].items()]}
            if number % 72 == 0:
                print(f'{law} capacity cohort: {number} packets independently replayed', flush=True)
    assert detector.returncode == 0
    report = {'predictions': save(files['predictions'], result, compact=True),
              'wall_seconds': round(time.perf_counter() - started, 6)}
    save(files['seal'], report)
    print(report, flush=True)


def grade(law):
    started = time.perf_counter()
    files = paths(law)
    input_pin = load(files['input'])
    prediction_pin = load(files['seal'])
    assert input_pin['answers'] == file_record(files['answers']) and input_pin['packets'] == file_record(files['packets'])
    assert prediction_pin['predictions'] == file_record(files['predictions'])
    packets, truth, scored = map(load, (files['packets'], files['answers'], files['predictions']))
    counters = defaultdict(Counter)
    availability = defaultdict(Counter)
    drop = defaultdict(Counter)
    cases = []
    for id_, ans in truth.items():
        kind = ans['arm']
        by = ans['geometry'], kind
        count = counters[by]
        count['assigned'] += 1
        if not ans['generated']:
            count['generation_cap'] += 1
            continue
        obs = scored[id_]
        assert digest(packets[id_]) == obs['packet_sha256']
        alt = {(p, side): found for p, side, found in obs['alternate']}
        sites = [p for p, a, b in obs['catalogue'] if [a, b] == ans['site']]
        if kind == 'anchored_decoy':
            count['decoy_original_declarations'] += any(r['status'] == 'unique_type' for r in obs['standard']['selected'])
            count['decoy_alternate_declarations'] += any(r['status'] == 'unique_type' for r in alt.values())
            count['decoy_intended_core'] += bool(sites)
            continue
        observed_arrows = true_registration(packets[id_], ans['site'], kind)
        assert observed_arrows == ans['fully_outer_core_occurrences_before_overlap']
        availability[by][observed_arrows] += 1
        if not sites:
            drop[by]['missing_core'] += 1
            continue
        [name] = sites
        count['exact_core'] += 1
        count['at_least_two_true_core_occurrences'] += observed_arrows >= 2
        which = name, 'left'
        states = {(p, side): status for p, side, status in obs['standard_dispositions']}
        original = [row['supported_types'] for row in obs['standard']['selected'] if (row['id'], row['side']) == which]
        found = alt.get(which)
        count['original_selected'] += states[which] == 'selected'
        correct_old = original == [[kind]]
        correct_alt = found is not None and found['types'] == [kind]
        count['original_correct'] += correct_old
        count['alternate_correct'] += correct_alt
        count['both_correct'] += correct_old and correct_alt
        if not correct_alt:
            if found is None:
                drop[by]['not_eligible'] += 1
            else:
                [expected] = [row for row in found['candidates'] if row[:2] == [kind, 0]]
                if expected[2] == 'too_few_predictions' and observed_arrows >= 2:
                    drop[by]['too_few_after_original_halo_overlap'] += 1
                else:
                    drop[by][expected[2] if expected[2] != 'supported' else found['status']] += 1
        cases.append({'id': id_, 'original_selection': states[which], 'original_type': original,
                      'alternate': found['types'] if found else None, **ans})
    summaries = [{'geometry': geo, 'arm': arm, 'counts': count, 'alternate_failure': drop[geo, arm],
                  'fully_outer_known_arrow_histogram': availability[geo, arm]}
                 for (geo, arm), count in sorted(counters.items())]
    power = all(s['counts']['assigned'] == PER_ARM and (
        s['counts']['decoy_alternate_declarations'] <= 6 if s['arm'] == 'anchored_decoy' else
        s['counts']['alternate_correct'] >= 54) for s in summaries)
    report = {'phase_neutral_powered': power, 'groups': summaries, 'edited_cases': cases,
              'wall_seconds': round(time.perf_counter() - started, 6)}
    save(files['grade'], report)
    print({k: v for k, v in report.items() if k != 'edited_cases'}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('generate', 'score', 'grade'))
    parser.add_argument('--law', choices=tuple(SEEDS), default='pair')
    args = parser.parse_args()
    {'generate': generate, 'score': score, 'grade': grade}[args.stage](args.law)
