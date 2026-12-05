"""Replay support algebra, exhaust tiny masks, and audit the January controls."""

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations
import json
from random import Random
import resource
from time import monotonic, process_time

from column_transport import (Column, Inventory, RESULTS, ROOT, bind, bitmap, bits, independent_inventory,
                              incidence_receipt, local_signs, reconstruct, retained, save)
from commute_linear import dense_rref
from hitting_cover import cardinality, verify_cover
from model import check_witness
from run import SEED, paired_plant
from run_pair_census import census as w371_census
from run_transport import map_decision


def independent_signs(columns, prime):
    pairs = tuple(dict.fromkeys((cell.source, cell.target) for cell in columns))
    return map_decision(pairs, prime)[0]


def explicit_collisions(selected, prime):
    """Keep offsets as variables and compare complete free-variable forms."""
    glyphs = sorted({g for columns in selected for cell in columns for g in (cell.source, cell.target)})
    index = {glyph: i for i, glyph in enumerate(glyphs)}
    width = len(glyphs) + len(selected)
    matrix = []
    for r, columns in enumerate(selected):
        for cell in columns:
            row = [0] * width
            row[index[cell.source]] -= 1
            row[index[cell.target]] += 1
            row[len(glyphs) + r] -= 1
            matrix.append(row)
    reduced, pivots = dense_rref(matrix, width, prime)
    free = sorted(set(range(width)) - set(pivots))
    forms = {i: tuple(int(i == k) for k in free) for i in free}
    for i, row in zip(pivots, reduced):
        forms[i] = tuple(-row[k] % prime for k in free)
    return tuple((a, b) for a, b in combinations(glyphs, 2) if forms[index[a]] == forms[index[b]])


def verify_support(maps, prime, certificate):
    selection = certificate['runs']
    first, second = certificate['collision']
    columns = {r: {cell.id: (cell.source, cell.target) for cell in maps[r]} for r in selection}
    named = {g for edges in columns.values() for cell in edges.values() for g in cell}
    assert first != second and {first, second} <= named
    assert len(selection) == len(set(selection)) and len(selection) in (1, 2)
    assert len(selection) == len(certificate['orientations'])
    assert len(certificate['support']) == len(set(certificate['support']))
    used = set()
    for r, obstruction in zip(selection, certificate['orientations']):
        a, b = obstruction
        one, two = columns[r][a], columns[r][b]
        assert one != two
        edges = {one, two}
        implied = edges | {(v, u) for u, v in edges}
        assert (len({u for u, _ in implied}) < len(implied)
                or all(u == v for u, v in edges))
        used.update(obstruction)
    expected = {('glyph', first): -1, ('glyph', second): 1}
    total = Counter()
    for r, i, amount in certificate['terms']:
        assert type(amount) is int and amount
        a, b = columns[r][i]
        total[('glyph', a)] -= amount
        total[('glyph', b)] += amount
        total[('offset', r)] -= amount
        used.add(i)
    assert used == set(certificate['support'])
    assert {key: value % prime for key, value in total.items() if value % prime} == {
        key: value % prime for key, value in expected.items()}
    return {key: value for key, value in total.items() if value} == expected


def short_w371_integer(shape, maps):
    """Rebuild the published W371 short proof using only its named frame cells."""
    _, keys, _, _ = shape
    names = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
    columns = {key: i for i, key in enumerate(keys)}

    def at(panel, a, other, b):
        return columns[tuple(sorted(((names.index(panel), a), (names.index(other), b))))]

    terms = Counter()
    for r, panel, a, other, b in ((0, 'W1', 30, 'E2', 35),
                                   (7, 'E4', 96, 'E5', 97), (7, 'E4', 97, 'E5', 98)):
        terms[r, at(panel, a, other, b)] += 1
        terms[r, at(panel, a - 1, other, b - 1)] -= 1
    terms = tuple((r, c, k) for (r, c), k in sorted(terms.items()) if k)
    orientations = ((at('W1', 31, 'E2', 36), at('W1', 36, 'E2', 41)),
                    (at('E4', 92, 'E5', 93), at('E4', 96, 'E5', 97)))
    support = sorted({c for _, c, _ in terms}.union(*orientations))
    certificate = {'runs': (0, 7), 'collision': (6, 81), 'terms': terms,
                   'orientations': orientations, 'support': support}
    assert verify_support(maps, 83, certificate)
    return certificate


def independent_census(maps, prime, deleted):
    selected = tuple(retained(columns, deleted) for columns in maps)
    signs = tuple(independent_signs(columns, prime) for columns in selected)
    menu = tuple((i,) for i in range(len(maps))) + tuple(combinations(range(len(maps)), 2))
    result = tuple(explicit_collisions([selected[r] for r in choice], prime)
                   if all(signs[r] == (True, False) for r in choice) else () for choice in menu)
    return signs, result


@lru_cache(maxsize=None)
def literal_signs(edges, prime):
    """Enumerate all injective named decks and both cyclic movement signs."""
    return tuple(any(all((coords[b] - sign * coords[a]) % prime == offset
                         for a, b in edges)
                     for coords in permutations(range(prime))
                     for offset in range(prime))
                 for sign in (1, -1))


def tiny_cases():
    # The first F5 case shares a physical edge across both runs. Masking it
    # removes both uses and leaves one edge, admitting either sign in each run.
    yield 5, 'one-column-shared', (
        (Column(0, 0, 1), Column(1, 1, 2)),
        (Column(0, 0, 1), Column(2, 1, 3)))
    yield 5, 'two-independent-conflicts', (
        (Column(0, 0, 1), Column(1, 1, 2), Column(2, 2, 3)),
        (Column(3, 0, 1), Column(4, 1, 2), Column(5, 2, 4)),
        (Column(6, 0, 1), Column(7, 1, 2), Column(8, 2, 3)),
        (Column(9, 0, 1), Column(10, 1, 2), Column(11, 2, 4)))
    yield 5, 'same-glyph-distinct-physical', (
        (Column(0, 0, 1), Column(1, 0, 1), Column(2, 1, 2), Column(3, 2, 3)),
        (Column(4, 0, 1), Column(5, 1, 2), Column(6, 2, 4)))
    yield 3, 'full-prime-cycle', (
        (Column(0, 0, 1), Column(1, 1, 2), Column(2, 2, 0)),
        (Column(3, 0, 2), Column(4, 2, 1), Column(5, 1, 0)))
    rng = Random(20261205398)
    for p in (3, 5):
        for i in range(32):
            runs, next_id = [], 0
            for _ in range(2 + (i % 2)):
                length = rng.randrange(1, 4)
                pairs = zip(rng.sample(range(p), length), rng.sample(range(p), length))
                runs.append(tuple(Column(next_id + j, a, b) for j, (a, b) in enumerate(pairs)))
                next_id += length
            yield p, f'seeded-{i}', tuple(runs)


def powerset(domain):
    deleted = 0
    while True:
        yield deleted
        if deleted == domain:
            return
        deleted = (deleted - domain) & domain


def tiny_controls():
    results = []
    for prime, name, maps in tiny_cases():
        inv = Inventory(maps, prime)
        monotone = all(literal_signs(tuple(sorted({(e.source, e.target) for e in cols})), prime)[0]
                       for cols in maps)
        clear, collisions, certificates, masks, monotone_edges = {}, 0, 0, 0, 0
        for deleted in powerset(inv.domain):
            selected = tuple(retained(run, deleted) for run in maps)
            signs = tuple(literal_signs(tuple(sorted((e.source, e.target) for e in cols)), prime)
                          for cols in selected)
            assert tuple(local_signs(cols, prime)[0] for cols in selected) == signs
            expected = tuple(explicit_collisions([selected[r] for r in subset], prime)
                             if all(signs[r] == (True, False) for r in subset) else ()
                             for subset in inv.subsets)
            assert inv.census(deleted) == expected
            for subset, pairs in zip(inv.subsets, expected):
                proof = inv.subset(subset, deleted)
                assert (proof is not None) == bool(pairs)
                if proof:
                    assert not deleted & bitmap(proof['support'])
                    assert proof['collision'] in pairs
                    verify_support(maps, prime, proof)
                    certificates += 1
            free = not any(expected)
            if monotone:
                for c in bits(deleted):
                    assert not clear[deleted ^ (1 << c)] or free
                    monotone_edges += 1
            clear[deleted] = free
            masks += 1
            collisions += any(expected)
        optimum = min(cardinality(mask) for mask, free in clear.items() if free)
        results.append({'prime': prime, 'name': name, 'masks': masks, 'collision_masks': collisions,
                        'certificates': certificates, 'monotone_edges': monotone_edges, 'minimum': optimum})
        if name == 'one-column-shared':
            assert optimum == 1 and not clear[0] and clear[1]
        if name == 'two-independent-conflicts':
            assert optimum == 2
        if name == 'same-glyph-distinct-physical':
            assert not clear[1] and not clear[2]
    return results


def masked_control(inv):
    totals = Counter()
    for deleted in (0, *(1 << c for c in bits(inv.domain))):
        complete = inv.census(deleted)
        count = sum(bool(pairs) for pairs in complete)
        totals['masks'] += 1
        totals['checks'] += len(complete)
        totals['collision_masks'] += bool(count)
        totals['colliding_subsets'] += count
    return totals


def incidence_controls(words, shape):
    actions = tuple(dict.fromkeys(a for word in words for a in word))
    rng = Random(SEED)
    trials = []
    for draw in range(1, 65):
        packet = paired_plant(words, actions, rng)
        if packet is None:
            continue
        legal, arbitrary, witness = packet
        physical = check_witness(words, legal, 83, witness, True)
        entries = {}
        for mode, rows in (('dihedral', legal), ('arbitrary', arbitrary)):
            maps = bind(shape, rows)
            inv = Inventory(maps, 83)
            signs, independent = independent_census(maps, 83, 0)
            assert inv.census(0) == independent
            old = w371_census(words, rows)
            old_counts = {tuple(r - 1 for r in row['runs']): row['collisions'] for row in old}
            assert all(len(group) == old_counts.get(subset, 0) for subset, group in zip(inv.subsets, independent))
            masked = masked_control(inv)
            entries[mode] = {'signs': signs, 'zero_mask_exclusions': sum(map(bool, independent)), **masked}
            if mode == 'dihedral':
                assert not masked['collision_masks']
                assert all(any(options) for options in signs)
        trials.append({'draw': draw, 'physical': physical, **entries})
        if len(trials) == 8:
            break
    assert len(trials) == 8
    return trials


def controls():
    start, wall = process_time(), monotonic()
    tiny = tiny_controls()
    physical, shape = reconstruct()
    sparse = incidence_controls(physical.words, shape)
    result = {'tiny': tiny, 'sparse': sparse, 'geometry': incidence_receipt(shape),
              'cpu_seconds': process_time() - start, 'wall_seconds': monotonic() - wall}
    save(RESULTS / 'controls.json', result)
    print('tiny', len(tiny), sum(row['masks'] for row in tiny), 'incidence', len(sparse), flush=True)


def rejected(function):
    try:
        function()
    except (AssertionError, KeyError, ValueError):
        return True
    raise AssertionError('The corrupted proof was accepted')


def compare_witnesses(maps, target):
    reflection = json.loads((RESULTS / 'reflection_cut.json').read_text())
    walk = json.loads((RESULTS / 'repair_walk.json').read_text())
    portfolio = json.loads((RESULTS / 'bounds_portfolio.json').read_text())
    refine = json.loads((RESULTS / 'portfolio_refine.json').read_text())
    candidates = {'reflection_cut': reflection['winners'][0]['mask'], 'repair_walk': walk['best_mask'],
                  'bounds_portfolio': portfolio['upper'], 'portfolio_refine': refine['upper']}
    wider = RESULTS / 'portfolio_wide.json'
    if wider.exists():
        candidates['portfolio_wide'] = json.loads(wider.read_text())['upper']
    if target:
        candidates['primary'] = target['upper']
    available = {cell.id for run in maps for cell in run}
    for columns in candidates.values():
        assert len(columns) == len(set(columns)) and set(columns) <= available
        _, collisions = independent_census(maps, 83, bitmap(columns))
        assert not any(collisions)
    name = min(candidates, key=lambda route: (len(candidates[route]), route))
    signs, clear = independent_census(maps, 83, bitmap(candidates[name]))
    assert not any(clear)
    for field in ('field_pack', 'integer_pack'):
        used = set()
        for proof in portfolio[field]:
            integer = verify_support(maps, 83, proof)
            assert field != 'integer_pack' or integer
            assert used.isdisjoint(proof['support'])
            used.update(proof['support'])
    denominator = refine['fractional_denominator']
    load = Counter()
    total = 0
    integer_total = 0
    for weighted in refine['fractional_leaf']:
        proof, weight = weighted['proof'], weighted['weight']
        integer = verify_support(maps, 83, proof)
        assert integer == proof['integer']
        assert type(weight) is int and 0 < weight <= denominator
        load.update({c: weight for c in proof['support']})
        total += weight
        if integer:
            integer_total += weight
    assert max(load.values(), default=0) <= denominator
    rounded = (total + denominator - 1) // denominator
    assert rounded == refine['lower']
    return {'cardinalities': {route: len(columns) for route, columns in candidates.items()},
            'best_route': name, 'columns': candidates[name], 'signs': signs,
            'field_pack': len(portfolio['field_pack']), 'integer_pack': len(portfolio['integer_pack']),
            'fractional_numerator': total, 'fractional_denominator': denominator,
            'fractional_lower': rounded, 'integer_fractional_numerator': integer_total,
            'integer_fractional_lower': (integer_total + denominator - 1) // denominator}


def audit_target():
    began, wall = process_time(), monotonic()
    previous = json.loads((RESULTS / 'controls.json').read_text())
    target_path = RESULTS / 'target.json'
    target = json.loads(target_path.read_text()) if target_path.exists() else None
    assert process_time() - began + previous['cpu_seconds'] < 600
    csv, shape, maps = independent_inventory()
    assert len(csv.rows) == 9 and sum(map(len, csv.rows)) == 1027
    geometry = json.loads(json.dumps(incidence_receipt(shape)))
    assert previous['geometry'] == geometry
    baseline_signs, baseline = independent_census(maps, 83, 0)
    assert all(signs == (True, False) for signs in baseline_signs)
    if target:
        assert target['geometry'] == geometry
        assert baseline == tuple(tuple(map(tuple, entry['forced_equalities'])) for entry in target['baseline'])
        deleted = bitmap(target['upper'])
        final_signs, final = independent_census(maps, 83, deleted)
        assert not any(final) and tuple(map(tuple, target['upper_signs'])) == final_signs
    integer_census = json.loads((RESULTS / 'integer_census.json').read_text())
    field_cells = tuple(tuple(map(tuple, entry['modular'])) for entry in integer_census['baseline'])
    assert field_cells == baseline
    for cell in integer_census['baseline']:
        if cell['witness'] is not None:
            assert verify_support(maps, 83, cell['witness'])
            assert cell['witness']['collision'] in cell['integer']
    known_proof = short_w371_integer(shape, maps)
    corrupted = dict(known_proof, terms=known_proof['terms'][:-1])
    assert rejected(lambda: verify_support(maps, 83, corrupted))
    coverage = 0
    integer_count = 0
    cover_hash = None
    corrupt_cover_rejected = None
    if target and target['cover']:
        data = (ROOT / target['cover']).read_bytes()
        cover_hash = sha256(data).hexdigest()
        cover = json.loads(data)
        assert cover['budget'] + 1 == target['lower']
        support_ids = [p['support'] for p in cover['supports']]
        for proof in cover['supports']:
            integer = verify_support(maps, 83, proof)
            assert integer == proof['integer']
            integer_count += integer
        coverage = verify_cover(support_ids, cover['nodes'], cover['root'], cover['budget'])
        assert coverage == target['cover_nodes']
        bad_nodes = list(cover['nodes'])
        bad_nodes[cover['root']] = ['pack', []]
        corrupt_cover_rejected = rejected(lambda: verify_cover(support_ids, bad_nodes, cover['root'], cover['budget']))
    alternatives = compare_witnesses(maps, target)
    lower = max(target['lower'] if target and coverage else 0, alternatives['fractional_lower'],
                alternatives['field_pack'])
    upper = len(alternatives['columns'])
    assert lower <= upper
    consumed = process_time() - began
    assert previous['cpu_seconds'] + integer_census['cpu_seconds'] + consumed < 600
    receipt = {'status': 'exact' if lower == upper else 'bounded',
               'lower': lower, 'upper': upper, 'baseline_checks': len(baseline),
               'upper_checks': len(baseline), 'baseline_collisions': sum(map(len, baseline)),
               'primary_result_present': target is not None, 'alternatives': alternatives,
               'cover_nodes': coverage, 'cover_sha256': cover_hash, 'cover_integer_supports': integer_count,
               'published_integer_certificate': known_proof, 'invalid_integer_certificate_rejected': True,
               'invalid_cover_rejected': corrupt_cover_rejected, 'cpu_seconds': consumed,
               'wall_seconds': monotonic() - wall,
               'input_sha256': {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in (
                   'data/derived/messages.json', 'data/derived/trigrams.csv',
                   'scripts/work/W371/run_transport.py', 'scripts/work/W371/run_pair_census.py',
                   'scripts/work/W371/short_transport.py')}}
    save(RESULTS / 'target_audit.json', receipt)
    print('audit', receipt['status'], 'bounds', lower, upper,
          'nodes', coverage, 'cpu', consumed, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'target'))
    stage = parser.parse_args().stage
    if stage == 'controls':
        resource.setrlimit(resource.RLIMIT_CPU, (550, 550))
        controls()
    else:
        controls_cpu = json.loads((RESULTS / 'controls.json').read_text())['cpu_seconds']
        integer_cpu = json.loads((RESULTS / 'integer_census.json').read_text())['cpu_seconds']
        remaining_cpu = max(1, int(600 - controls_cpu - integer_cpu - 70))
        resource.setrlimit(resource.RLIMIT_CPU, (remaining_cpu, remaining_cpu))
        audit_target()


if __name__ == '__main__':
    main()
