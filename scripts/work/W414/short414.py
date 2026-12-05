"""Short signed-run certificate inventory and incremental erasure cover."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random
from time import monotonic, process_time

from run414 import (MaskedModel, ProofTrace, SEED, erase, independent_inventory, load, paired_plant, physical_replay,
                    reconstruct, save)
from column_transport import Column, bind, bitmap, bits
from commute_linear import BudgetReached, checkpoint
from follow414 import union_mask
from hitting_cover import ExhaustedBudget, HittingCover, trim_cover, verify_cover
from projected import parity, projection
from robust414 import (ErasureSpace, SupportAudit, open_cover, packed_reason, save_cover, signature_from_moves,
                       unpacked_reason)


SIGNS = (1, -1)
EXPLAIN = ((0, 8), (1, 9), (5, 9))


def signed_add(left, right, scale):
    total = left.copy()
    for key, coef in right.items():
        value = total.get(key, 0) + scale * coef
        if value:
            total[key] = value
        else:
            total.pop(key, None)
    return total


def row(edge, sign):
    return signed_add({edge.target: 1}, {edge.source: 1}, -sign)


def differences(run, cols, sign):
    for a, b in combinations(cols, 2):
        vector = signed_add(row(a, sign), row(b, sign), -1)
        if vector:
            yield bitmap(vector), vector, ((run, a.id, 1), (run, b.id, -1))


def collision(vector, prime):
    active = [(glyph, coef) for glyph, coef in sorted(vector.items()) if coef % prime]
    if len(active) != 2 or (active[0][1] + active[1][1]) % prime:
        return None
    return [active[0][0], active[1][0]], active[0][1]


def physical_columns(maps, shape, masked):
    """Keep physical copies, with the original source-to-target orientation."""
    for columns, coords in zip(shape[2], shape[3]):
        assert all(shape[1][c] == pair for c, pair in zip(columns, coords))
    return tuple(tuple(edge for edge in run if all(cell not in masked for cell in shape[1][edge.id])) for run in maps)


def support_for(terms, run_signs, positions, indices, prime):
    coefficients = Counter()
    for r, c, k in terms:
        a, b = positions[c]
        coefficients[indices[a]] -= run_signs[r] * k
        coefficients[indices[b]] += k
    return bitmap(cell for cell, coef in coefficients.items() if coef % prime)


def transport_pool(maps, positions, indices, prime, deadline, signs_by_run=None):
    options = [(r, s) for r in range(len(maps)) for s in (SIGNS if signs_by_run is None else (signs_by_run[r],))]
    bank = {(r, s): tuple(differences(r, maps[r], s)) for r, s in options}
    counts = Counter()
    catalog = defaultdict(dict)
    integer_options = defaultdict(list)

    def retain(key, terms, found):
        if found is None:
            return
        glyphs, scale = found
        support = support_for(terms, dict(key), positions, indices, prime)
        assert support
        record = {'polarity': key, 'pair': glyphs, 'factor': scale, 'terms': terms}
        previous = catalog[key].get(support)
        order = lambda p: (abs(p['factor']) != 1, tuple(sorted(c for _, c, _ in p['terms'])), p['pair'], p['terms'])
        if previous is None or order(record) < order(previous):
            catalog[key][support] = record
        if (len(key) == 2 and abs(scale) == 1 and tuple(r for r, _ in key) in EXPLAIN
                and key[-1][1] == 1):
            integer_options[key].append((support, record))
        counts['raw_collisions'] += 1

    for option in options:
        for _, vector, terms in bank[option]:
            counts['single_differences'] += 1
            retain((option,), terms, collision(vector, prime))
    for a, b in combinations(options, 2):
        if a[0] == b[0]:
            continue
        checkpoint(deadline)
        counts['two_run_sums'] += 2 * len(bank[a]) * len(bank[b])
        for a_mask, a_row, a_terms in bank[a]:
            for b_mask, b_row, b_terms in bank[b]:
                # Terms in the symmetric difference cannot cancel for either sign.
                only = a_mask ^ b_mask
                rest = only & (only - 1)
                if rest & (rest - 1):
                    continue
                for scale in SIGNS:
                    found = collision(signed_add(a_row, b_row, scale), prime)
                    if found:
                        terms = (*a_terms, *((r, c, scale * k) for r, c, k in b_terms))
                        retain((a, b), terms, found)
    counts['distinct_supports'] = sum(map(len, catalog.values()))
    return catalog, counts, integer_options


def prefix_forms(model, shape):
    basis, forms = projection(model)
    per_occurrence = {later: form for (_, later), form in zip(model.clauses, forms)}
    index = {(step.panel, step.time): k for k, step in enumerate(model.steps)}
    out = []
    for p, t, q, u, size in shape[0]:
        sequence = []
        for k in range(size):
            a, b = index[p, t + k + 1], index[q, u + k + 1]
            assert model.steps[a].action == model.steps[b].action
            sequence.append(per_occurrence.get(a, 0) ^ per_occurrence.get(b, 0))
        assert len(set(sequence)) == 1
        out.append(sequence[0])
    return basis, out


class RunAudit:
    def __init__(self, words, rows, prime, shape, basis, base):
        self.trace = ProofTrace(words, rows, prime)
        self.prime, self.base, self.shape = prime, base, shape
        self.index = {cell: i for i, cell in enumerate(self.trace.current)}
        self.run_masks = []
        self.columns = [dict(zip(cols, pairs)) for cols, pairs in zip(shape[2], shape[3])]
        span = {frozenset(): frozenset()}
        for j, tie in enumerate(basis):
            prefix = self.trace.parity_sets[tie]
            added = {row ^ prefix: coefficients | {j} for row, coefficients in span.items()}
            assert span.keys().isdisjoint(added)
            span.update(added)
        assert all(m in span for m in self.trace.parity_sets)
        for p, t, q, u, size in shape[0]:
            assert words[p][t:t + size] == words[q][u:u + size]
            masks = [self.trace.prefix[p, t + k + 1] ^ self.trace.prefix[q, u + k + 1] for k in range(size)]
            assert len(set(masks)) == 1
            self.run_masks.append(span[masks[0]])

    def check(self, proof, signature=None, integral=False):
        orientation = dict(proof['polarity'])
        assert len(orientation) == len(proof['polarity']) in (1, 2)
        assert set(orientation.values()) <= {1, -1}
        if signature is not None:
            bits_on = {j for j in range(signature.bit_length()) if signature >> j & 1}
            assert all(sign == (-1) ** (len(self.run_masks[r] & bits_on) % 2) for r, sign in orientation.items())
        raw, offsets = Counter(), Counter()
        used = set()
        for run, c, coef in proof['terms']:
            assert (run, c) not in used and abs(coef) == 1
            used.add((run, c))
            first, second = self.columns[run][c]
            assert first not in self.base and second not in self.base
            raw[first] -= coef * orientation[run]
            raw[second] += coef
            offsets[run] -= coef
        assert set(offsets) == set(orientation) and not any(offsets.values())
        values = Counter()
        for cell, coef in raw.items():
            values[self.trace.current[cell][1]] += coef
        a, b = proof['pair']
        factor = proof['factor']
        assert a != b and factor % self.prime
        if integral:
            assert abs(factor) == 1
            assert {g: c for g, c in values.items() if c} == {a: factor, b: -factor}
        else:
            assert {g: c % self.prime for g, c in values.items() if c % self.prime} == {
                a: factor % self.prime, b: -factor % self.prime}
        support = bitmap(self.index[cell] for cell, coef in raw.items() if coef % self.prime)
        assert support
        return support


def involution_conflicts(columns):
    for a, b in combinations(columns, 2):
        edges = {(a.source, a.target), (b.source, b.target), (a.target, a.source), (b.target, b.source)}
        if len({x for x, _ in edges}) < len(edges):
            yield a.id, b.id


def explanation(integer_options, maps, shape, indices):
    record = []
    for first, last in EXPLAIN:
        obstruct = tuple(involution_conflicts(maps[last]))
        best, choice = None, None
        tested = 0
        for mask_a, positive in integer_options[((first, 1), (last, 1))]:
            for mask_b, negative in integer_options[((first, -1), (last, 1))]:
                for pair in obstruct:
                    tested += 1
                    # Measure all physical premise coordinates of this explanation.
                    columns = tuple(sorted(set(pair) | {c for proof in (positive, negative)
                                                        for _, c, _ in proof['terms']}))
                    support = bitmap(indices[cell] for c in columns for cell in shape[1][c])
                    key = len(tuple(bits(support))), columns, positive['terms'], negative['terms']
                    if best is None or key < best:
                        best = key
                        choice = {'runs': [first, last], 'reflection_columns': pair,
                                  'proofs': [positive, negative], 'physical_columns': columns,
                                  'retained_coordinates': key[0],
                                  'noncancelling_coordinates': len(tuple(bits(mask_a | mask_b)))}
        assert choice is not None
        choice['combinations'] = tested
        record.append(choice)
    return record


def verify_explanation(auditor, explanation):
    first, last = explanation['runs']
    columns = explanation['reflection_columns']
    assert len(set(columns)) == 2
    raw_edges = []
    for c in columns:
        p, q = auditor.columns[last][c]
        assert {p, q}.isdisjoint(auditor.base)
        raw_edges.append((auditor.trace.current[p][1], auditor.trace.current[q][1]))
    edges = set(raw_edges) | {(b, a) for a, b in raw_edges}
    assert len({a for a, _ in edges}) < len(edges)
    covered = set()
    used = set(columns)
    meaningful = 0
    for proof in explanation['proofs']:
        oriented = dict(proof['polarity'])
        assert set(oriented) == {first, last} and oriented[last] == 1
        covered.add(oriented[first])
        meaningful |= auditor.check(proof, integral=True)
        used.update(c for _, c, _ in proof['terms'])
    assert covered == {1, -1}
    assert sorted(used) == explanation['physical_columns']
    assert len(set().union(*(set(auditor.shape[1][c]) for c in used))) == explanation['retained_coordinates']
    assert len(tuple(bits(meaningful))) == explanation['noncancelling_coordinates']


def qualification():
    began, wall = process_time(), monotonic()
    counts = Counter()
    wrap = (Column(0, 4, 0), Column(1, 0, 1), Column(2, 0, 1))
    assert [row(e, 1) for e in wrap] == [{0: 1, 4: -1}, {1: 1, 0: -1}, {1: 1, 0: -1}]
    for _, coeffs, _ in differences(0, wrap, 1):
        assert not sum(c * g for g, c in coeffs.items()) % 5
    counts['wrap_and_duplicate_cases'] += 2
    reflected = (Column(0, 0, 0), Column(1, 2, 2))
    _, coeffs, _ = next(differences(0, reflected, -1))
    assert collision(coeffs, 5) == ([0, 2], 2)
    assert not list(involution_conflicts(reflected))
    counts['two_fixed_case'] += 1
    shared = (Column(2, 0, 0), Column(3, 0, 1))
    _, other, _ = next(differences(1, shared, 1))
    assert collision(signed_add(coeffs, other, -1), 5) is None
    assert list(involution_conflicts(shared)) == [(2, 3)]
    assert support_for(((0, 0, 1), (0, 1, -1), (1, 2, 1), (1, 3, -1)), {0: 1, 1: 1},
                       (((0, 1), (1, 1)), ((0, 2), (1, 2)), ((1, 1), (2, 1)), ((1, 2), (2, 2))),
                       {(i, j): i * 2 + j - 1 for i in range(3) for j in (1, 2)}, 5) == bitmap((0, 1, 4, 5))
    counts['cross_run_overlap_case'] += 1
    primary, shape = reconstruct()
    union = union_mask(shape)
    rng = Random(SEED)
    for _ in range(64):
        packet = paired_plant(primary.words, primary.actions, rng)
        if packet is None:
            continue
        legal, _, planted = packet
        model = MaskedModel(primary.words, legal, 83)
        basis, forms = prefix_forms(model, shape)
        auditor = RunAudit(primary.words, legal, 83, shape, basis, union)
        signature = signature_from_moves(auditor.trace, basis, planted['moves'])
        signs = [(-1) ** parity(form & signature) for form in forms]
        maps = physical_columns(bind(shape, legal), shape, union)
        catalog, inventory, _ = transport_pool(maps, shape[1], auditor.index, 83, began + 60, signs)
        assert not catalog
        counts['legal_zero'] += 1
        counts['legal_two_run_sums'] += inventory['two_run_sums']
        if counts['legal_zero'] == 8:
            break
    assert counts['legal_zero'] == 8
    save('short_controls', {**counts, 'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print(dict(counts), flush=True)


def cover_query(space, signature, known, active, budget, deadline, proposals=256, cover_seconds=3, chart_seconds=5):
    for attempt in range(proposals):
        if process_time() >= deadline:
            return {'status': 'UNKNOWN', 'reason': 'overall CPU cap', 'attempts': attempt}
        cover = HittingCover(known[signature], min(deadline, process_time() + cover_seconds))
        try:
            mask, root = cover.solve(budget)
        except ExhaustedBudget:
            return {'status': 'UNKNOWN', 'reason': 'cover CPU cap', 'attempts': attempt}
        if mask is None:
            root, nodes = trim_cover(cover.nodes, root)
            return {'status': 'UNSAT', 'root': root, 'nodes': nodes,
                    'proofs': [known[signature][s] for s in cover.supports], 'attempts': attempt}
        assert len(tuple(bits(mask))) <= budget
        proof = space.derive(signature, mask, attempt % 2 == 1)
        if proof is not None:
            support, reason = proof
            assert support not in known[signature] and not support & mask
            share(space, active, known, signature, support, reason)
            continue
        witness = space.try_witness(signature, mask, min(deadline, process_time() + chart_seconds))
        result = {'mask': list(bits(mask)), 'attempts': attempt + 1}
        if witness is not None:
            return {'status': 'SAT', 'witness': witness, **result}
        return {'status': 'UNKNOWN', 'reason': 'collision-free face without witness', **result}
    return {'status': 'UNKNOWN', 'reason': 'candidate cap', 'attempts': proposals}


def share(space, active, known, signature, support, reason):
    terms = [space.forms[tie] for tie, _ in reason['terms']]
    packed = {'kind': 'tie', **packed_reason(reason)}
    for other in active:
        if not any(parity((signature ^ other) & term) for term in terms):
            known[other].setdefault(support, packed)


def search():
    began, wall = process_time(), monotonic()
    deadline = began + 1770
    prior = load('robust_audit')
    assert load('short_controls')['legal_zero'] == 8 and prior['lower'] == 4
    primary, shape = reconstruct()
    base = union_mask(shape)
    space = ErasureSpace(primary.words, primary.rows, 83, base)
    basis, run_forms = prefix_forms(MaskedModel(primary.words, primary.rows, 83), shape)
    assert basis == space.basis
    audit = SupportAudit(primary.words, primary.rows, 83, basis, base)
    active = tuple(range(1 << len(basis)))
    known = {sig: {} for sig in active}
    previous = open_cover(load('robust_search')['last_complete_cover'])
    for key, result in previous['faces'].items():
        for data in result['reasons']:
            reason = unpacked_reason(data)
            signature = int(key)
            share(space, active, known, signature, audit.check(signature, reason), reason)
    existing_counts = [len(known[sig]) for sig in active]
    maps = physical_columns(bind(shape, primary.rows), shape, base)
    catalog, pool, integer_options = transport_pool(maps, shape[1], audit.index, 83, deadline)
    examples = explanation(integer_options, maps, shape, audit.index)
    for signs, items in catalog.items():
        for sig in active:
            if all((-1) ** parity(run_forms[r] & sig) == sign for r, sign in signs):
                for support, proof in items.items():
                    assert not support & space.erased
                    known[sig].setdefault(support, {'kind': 'run', **proof})
    save('short_inventory', {'pool': pool, 'prior_support_range': [min(existing_counts), max(existing_counts)],
                             'augmented_support_range': [min(map(len, known.values())), max(map(len, known.values()))],
                             'explanations': examples, 'cpu_seconds': process_time() - began})
    pin, last, rounds = None, None, []
    for budget in range(prior['lower'], 9):
        faces = {}
        for sig in active:
            answer = cover_query(space, sig, known, active, budget, deadline)
            faces[sig] = answer
            if answer['status'] == 'SAT':
                break
        counts = Counter(f['status'] for f in faces.values())
        summary = {'budget': budget, 'counts': counts, 'attempts': sum(f['attempts'] for f in faces.values()),
                   'unresolved': {sig: f['reason'] for sig, f in faces.items() if f['status'] == 'UNKNOWN'},
                   'cpu_seconds': process_time() - began}
        rounds.append(summary)
        print(summary, flush=True)
        payload = {'budget': budget, 'basis': basis, 'faces': faces}
        if counts['UNSAT'] == len(active):
            pin = save_cover('short_cover', payload)
        else:
            last = save_cover('short_frontier', payload)
        save('short_search', {'complete_cover': pin, 'frontier': last, 'rounds': rounds,
                              'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
        if counts['UNSAT'] != len(active):
            break


def audit():
    began, wall = process_time(), monotonic()
    deadline = began + 180
    csv, shape, _ = independent_inventory()
    base = union_mask(shape)
    search = load('short_search')
    checks = {}
    lower, upper = load('robust_audit')['lower'], None
    for kind in ('complete_cover', 'frontier'):
        pin = search[kind]
        if pin is None:
            continue
        record = open_cover(pin)
        basis = record['basis']
        original = SupportAudit(csv.words, csv.rows, 83, basis, base)
        signed = RunAudit(csv.words, csv.rows, 83, shape, basis, base)
        if not checks:
            for proof in load('short_inventory')['explanations']:
                verify_explanation(signed, proof)
        stats = Counter()
        visited = set()
        for key, face in record['faces'].items():
            checkpoint(deadline)
            signature = int(key)
            assert 0 <= signature < 1 << len(basis) and signature not in visited
            visited.add(signature)
            disposition = face['status']
            stats[disposition] += 1
            if disposition == 'UNKNOWN':
                continue
            if disposition == 'SAT':
                cells = list(signed.index)
                more = {cells[x] for x in face['mask']}
                assert more.isdisjoint(base) and len(more) <= record['budget']
                moves = {int(a): move for a, move in face['witness']['moves'].items()}
                assert signature_from_moves(signed.trace, basis, moves) == signature
                replay = physical_replay(csv.words, erase(csv.rows, base | more), 83, face['witness'])
                upper = {'extra': len(more), 'coordinates': sorted(more), 'replay': replay}
                continue
            assert disposition == 'UNSAT'
            supports = []
            for proof in face['proofs']:
                if proof['kind'] == 'tie':
                    s = original.check(signature, unpacked_reason(proof))
                else:
                    assert proof['kind'] == 'run'
                    s = signed.check(proof, signature)
                stats[f'{proof["kind"]}_supports'] += 1
                supports.append(list(bits(s)))
            stats['cover_nodes'] += verify_cover(supports, face['nodes'], face['root'], record['budget'])
        if kind == 'complete_cover':
            assert stats['UNSAT'] == 1 << len(basis)
            lower = record['budget'] + 1
        checks[kind] = {'budget': record['budget'], **stats}
    save('short_audit', {'lower': lower, 'upper': upper, 'coverage': checks, 'integer_explanations': 3,
                         'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print('extra erasures', lower, upper, checks, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('qualification', 'search', 'audit'))
    globals()[parser.parse_args().stage]()
