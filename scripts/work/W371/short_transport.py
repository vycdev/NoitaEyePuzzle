"""Lift W333's specified three-link integer collision into the dihedral law."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from random import Random
import resource
from time import monotonic, process_time

from run import CATALOGUE, GENERATED, RESULTS, SEED, eye_models, paired_plant, rebuild_csv, stamp, write
from run_transport import NAMES, diagonal_runs, reflection, replay_pairs, runs

LINKS = (((1, 30), (2, 35)), ((6, 96), (8, 97)), ((6, 97), (8, 98)))


def covering_runs(words, enumerate_runs):
    groups = defaultdict(list)
    all_runs = enumerate_runs(words)
    for (p, t), (q, u) in LINKS:
        match, = [r for r in all_runs if r[0] == p and r[2] == q and
                  t - 1 - r[1] == u - 1 - r[3] and 0 <= t - 1 - r[1] < r[4]]
        groups[match].append(t - 1 - match[1])
    return dict(groups)


def shortened_span(words, rows, run, action_offsets):
    p, t, q, u, length = run
    assert t and u and words[p][t:t+length] == words[q][u:u+length]
    relative_reads = range(-1, length)
    pairs = {i: (rows[p][t+i], rows[q][u+i]) for i in relative_reads}
    first, last = min(action_offsets) - 1, max(action_offsets)
    spans = []
    for lo in range(-1, first + 1):
        for hi in range(last, length):
            images = tuple(dict.fromkeys(pairs[i] for i in range(lo, hi + 1)))
            result = reflection(images, 83)
            if not replay_pairs(images, result, -1, 83):
                spans.append((hi - lo, lo, hi, result))
    independent_minima = []
    for i, j in combinations(relative_reads, 2):
        a, b = pairs[i]
        c, d = pairs[j]
        if a == c and b == d:
            continue
        # A reversal must extend both directed edges with their inverses.
        imposed = {(a, b), (b, a), (c, d), (d, c)}
        conflicting = len({v for v, _ in imposed}) < len(imposed)
        two_fixed = a == b and c == d
        if conflicting or two_fixed:
            lo, hi = min(first, i), max(last, j)
            independent_minima.append((hi - lo, lo, hi))
    if not spans:
        assert not independent_minima
        return None
    width, lo, hi, result = min(spans)
    assert (width, lo, hi) == min(independent_minima)
    assert words[p][t+lo+1:t+hi+1] == words[q][u+lo+1:u+hi+1]
    assert result['kind'] == 'ref_conflicting_partner' or result['kind'] == 'ref_two_fixed'
    pair_cells = []
    for edge in result['edges']:
        hit = next(i for i in range(lo, hi + 1) if pairs[i] == edge)
        pair_cells.append([[NAMES[p], t+hit+1, edge[0]], [NAMES[q], u+hit+1, edge[1]]])
    return {'actions': width, 'action_spans': [[NAMES[p], t+lo+2, t+hi+1], [NAMES[q], u+lo+2, u+hi+1]],
            'reflections_fail_by': result['kind'], 'literal_pairs': pair_cells,
            'candidate_spans': (first + 2) * (length - last), 'obstructed_spans': len(spans)}


def deltas(words, rows):
    differences = []
    for (p, t), (q, u) in LINKS:
        assert words[p][t-1] == words[q][u-1]
        left = (rows[p][t-2], rows[p][t-1])
        right = (rows[q][u-2], rows[q][u-1])
        differences.append((left, right))
    return differences


def integer_certificate(differences):
    matches = []
    for weight in product((1, -1), repeat=len(differences)):
        total = Counter()
        for ((a, b), (c, d)), k in zip(differences, weight):
            total[b] += k
            total[a] -= k
            total[d] -= k
            total[c] += k
        if {c: v for c, v in total.items() if v} == {6: 1, 81: -1}:
            matches.append(weight)
    selected, = matches
    # Independently sum four coefficient indicators for every field label.
    for glyph in range(83):
        coefficient = sum(k * ((glyph == b) + (glyph == c) - (glyph == a) - (glyph == d))
                          for k, ((a, b), (c, d)) in zip(selected, differences))
        assert coefficient == (glyph == 6) - (glyph == 81)
    return selected


def controls():
    now = process_time(), monotonic()
    words = tuple(tuple(row) for row in json.loads((GENERATED / 'incidence.json').read_text()))
    groups = covering_runs(words, runs)
    assert groups == covering_runs(words, diagonal_runs)
    rng = Random(SEED)
    actions = tuple(dict.fromkeys(a for word in words for a in word))
    counts = Counter()
    accepted = 0
    for _ in range(64):
        packet = paired_plant(words, actions, rng)
        if packet is None:
            continue
        rows, _, witness = packet
        moves = witness['moves']
        for run, offsets in groups.items():
            p, t, q, u, _ = run
            negative = sum(moves[a][0] == -1 for a in (*words[p][:t], *words[q][:u])) % 2
            located = shortened_span(words, rows, run, offsets)
            assert not (negative and located)
            counts['reflected_runs' if negative else 'rotated_runs'] += 1
            counts['controlled_obstructions'] += located is not None
        accepted += 1
        if accepted == 8:
            break
    assert accepted == 8 and counts['reflected_runs'] > 0
    return {'plants': accepted, 'checks': counts, **stamp(now)}


def target():
    assert (RESULTS / 'short_transport_controls.json').exists()
    primary_receipt = json.loads((RESULTS / 'target.json').read_text())
    assert primary_receipt['cpu_seconds'] < 2380
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    now = process_time(), monotonic()
    physical, _, _, _, _ = eye_models(CATALOGUE)
    independent = rebuild_csv()
    first = covering_runs(physical.words, runs)
    second = covering_runs(independent.words, diagonal_runs)
    assert first == second and len(first) == 2
    certificates = []
    for run, offsets in first.items():
        one = shortened_span(physical.words, physical.rows, run, offsets)
        two = shortened_span(independent.words, independent.rows, run, offsets)
        assert one is not None and one == two
        certificates.append(two)
    a = deltas(physical.words, physical.rows)
    b = deltas(independent.words, independent.rows)
    assert a == b
    coefficients = integer_certificate(b)
    assert all(c['reflections_fail_by'] == 'ref_conflicting_partner' for c in certificates)
    return {'w333_links': [[[NAMES[p], i], [NAMES[q], j]] for (p, i), (q, j) in LINKS],
            'spans': certificates, 'transitions': b, 'coefficients': coefficients,
            'forced_collision': [6, 81], 'modulus_independent': True, **stamp(now)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'target'))
    stage = parser.parse_args().stage
    result = controls() if stage == 'controls' else target()
    write(RESULTS / f'short_transport_{stage}.json', result)
    print(stage, result, flush=True)


if __name__ == '__main__':
    main()
