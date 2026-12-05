"""Certify how many additional observation erasures the union still tolerates."""

import argparse
from base64 import b64decode, b64encode
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, islice, product
import json
from lzma import decompress
from random import Random
from time import monotonic, process_time

from run414 import (MaskedModel, ProofTrace, RESULTS, SEED, direct_trace, erase, independent_inventory, literal_oracle,
                    load, paired_plant, physical_replay, reconstruct, rejected, save)
from column_transport import bitmap, bits
from commute_linear import BudgetReached, Echelon, add_scaled, checkpoint
from dihedral414 import complete_face, linear_face, quotient
from follow414 import union_mask
from hitting_cover import ExhaustedBudget, HittingCover, trim_cover, verify_cover
from projected import parity, projection


MAX_EXTRA = 8
GENERATED = RESULTS.parents[2] / 'generated/work_W414'


def signature_from_moves(trace, basis, moves):
    negative = {a for a, move in moves.items() if move[0] == -1}
    return sum((len(trace.parity_sets[tie] & negative) % 2) << j for j, tie in enumerate(basis))


class ErasureSpace:
    def __init__(self, words, rows, prime, erased):
        self.words, self.rows, self.prime = words, rows, prime
        model = MaskedModel(words, rows, prime)
        self.cards = model.cards
        self.basis, self.forms = projection(model)
        self.cells = [(step.panel, step.time) for step in model.steps]
        self.labels = [step.current for step in model.steps] + [prime]
        self.reset = len(self.cells)
        self.erased = bitmap(i for i, cell in enumerate(self.cells) if cell in erased)
        self.body = (1 << len(self.cells)) - 1

        def occurrence(index):
            return index, (index - 1 if self.cells[index][1] > 1 else self.reset)

        self.ties = [(occurrence(a), occurrence(b)) for a, b in model.clauses]

    def original(self, tie, signature):
        (a, a_before), (b, b_before) = self.ties[tie]
        sign = (-1) ** parity(self.forms[tie] & signature)
        return ((b, 1), (b_before, -1), (a, -sign), (a_before, sign))

    def formal_support(self, terms, signature):
        cells = Counter()
        for tie, weight in terms:
            for cell, coef in self.original(tie, signature):
                cells[cell] += coef * weight
        return bitmap(c for c, coef in cells.items() if c != self.reset and coef % self.prime)

    def derive(self, signature, extra, reverse=False):
        assert not extra & self.erased
        masked = self.erased | extra
        coords = self.labels.copy()
        for i in bits(masked):
            coords[i] = self.prime + 1 + i
        field = Echelon(self.prime)
        order = range(len(self.ties) - 1, -1, -1) if reverse else range(len(self.ties))
        for tie in order:
            encoded = {}
            for cell, coef in self.original(tie, signature):
                add_scaled(encoded, {coords[cell]: 1}, coef, self.prime)
            field.insert(encoded, tie)
        groups = defaultdict(list)
        for card in self.cards:
            form, _ = field.reduce({card: 1})
            groups[tuple(sorted(form.items()))].append(card)
        pairs = (pair for group in groups.values() for pair in combinations(group, 2))
        candidates = []
        for a, b in islice(pairs, 16):
            residual, terms = field.reduce({a: 1, b: self.prime - 1})
            assert not residual
            terms = sorted(terms.items())
            support = self.formal_support(terms, signature)
            assert support and not support & masked
            candidates.append((tuple(bits(support)), (a, b), terms, support))
        if not candidates:
            return None
        _, pair, terms, support = min(candidates, key=lambda x: (len(x[0]), x[0], x[1], x[2]))
        return support, {'pair': pair, 'terms': terms}

    def try_witness(self, signature, extra, deadline):
        mask = {self.cells[i] for i in bits(self.erased | extra)}
        model = MaskedModel(self.words, erase(self.rows, mask), self.prime)
        basis, forms, alternatives = quotient(model)
        assert basis == self.basis and forms == self.forms
        try:
            chart, _, _ = complete_face(model, linear_face(model, alternatives, forms, signature), deadline)
        except BudgetReached:
            return None
        if chart is None:
            return None
        return model.witness(chart, basis, signature)


class SupportAudit:
    def __init__(self, words, rows, prime, basis, base_mask):
        self.prime = prime
        self.trace = ProofTrace(words, erase(rows, base_mask), prime)
        self.index = {cell: i for i, cell in enumerate(self.trace.current)}
        self.forms = self.trace.signatures(basis)
        self.erased = bitmap(self.index[cell] for cell in base_mask)

    def check(self, signature, proof, expected=None, extra=0):
        on = {bit for bit in range(signature.bit_length()) if signature >> bit & 1}
        orientations = [(-1) ** (len(on & bits) % 2) for bits in self.forms]
        self.trace.verify_collision(proof, orientations)
        coefficients = Counter()
        for tie, weight in proof['terms']:
            baseline, comparison = self.trace.ties[tie]
            for (p, t), factor in ((comparison, weight), (baseline, -weight * orientations[tie])):
                coefficients[p, t] += factor
                if t > 1:
                    coefficients[p, t - 1] -= factor
        support = bitmap(self.index[cell] for cell, coef in coefficients.items() if coef % self.prime)
        assert support and not support & (self.erased | extra)
        if expected is not None:
            assert support == expected
        return support


def packed_reason(proof):
    return {'pair': proof['pair'], 'coefficients': b64encode(bytes(n for term in proof['terms'] for n in term)).decode()}


def unpacked_reason(proof):
    packed = b64decode(proof['coefficients'], validate=True)
    assert len(packed) % 2 == 0
    return {'pair': proof['pair'], 'terms': list(zip(packed[::2], packed[1::2]))}


def pack_supports(space, signature, deadline):
    known = {}
    for reverse in (False, True):
        covered = 0
        for _ in range(MAX_EXTRA + 1):
            checkpoint(deadline)
            item = space.derive(signature, covered, reverse)
            if item is None:
                break
            support, reason = item
            known.setdefault(support, reason)
            covered |= support
    return known


def query(space, signature, known, budget, deadline):
    for attempt in range(64):
        if process_time() >= deadline:
            return {'status': 'UNKNOWN', 'reason': 'total CPU deadline', 'attempts': attempt}
        cover = HittingCover(known, min(deadline, process_time() + 1))
        try:
            mask, root = cover.solve(budget)
        except ExhaustedBudget:
            return {'status': 'UNKNOWN', 'reason': 'hitting cover CPU cap', 'attempts': attempt}
        if mask is None:
            root, nodes = trim_cover(cover.nodes, root)
            return {'status': 'UNSAT', 'root': root, 'nodes': nodes,
                    'reasons': [packed_reason(known[support]) for support in cover.supports], 'attempts': attempt}
        assert len(tuple(bits(mask))) <= budget
        item = space.derive(signature, mask, attempt % 2 != 0)
        if item is not None:
            support, reason = item
            assert support not in known and not support & mask
            known[support] = reason
            continue
        witness = space.try_witness(signature, mask, min(deadline, process_time() + 3))
        if witness is not None:
            return {'status': 'SAT', 'mask': list(bits(mask)), 'witness': witness, 'attempts': attempt + 1}
        return {'status': 'UNKNOWN', 'reason': 'collision-free face without witness',
                'mask': list(bits(mask)), 'attempts': attempt + 1}
    return {'status': 'UNKNOWN', 'reason': 'candidate cap', 'attempts': 64}


def save_cover(name, value):
    data = (json.dumps(value, separators=(',', ':'), sort_keys=True, allow_nan=False) + '\n').encode()
    root = RESULTS if len(data) < 950_000 else GENERATED
    output = root / f'{name}.json'
    output.write_bytes(data)
    return {'directory': 'compact' if root == RESULTS else 'generated', 'name': name,
            'sha256': sha256(data).hexdigest(), 'bytes': len(data)}


def open_cover(pin):
    root = RESULTS if pin['directory'] == 'compact' else GENERATED
    source = root / f'{pin["name"]}.json'
    try:
        data = source.read_bytes()
    except FileNotFoundError:
        data = compact_cover(pin)
    assert len(data) == pin['bytes'] and sha256(data).hexdigest() == pin['sha256']
    return json.loads(data)


def compact_cover(pin):
    receipt = load(f'{pin["name"]}_compact')
    assert receipt['source'] == pin and receipt['encoding'] == 'xz-base64'
    return decompress(b64decode(receipt['certificate'], validate=True))


def normalize(rows, erased):
    chart = {}
    return tuple(tuple(None if (p, t) in erased else chart.setdefault(g, len(chart))
                       for t, g in enumerate(row, 1)) for p, row in enumerate(rows))


def qualification():
    began, wall = process_time(), monotonic()
    prime = 5
    words, possible, _ = literal_oracle(prime)
    movement = tuple(product((-1, 1), range(prime)))
    literal = [(dict(enumerate(moves)), [direct_trace(word, prime, pullbacks) for word in words])
               for moves in product(movement, repeat=2)
               for pullbacks in [tuple(tuple((s * x + b) % prime for x in range(prime)) for s, b in moves)]]
    counts = Counter()
    base = {(0, 1)}
    for (i, j), traces in possible.items():
        selected = words[i], words[j]
        constant = tuple((0,) * len(word) for word in selected)
        for rows in sorted(traces | {constant})[:2]:
            counts['tiny_instances'] += 1
            space = ErasureSpace(selected, rows, prime, base)
            audit = SupportAudit(selected, rows, prime, space.basis, base)
            signed_traces = defaultdict(set)
            for moves, all_rows in literal:
                signature = signature_from_moves(audit.trace, space.basis, moves)
                signed_traces[signature].add((all_rows[i], all_rows[j]))
            masks = [0, *(1 << c for c in bits(space.body & ~space.erased))]
            for signature in range(1 << len(space.basis)):
                notes = {}
                legal_masks = {}
                for extra in masks:
                    erased = {space.cells[c] for c in bits(space.erased | extra)}
                    target = normalize(rows, erased)
                    legal_masks[extra] = any(normalize(candidate, erased) == target for candidate in signed_traces[signature])
                    item = space.derive(signature, extra)
                    if item is not None:
                        support, reason = item
                        assert not legal_masks[extra]
                        audit.check(signature, reason, support, extra)
                        notes[support] = reason
                        counts['tiny_collision_checks'] += 1
                        if not counts['corrupt_support_rejected']:
                            damaged = support & (support - 1)
                            assert rejected(lambda: audit.check(signature, reason, damaged))
                            counts['corrupt_support_rejected'] = 1
                    counts['tiny_face_masks'] += 1
                assert all(not legal or all(extra & support for support in notes)
                           for extra, legal in legal_masks.items())
                if notes:
                    for budget in (0, 1):
                        cover = HittingCover(notes, process_time() + 1)
                        mask, root = cover.solve(budget)
                        assert (mask is not None) == any(all(extra & support for support in notes)
                                                         for extra in masks if len(tuple(bits(extra))) <= budget)
                        if root is not None:
                            verify_cover([list(bits(s)) for s in cover.supports], cover.nodes, root, budget)
                        counts['tiny_cover_checks'] += 1
    assert counts['corrupt_support_rejected'] == 1

    primary, shape = reconstruct()
    union = union_mask(shape)
    rng = Random(SEED)
    draw = 0
    while counts['legal_plants'] < 8 and draw < 64:
        draw += 1
        packet = paired_plant(primary.words, primary.actions, rng)
        if packet is None:
            continue
        legal, _, planted = packet
        for base_mask in (set(), union):
            space = ErasureSpace(primary.words, legal, 83, base_mask)
            audit = SupportAudit(primary.words, legal, 83, space.basis, base_mask)
            signature = signature_from_moves(audit.trace, space.basis, planted['moves'])
            first_three = bitmap(islice(bits(space.body & ~space.erased), 3))
            for extra in (0, first_three):
                assert space.derive(signature, extra) is None
                counts['legal_face_checks'] += 1
        counts['legal_plants'] += 1
    assert counts['legal_plants'] == 8
    save('robust_controls', {**counts, 'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print(dict(counts), flush=True)


def search():
    began, wall = process_time(), monotonic()
    deadline = began + 2380
    assert load('robust_controls')['legal_plants'] == 8 and load('union_audit')['status'] == 'UNSAT'
    primary, shape = reconstruct()
    base = union_mask(shape)
    space = ErasureSpace(primary.words, primary.rows, 83, base)
    active = tuple(range(1 << len(space.basis)))
    known = {sig: pack_supports(space, sig, deadline) for sig in active}
    rounds, pin, witness = [], None, None
    for budget in range(MAX_EXTRA + 1):
        outcomes = {}
        for signature in active:
            result = query(space, signature, known[signature], budget, deadline)
            outcomes[signature] = result
            if result['status'] == 'SAT':
                witness = {'budget': budget, 'signature': signature, **result}
                break
        counts = Counter(result['status'] for result in outcomes.values())
        attempts = sum(result['attempts'] for result in outcomes.values())
        bounds = {'budget': budget, 'counts': counts, 'attempts': attempts,
                  'supports': sum(map(len, known.values())), 'cpu_seconds': process_time() - began}
        rounds.append(bounds)
        print(bounds, flush=True)
        if counts['UNSAT'] == len(active):
            pin = save_cover('robust_cover', {'budget': budget, 'basis': space.basis, 'faces': outcomes})
        save('robust_search', {'rounds': rounds, 'last_complete_cover': pin, 'witness': witness,
                               'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
        if counts['UNSAT'] != len(active):
            break


def audit():
    began, wall = process_time(), monotonic()
    deadline = began + 350
    csv, shape, _ = independent_inventory()
    union = union_mask(shape)
    prior = ProofTrace(csv.words, erase(csv.rows, union), 83)
    data = load('robust_search')
    record = open_cover(data['last_complete_cover'])
    support_check = SupportAudit(csv.words, csv.rows, 83, record['basis'], union)
    budget = record['budget']
    assert {int(sig) for sig in record['faces']} == set(range(1 << len(record['basis'])))
    counts = Counter()
    proof_sizes = []
    for key, result in record['faces'].items():
        checkpoint(deadline)
        signature = int(key)
        assert result['status'] == 'UNSAT'
        reasons = [unpacked_reason(proof) for proof in result['reasons']]
        supports = [tuple(bits(support_check.check(signature, reason))) for reason in reasons]
        counts['covers'] += 1
        counts['supports'] += len(supports)
        counts['cells'] += sum(map(len, supports))
        counts['nodes'] += verify_cover(supports, result['nodes'], result['root'], budget)
        proof_sizes.extend(map(len, supports))
    witness = data['witness']
    upper, replay = None, None
    if witness:
        all_cells = list(prior.current)
        extra = {all_cells[c] for c in witness['mask']}
        assert not extra & union and len(extra) <= witness['budget']
        upper = len(extra)
        trace = ProofTrace(csv.words, erase(csv.rows, union | extra), 83)
        moves = {int(a): move for a, move in witness['witness']['moves'].items()}
        assert signature_from_moves(trace, record['basis'], moves) == witness['signature']
        replay = physical_replay(csv.words, erase(csv.rows, union | extra), 83, witness['witness'])
    receipt = {'lower': budget + 1, 'upper': upper, 'replay': replay, 'counts': counts,
               'support_size_range': [min(proof_sizes), max(proof_sizes)],
               'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall}
    save('robust_audit', receipt)
    print({k: v for k, v in receipt.items() if k != 'replay'}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('qualification', 'search', 'audit'))
    globals()[parser.parse_args().stage]()
