"""Search for a short contradiction with independent signed run transports."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random
from time import monotonic, process_time

from run414 import SEED, independent_inventory, load, paired_plant, reconstruct, save
from column_transport import bind, bitmap, local_signs, retained
from commute_linear import BudgetReached, Echelon, add_scaled, checkpoint, dense_rref
from follow414 import union_mask
from mask_audit import literal_signs, tiny_cases
from robust414 import open_cover, save_cover
from run_transport import map_decision


SIGNS = (1, -1)


def retained_maps(maps, shape, observation_mask):
    omitted = bitmap(i for i, pair in enumerate(shape[1]) if any(cell in observation_mask for cell in pair))
    return tuple(retained(run, omitted) for run in maps)


def sign_options(maps, prime):
    return [tuple(sign for sign, valid in zip(SIGNS, local_signs(run, prime)[0]) if valid) for run in maps]


def independently_allowed(maps, prime):
    return [tuple(sign for sign, valid in zip(SIGNS, map_decision(tuple((e.source, e.target) for e in run), prime)[0])
                  if valid) for run in maps]


def sparse_system(maps, selected, signs, prime):
    system = Echelon(prime)
    glyphs = set()
    for r, sign in zip(selected, signs):
        for edge in maps[r]:
            a, b = edge.source, edge.target
            glyphs.update((a, b))
            equation = {}
            for col, coef in ((b, 1), (a, -sign), (prime + r, -1)):
                add_scaled(equation, {col: 1}, coef, prime)
            system.insert(equation, (r, edge.id))
    groups = defaultdict(list)
    for glyph in sorted(glyphs):
        reduced, _ = system.reduce({glyph: 1})
        groups[tuple(sorted(reduced.items()))].append(glyph)
    return system, groups


def dense_collisions(maps, selected, signs, prime):
    glyphs = sorted({g for r in selected for edge in maps[r] for g in (edge.source, edge.target)})
    coordinate = {g: j for j, g in enumerate(glyphs)}
    width = len(glyphs) + len(selected)
    matrix = []
    for j, (r, sign) in enumerate(zip(selected, signs)):
        for edge in maps[r]:
            row = [0] * width
            row[coordinate[edge.source]] -= sign
            row[coordinate[edge.target]] += 1
            row[len(glyphs) + j] -= 1
            matrix.append([c % prime for c in row])
    reduced, pivots = dense_rref(matrix, width, prime)
    free = sorted(set(range(width)) - set(pivots))
    forms = {i: tuple(int(i == k) for k in free) for i in free}
    forms.update({i: tuple(-row[k] % prime for k in free) for i, row in zip(pivots, reduced)})
    return {(a, b) for a, b in combinations(glyphs, 2) if forms[coordinate[a]] == forms[coordinate[b]]}


def classify(maps, selected, allowed, prime, deadline):
    proofs = []
    for signs in product(*(allowed[r] for r in selected)):
        checkpoint(deadline)
        system, groups = sparse_system(maps, selected, signs, prime)
        pair = next((tuple(group[:2]) for group in groups.values() if len(group) > 1), None)
        if pair is None:
            return {'state': 'open', 'signs': signs}
        a, b = pair
        residual, proof = system.reduce({a: 1, b: prime - 1})
        assert not residual
        proofs.append({'signs': signs, 'pair': pair, 'terms': [(r, c, k) for (r, c), k in sorted(proof.items())]})
    return {'state': 'excluded', 'proofs': proofs}


def verify_decision(maps, selected, allowed, prime, decision):
    if decision['state'] == 'open':
        signs = decision['signs']
        assert len(signs) == len(selected) and all(sign in allowed[r] for r, sign in zip(selected, signs))
        assert not dense_collisions(maps, selected, signs, prime)
        return 0
    assert decision['state'] == 'excluded'
    expected = set(product(*(allowed[r] for r in selected)))
    edges = {(r, e.id): (e.source, e.target) for r in selected for e in maps[r]}
    names = {g for pair in edges.values() for g in pair}
    for proof in decision['proofs']:
        signs = tuple(proof['signs'])
        expected.remove(signs)
        orientation = dict(zip(selected, signs))
        a, b = proof['pair']
        assert a != b and {a, b} <= names
        total, used = Counter(), set()
        for r, c, k in proof['terms']:
            assert (r, c) not in used and 0 < k < prime
            used.add((r, c))
            source, target = edges[r, c]
            total['glyph', target] += k
            total['glyph', source] -= k * orientation[r]
            total['offset', r] -= k
        assert {k: v % prime for k, v in total.items() if v % prime} == {
            ('glyph', a): 1, ('glyph', b): prime - 1}
    assert not expected
    return len(decision['proofs'])


def qualification():
    began, wall = process_time(), monotonic()
    deadline = began + 60
    counts = Counter()
    for prime, _, original in tiny_cases():
        counts['tiny_menus'] += 1
        cids = sorted({edge.id for run in original for edge in run})
        for removed in (0, *(1 << c for c in cids)):
            maps = tuple(retained(run, removed) for run in original)
            allowed = sign_options(maps, prime)
            assert allowed == independently_allowed(maps, prime)
            for r, rows in enumerate(maps):
                edges = tuple(sorted((e.source, e.target) for e in rows))
                assert allowed[r] == tuple(s for s, ok in zip(SIGNS, literal_signs(edges, prime)) if ok)
            for size in range(1, len(maps) + 1):
                for subset in combinations(range(len(maps)), size):
                    for signs in product(SIGNS, repeat=size):
                        checkpoint(deadline)
                        _, groups = sparse_system(maps, subset, signs, prime)
                        assert {pair for group in groups.values() for pair in combinations(group, 2)} == (
                            dense_collisions(maps, subset, signs, prime))
                        counts['tiny_signed_checks'] += 1
                    decision = classify(maps, subset, allowed, prime, deadline)
                    counts['tiny_proof_faces'] += verify_decision(maps, subset, allowed, prime, decision)
                    counts['tiny_subsets'] += 1

    box, shape = reconstruct()
    union = union_mask(shape)
    rng = Random(SEED)
    draws = 0
    while counts['legal_open'] < 8 and draws < 64:
        draws += 1
        packet = paired_plant(box.words, box.actions, rng)
        if packet is None:
            continue
        legal, arbitrary, planted = packet
        for label, rows in (('legal', legal), ('arbitrary', arbitrary)):
            maps = retained_maps(bind(shape, rows), shape, union)
            allowed = sign_options(maps, 83)
            assert allowed == independently_allowed(maps, 83)
            subset = tuple(range(len(maps)))
            if label == 'legal':
                coords = planted['coordinates']
                negative = {a for a, move in planted['moves'].items() if move[0] == -1}
                for r, (p, t, q, u, _) in enumerate(shape[0]):
                    s = (-1) ** (sum(a in negative for a in box.words[p][:t])
                                 + sum(a in negative for a in box.words[q][:u]))
                    assert s in allowed[r]
                    assert len({(coords[e.target] - s * coords[e.source]) % 83 for e in maps[r]}) <= 1
            answer = classify(maps, subset, allowed, 83, deadline)
            verify_decision(maps, subset, allowed, 83, answer)
            assert label != 'legal' or answer['state'] == 'open'
            counts[f'{label}_{answer["state"]}'] += 1
    assert counts['legal_open'] == 8
    save('transport_controls', {**counts, 'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print(dict(counts), flush=True)


def search():
    began, wall = process_time(), monotonic()
    deadline = began + 390
    assert load('transport_controls')['legal_open'] == 8
    primary, shape = reconstruct()
    maps = retained_maps(bind(shape, primary.rows), shape, union_mask(shape))
    allowed = sign_options(maps, 83)
    complete, incomplete, results = [], [], []
    try:
        for size in range(1, len(maps) + 1):
            current = []
            for subset in combinations(range(len(maps)), size):
                checkpoint(deadline)
                verdict = classify(maps, subset, allowed, 83, deadline)
                current.append({'runs': subset, **verdict})
            complete.append(size)
            results.extend(current)
            if any(row['state'] == 'excluded' for row in current):
                break
    except BudgetReached:
        incomplete = current
    pin = save_cover('transport_proofs', {'sizes': complete, 'decisions': results, 'partial': incomplete,
                                         'allowed': allowed, 'retained_edges': [len(run) for run in maps]})
    save('transport_search', {'proof_pin': pin, 'cpu_seconds': process_time() - began,
                              'wall_seconds': monotonic() - wall})
    print('run subset sizes', complete, 'decisions', len(results), 'partial', len(incomplete), flush=True)


def audit():
    began, wall = process_time(), monotonic()
    deadline = began + 100
    _, shape, original = independent_inventory()
    maps = retained_maps(original, shape, union_mask(shape))
    allowed = independently_allowed(maps, 83)
    record = open_cover(load('transport_search')['proof_pin'])
    assert record['allowed'] == [list(s) for s in allowed]
    assert record['retained_edges'] == list(map(len, maps))
    expected = [subset for size in record['sizes'] for subset in combinations(range(len(maps)), size)]
    assert expected == [tuple(row['runs']) for row in record['decisions']]
    counts = defaultdict(Counter)
    excluded = []
    capped = False
    try:
        for decision in (*record['decisions'], *record['partial']):
            checkpoint(deadline)
            subset = decision['runs']
            proofs = verify_decision(maps, subset, allowed, 83, decision)
            counts[len(subset)][decision['state']] += 1
            counts[len(subset)]['proof_faces'] += proofs
            if decision['state'] == 'excluded':
                excluded.append([r + 1 for r in subset])
    except BudgetReached:
        capped = True
    complete = [size for size in record['sizes'] if counts[size]['open'] + counts[size]['excluded'] ==
                sum(1 for _ in combinations(range(len(maps)), size))]
    least = next((len(subset) for subset in excluded if set(range(1, len(subset) + 1)) <= set(complete)), None)
    save('transport_audit', {'complete_sizes': complete, 'minimum': least, 'excluded': excluded,
                             'counts': counts, 'retained_edges': record['retained_edges'], 'allowed': allowed,
                             'replay_capped': capped, 'cpu_seconds': process_time() - began,
                             'wall_seconds': monotonic() - wall})
    print('minimum', least, 'excluded', excluded, 'sizes', complete, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('qualification', 'search', 'audit'))
    globals()[parser.parse_args().stage]()
