"""Cover projected swap choices with exact-copy contradictions only."""

import argparse
import random
import signal
import time
from collections import Counter, defaultdict
from dataclasses import dataclass

import copies
import trial

FIELD = copies.FIELD
LIMITS = (14, 14, 17)
SMALL = 6
PLANT_SEED = 20261203229
WALL_LIMIT = 1200


@dataclass(frozen=True)
class Projection:
    edges: tuple
    selected: tuple
    remaining_mates: dict
    invariant: tuple
    additional: tuple

    @property
    def equations(self):
        return self.invariant + self.additional


def column_dependencies(edges, mates):
    """Return the nonzero projection columns and a basis for their dependencies."""
    columns = defaultdict(dict)
    for i, (a, b) in enumerate(edges):
        for cell, sign in ((a, -1), (b, 1)):
            mate = mates.get(cell)
            if mate is None:
                continue
            pair = tuple(sorted((cell, mate)))
            vector = columns[pair]
            vector[i] = (vector.get(i, 0) + (sign if cell == pair[0] else -sign)) % FIELD
    basis, dependencies = {}, []
    ordered = tuple(sorted(columns))
    for i, pair in enumerate(ordered):
        vector = copies.residues(columns[pair], FIELD)
        terms = {i: 1}
        copies.reduce_row(vector, 0, terms, basis, FIELD)
        if vector:
            copies.push_basis(basis, vector, 0, terms, FIELD)
        else:
            dependencies.append(terms)
    return ordered, {pair: len(copies.residues(columns[pair], FIELD)) for pair in ordered}, dependencies


def rank_dropping_pairs(columns, incidence, dependencies):
    used = {index for row in dependencies for index in row}
    selected = [pair for i, pair in enumerate(columns) if i not in used]
    return tuple(sorted(selected, key=lambda pair: (-incidence[pair], pair)))


def anchored_pairs(columns, incidence, dependencies, limit):
    signatures = {pair: {j: row[i] for j, row in enumerate(dependencies) if i in row}
                  for i, pair in enumerate(columns)}

    def proportional_key(pair):
        vector = signatures[pair]
        if not vector:
            return ()
        inverse = pow(vector[min(vector)], -1, FIELD)
        return tuple(sorted((i, coefficient * inverse % FIELD) for i, coefficient in vector.items()))

    proportional = {pair: proportional_key(pair) for pair in columns}
    remaining = set(columns)
    class_sizes = Counter(proportional.values())
    selected, basis = [], {}
    while remaining and len(selected) < limit:
        residuals = {}
        for pair in remaining:
            vector = signatures[pair].copy()
            copies.reduce_row(vector, 0, {}, basis, FIELD)
            residuals[pair] = vector
        pair = min(remaining, key=lambda p: (bool(residuals[p]),
                   -class_sizes[proportional[p]] if residuals[p] else 0, -incidence[p], p))
        if residuals[pair]:
            copies.push_basis(basis, residuals[pair], 0, {}, FIELD)
        selected.append(pair)
        remaining.remove(pair)
        class_sizes[proportional[pair]] -= 1
    return tuple(selected)


def projection(edges, mates, selected):
    base = copies.build_system(edges, mates, None, FIELD)
    excluded = {cell for pair in selected for cell in pair}
    remaining = {cell: mate for cell, mate in mates.items() if cell not in excluded}
    candidates = copies.build_system(edges, remaining, None, FIELD)
    added, basis = [], {}
    for equation in candidates:
        signed = dict(equation.observed)
        vector = copies.residues({i: signed.get(a, 0) - signed.get(b, 0)
                                  for i, (a, b) in enumerate(selected)}, FIELD)
        witness = {}
        copies.reduce_row(vector, 0, witness, basis, FIELD)
        if vector:
            copies.push_basis(basis, vector, 0, {}, FIELD)
            added.append(equation)
    assert len(added) == len(candidates) - len(base) <= len(selected)
    remaining_pairs = [(cell, mate) for cell, mate in sorted(remaining.items()) if cell < mate]
    assert copies.check_geometry(edges, candidates, remaining_pairs, FIELD) == len(base) + len(added)
    return Projection(edges, selected, remaining, base, tuple(added))


def swapped_bodies(bodies, selected, selector):
    output = [body.copy() for body in bodies]
    for i, ((body, a), (other, b)) in enumerate(selected):
        assert body == other
        if selector & (1 << i):
            output[body][a], output[body][b] = output[body][b], output[body][a]
    return output


def add_rows(indexed, equations, bodies, basis):
    for i, equation in indexed:
        row = copies.coefficient_row(equation, bodies, True, FIELD)
        witness = {i: 1}
        rhs = copies.reduce_row(row, equation.rhs, witness, basis, FIELD)
        if row:
            copies.push_basis(basis, row, rhs, witness, FIELD)
        elif rhs:
            return {'kind': 'inconsistent', 'terms': copies.compose(witness, equations, FIELD), 'residue': rhs}
    return None


def prepared(shape, bodies):
    equations, basis = shape.equations, {}
    contradiction = add_rows(enumerate(shape.invariant), equations, bodies, basis)
    return equations, basis, contradiction


def check_point(shape, prep, bodies, symbols):
    equations, initial, contradiction = prep
    if contradiction:
        return contradiction
    basis = initial.copy()
    contradiction = add_rows(enumerate(shape.additional, len(shape.invariant)), equations, bodies, basis)
    if contradiction:
        return contradiction
    signatures = {}
    for glyph in symbols:
        row, provenance = {glyph: 1}, {}
        rhs = copies.reduce_row(row, 0, provenance, basis, FIELD)
        signature = tuple(sorted(row.items())), rhs
        prior = signatures.get(signature)
        if prior is not None:
            other, terms = prior
            witness = terms.copy()
            copies.add_scaled(witness, provenance, -1, FIELD)
            return {'kind': 'tie', 'terms': copies.compose(witness, equations, FIELD), 'same_rank': [other, glyph]}
        signatures[signature] = glyph, provenance
    return None


def proof_requirements(proof, shape):
    signed = Counter()
    for i, weight in proof['terms']:
        left, right = shape.edges[i]
        signed[left] -= weight
        signed[right] += weight
    assert all((signed[cell] - signed[mate]) % FIELD == 0 for cell, mate in shape.remaining_mates.items())
    return sum(1 << i for i, (a, b) in enumerate(shape.selected) if (signed[a] - signed[b]) % FIELD)


def bit_columns(count):
    """One bit per pattern, grouped in ascending binary pattern order."""
    if count == 0:
        return []
    size = 1 << count
    masks = []
    for i in range(count):
        span = 1 << i
        if span < 8:
            byte = sum(1 << j for j in range(8) if j & span)
            raw = bytes([byte]) * ((size + 7) // 8)
        else:
            raw = (bytes(span // 8) + bytes([255]) * (span // 8)) * (size // (2 * span))
        masks.append(int.from_bytes(raw, 'little') & ((1 << size) - 1))
    return masks


def check_block_reference(block, shape, raw_bodies):
    """Rebuild each footprint by rank-independent signed sums of logical endpoints."""
    active_cells = {cell for a, b in shape.selected for cell in (a, b)}
    cells = {cell: 0 for cell in active_cells}
    for i, weight in block['certificate']['terms']:
        a, b = shape.edges[i]
        if a in cells:
            cells[a] -= weight
        if b in cells:
            cells[b] += weight
    coefficients = tuple(i for i, pair in enumerate(shape.selected)
                         if sum(((-1) ** j) * cells[cell] for j, cell in enumerate(pair)) % FIELD != 0)
    bits = sum(2 ** i for i in coefficients)
    assert bits == block['mask'] and bits & block['value'] == block['value']
    sample = swapped_bodies(raw_bodies, shape.selected, block['value'])
    copies.verify_certificate(block['certificate'], shape.edges, sample, shape.remaining_mates, None, True, FIELD)


def verify_union(blocks, shape, raw_bodies, rejected, opened):
    length = 1 << len(shape.selected)
    marked = bytearray(length)
    for block in blocks:
        check_block_reference(block, shape, raw_bodies)
        mask, value = block['mask'], block['value']
        unspecified = (length - 1) ^ mask
        subset = unspecified
        while True:
            marked[value | subset] = 1
            if not subset:
                break
            subset = (subset - 1) & unspecified
    verified = int.from_bytes(bytes(sum(marked[i + j] << j for j in range(min(8, length - i)))
                                    for i in range(0, length, 8)), 'little')
    assert verified == rejected and not verified & opened
    return marked.count(1)


def classify(shape, bodies, dense_everywhere=False, progress=None, proofs=None):
    if progress is None:
        progress = {}
    if proofs is None:
        proofs = []
    count = len(shape.selected)
    limit = 1 << count
    remaining = (1 << limit) - 1
    bit_masks = bit_columns(count)
    prep = prepared(shape, bodies)
    symbols = tuple(sorted(set(g for body in bodies for g in body)))
    opened, rejected = 0, 0
    open_count, rejected_count, checked_open = 0, 0, 0
    progress.update({'pairs': shape.selected, 'patterns': limit, 'rejected': 0, 'open': 0,
                     'unchecked': limit, 'union_replayed': False})
    while remaining:
        point = remaining & -remaining
        selector = point.bit_length() - 1
        changed = swapped_bodies(bodies, shape.selected, selector)
        proof = check_point(shape, prep, changed, symbols)
        if not proof:
            if checked_open < 16:
                assert copies.reference_kind(shape.equations, changed, True, FIELD) == 'open'
                checked_open += 1
            opened |= point
            remaining ^= point
            open_count += 1
        else:
            mask = proof_requirements(proof, shape)
            value = selector & mask
            block = {'mask': mask, 'value': value, 'certificate': proof}
            check_block_reference(block, shape, bodies)
            covered = remaining
            for i, bits in enumerate(bit_masks):
                if mask & (1 << i):
                    covered &= bits if value & (1 << i) else ~bits
            assert covered & point
            rejected_count += bin(covered).count('1')
            rejected |= covered
            remaining ^= covered
            proofs.append(block)
        progress.update({'rejected': rejected_count, 'open': open_count,
                         'unchecked': limit - rejected_count - open_count})
    assert verify_union(proofs, shape, bodies, rejected, opened) == rejected_count
    progress['union_replayed'] = True
    progress['proof_blocks'] = len(proofs)
    if dense_everywhere:
        for selector in range(limit):
            changed = swapped_bodies(bodies, shape.selected, selector)
            kind = copies.reference_kind(shape.equations, changed, True, FIELD)
            assert bool(rejected & (1 << selector)) == (kind != 'open')
    return progress


def qualify(geometry, scopes, shapes, small_shapes):
    rng = random.Random(PLANT_SEED)
    lengths = [len(item['body']) for item in geometry]
    pairs = [[(a, b) for a, b, _, _ in item['pairs']] for item in geometry]
    cases = []
    for case in range(8):
        actual = copies.flipped_positions(lengths, pairs, rng)
        origins = [rng.randrange(FIELD) for _ in lengths]
        bodies = copies.true_copy_packet(scopes['pooled'], lengths, actual, origins, FIELD, rng, True)
        for group, shape in shapes.items():
            truth = sum(1 << i for i, ((body, a), (_, b)) in enumerate(shape.selected) if actual[body][a] == b)
            changed = swapped_bodies(bodies, shape.selected, truth)
            assert not check_point(shape, prepared(shape, bodies), changed, range(FIELD))
            assert copies.reference_kind(shape.equations, changed, True, FIELD) == 'open'
            if case < 2:
                classify(small_shapes[group], bodies, dense_everywhere=True)
        cases.append({'plant': case + 1, 'open_true_projections': len(shapes), 'full_small_replay': case < 2})
    return cases


class WallLimitReached(Exception):
    pass


def stop_at_cap(signum, frame):
    raise WallLimitReached()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependency-anchors', action='store_true')
    args = parser.parse_args()
    suffix = '_anchored' if args.dependency_anchors else ''
    started = time.monotonic()
    receipt, proofs = {}, {}
    signal.signal(signal.SIGALRM, stop_at_cap)
    signal.alarm(WALL_LIMIT)
    try:
        eyes = trial.read_eyes()
        geometry = list(eyes.values())
        bodies = [item['body'] for item in geometry]
        mates = copies.partners([[(a, b) for a, b, _, _ in item['pairs']] for item in geometry])
        scopes = copies.get_atlas(bodies)
        columns = {group: column_dependencies(scopes[group], mates) for group in copies.GROUPS}
        individual = {group: rank_dropping_pairs(*values) for group, values in columns.items()}
        selection = ({group: anchored_pairs(*columns[group], size) for group, size in zip(copies.GROUPS, LIMITS)}
                     if args.dependency_anchors else individual)
        shapes = {group: projection(scopes[group], mates, selection[group][:size])
                  for group, size in zip(copies.GROUPS, LIMITS)}
        small_shapes = {group: projection(scopes[group], mates, selection[group][:SMALL]) for group in copies.GROUPS}
        receipt['rank_dropping_pair_counts'] = {group: len(pairs) for group, pairs in individual.items()}
        receipt['independent_equation_gains'] = {group: len(shape.additional) for group, shape in shapes.items()}
        receipt['small_independent_equation_gains'] = {group: len(shape.additional) for group, shape in small_shapes.items()}
        receipt['qualification'] = qualify(geometry, scopes, shapes, small_shapes)
        receipt['matched_small_eye'] = {group: classify(shape, bodies) for group, shape in small_shapes.items()}
        rng = random.Random(copies.NULL_SEED)
        receipt['matched_small_nulls'] = []
        for generated in range(8):
            packet = copies.relabeled(bodies, rng)
            receipt['matched_small_nulls'].append({group: classify(shape, packet, dense_everywhere=generated == 0)
                                                   for group, shape in small_shapes.items()})
        receipt['eye'] = {}
        for group, shape in shapes.items():
            receipt['eye'][group], proofs[group] = {}, []
            classify(shape, bodies, progress=receipt['eye'][group], proofs=proofs[group])
    except WallLimitReached:
        receipt['capped'] = True
    else:
        receipt['capped'] = False
    finally:
        signal.alarm(0)
    bulk = trial.OUT / f'projected_swap_proofs{suffix}.json'
    trial.write_json(bulk, proofs)
    command = 'python3 -B scripts/work/W222/projected_swaps.py'
    if args.dependency_anchors:
        command += ' --dependency-anchors'
    receipt.update({'command': command, 'plant_seed': PLANT_SEED,
                    'proofs': trial.manifest(bulk), 'wall_seconds': round(time.monotonic() - started, 6)})
    trial.write_json(trial.RECEIPTS / f'projected_swaps{suffix}.json', receipt)
    print(f'Projection complete in {len(receipt.get("eye", {}))} scopes; cap: {receipt["capped"]}')


if __name__ == '__main__':
    main()
