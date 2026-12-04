"""Certify conditional exact-copy obstructions under fixed or free row swaps."""

import random
import re
import signal
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import permutations, product

import replay
import trial

sys.path.insert(0, str(trial.ROOT / 'scripts/work/W170'))
from chart_proofs import add_scaled, reduce_row

FIELD = 83
ATLAS = trial.ROOT / 'notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md'
LAWS = ('body', 'row', 'free')
GROUPS = ('P01–P05', 'P06–P18', 'pooled')
PLANT_SEED = 20261203225
NULL_SEED = 20261203226
NULL_COUNT = 199
WALL_LIMIT = 900


@dataclass(frozen=True)
class Equation:
    terms: tuple
    observed: tuple
    offsets: tuple
    rhs: int


def get_atlas(bodies):
    names = {name: index for index, name in enumerate(trial.SHORT_NAMES)}
    pattern = (r'^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)'
               r' \| (-?\d+) \| (\d+) \| (\d+)/(\d+) \| (\d+) \|')
    windows = {}
    for line in ATLAS.read_text(encoding='utf-8').splitlines():
        match = re.match(pattern, line)
        if match is None:
            continue
        key, a, start, end, b, other, stop, delta, length, distinct, repeats, literal = match.groups()
        a, b = names[a], names[b]
        start, end, other, stop, delta, length, distinct, repeats, literal = map(
            int, (start, end, other, stop, delta, length, distinct, repeats, literal))
        assert other - start == delta and end - start == stop - other == length == distinct + repeats
        left, right = bodies[a][start:end], bodies[b][other:stop]
        assert len(left) == len(right) == length
        assert len(set(left)) == len(set(right)) == len(set(zip(left, right))) == distinct
        assert sum(x == y for x, y in zip(left, right)) == literal
        windows[key] = tuple(((a, start + k), (b, other + k)) for k in range(length))
    assert tuple(windows) == tuple(f'P{i:02}' for i in range(1, 19))
    values = tuple(windows.values())
    for group, members in zip(GROUPS, (values[:5], values[5:], values)):
        windows[group] = tuple(dict.fromkeys(edge for row in members for edge in row))
    return windows


def partners(pairs):
    return {cell: (body, mate) for body, group in enumerate(pairs) for a, b in group
            for cell, mate in (((body, a), b), ((body, b), a))}


def residues(coefficients, field):
    return {column: value % field for column, value in coefficients.items() if value % field}


def push_basis(basis, row, rhs, witness, field):
    pivot = min(row)
    scale = pow(row[pivot], -1, field)
    basis[pivot] = ({column: coefficient * scale % field for column, coefficient in row.items()},
                    rhs * scale % field,
                    {index: coefficient * scale % field for index, coefficient in witness.items()})


def invariant_combinations(edges, mates, field):
    """Find all combinations whose cell coefficients agree within every pair."""
    basis = {}
    for i, (left, right) in enumerate(edges):
        row = Counter()
        for endpoint, sign in ((left, -1), (right, 1)):
            mate = mates.get(endpoint)
            if mate is not None:
                row[min(endpoint, mate)] += sign if endpoint < mate else -sign
        vector = residues(row, field)
        terms = {i: 1}
        reduce_row(vector, 0, terms, basis, field)
        if vector:
            push_basis(basis, vector, 0, terms, field)
        else:
            yield terms


def build_equation(edges, terms, positions, field):
    physical, offsets, rhs = Counter(), Counter(), 0
    for i, weight in terms.items():
        (a, t), (b, u) = edges[i]
        raw_a, raw_b = (t, u) if positions is None else (positions[a][t], positions[b][u])
        physical[a, raw_a] -= weight
        physical[b, raw_b] += weight
        offsets[a] += weight
        offsets[b] -= weight
        rhs += weight * (u - t)
    return Equation(tuple(sorted(terms.items())), tuple(sorted(residues(physical, field).items())),
                    tuple(sorted(residues(offsets, field).items())), rhs % field)


def build_system(edges, mates, positions, field):
    terms = invariant_combinations(edges, mates, field) if positions is None else ({i: 1} for i in range(len(edges)))
    return tuple(build_equation(edges, w, positions, field) for w in terms)


def coefficient_row(equation, bodies, free_origins, field):
    row = Counter()
    for (body, t), weight in equation.observed:
        row[bodies[body][t]] += weight
    if free_origins:
        row.update({field + body: weight for body, weight in equation.offsets})
    return residues(row, field)


def compose(witness, equations, field):
    total = {}
    for i, weight in witness.items():
        add_scaled(total, dict(equations[i].terms), weight, field)
    assert total
    return sorted(total.items())


def certificate(equations, bodies, free_origins, field):
    basis, symbols = {}, set()
    for i, equation in enumerate(equations):
        row = coefficient_row(equation, bodies, free_origins, field)
        symbols.update(glyph for glyph in row if glyph < field)
        witness = {i: 1}
        rhs = reduce_row(row, equation.rhs, witness, basis, field)
        if row:
            push_basis(basis, row, rhs, witness, field)
        elif rhs:
            return {'kind': 'inconsistent', 'terms': compose(witness, equations, field), 'residue': rhs}
    signatures = {}
    for glyph in sorted(symbols):
        row, witness = {glyph: 1}, {}
        rhs = reduce_row(row, 0, witness, basis, field)
        signature = tuple(sorted(row.items())), rhs
        if signature in signatures:
            other, previous = signatures[signature]
            difference = previous.copy()
            add_scaled(difference, witness, -1, field)
            return {'kind': 'tie', 'terms': compose(difference, equations, field), 'same_rank': [other, glyph]}
        signatures[signature] = glyph, witness
    return None


def reduce_dense(rows, columns, field):
    """Independent elimination by searching each column then reducing below it."""
    active, pivot_rows = 0, {}
    for column in columns:
        found = next((i for i in range(active, len(rows)) if rows[i][column]), None)
        if found is None:
            continue
        rows[active], rows[found] = rows[found], rows[active]
        inverse = pow(rows[active][column], -1, field)
        pivot = [entry * inverse % field for entry in rows[active]]
        for i in range(active + 1, len(rows)):
            coefficient = rows[i][column]
            if coefficient:
                rows[i] = [(x - coefficient * y) % field for x, y in zip(rows[i], pivot)]
        pivot_rows[column] = pivot
        active += 1
    return pivot_rows


def check_geometry(edges, free_system, pairs, field):
    columns = {cell: (i, sign) for i, (a, b) in enumerate(pairs) for cell, sign in ((a, 1), (b, -1))}
    matrix = []
    for comparison in edges:
        vector = [0] * len(pairs)
        for cell, sign in zip(comparison, (-1, 1)):
            if cell in columns:
                index, side = columns[cell]
                vector[index] = (vector[index] + sign * side) % field
        matrix.append(vector)
    dimension = len(edges) - len(reduce_dense(matrix, reversed(range(len(pairs))), field))
    assert len(free_system) == dimension
    last = -1
    for equation in free_system:
        i, coefficient = equation.terms[-1]
        assert i > last and coefficient == 1
        last = i
        entries = dict(equation.observed)
        assert all(entries.get(a, 0) == entries.get(b, 0) for a, b in pairs)
    return dimension


def reference_kind(equations, bodies, free_origins, field):
    offset_count = len(bodies) if free_origins else 0
    constant = field + offset_count
    rows = []
    for equation in equations:
        cells = [0] * (constant + 1)
        for (body, t), value in equation.observed:
            g = bodies[body][t]
            cells[g] = (cells[g] + value) % field
        if free_origins:
            for body, value in equation.offsets:
                cells[field + body] = value
        cells[constant] = equation.rhs
        rows.append(cells)
    columns = tuple(reversed(range(constant)))
    pivot_rows = reduce_dense(rows, columns, field)
    if any(row[-1] for row in rows[len(pivot_rows):]):
        return 'inconsistent'
    seen = set()
    for glyph in range(field):
        vector = [0] * (constant + 1)
        vector[glyph] = 1
        for column, prior in pivot_rows.items():
            coefficient = vector[column]
            if coefficient:
                vector = [(x - coefficient * y) % field for x, y in zip(vector, prior)]
        signature = tuple(vector)
        if signature in seen:
            return 'tie'
        seen.add(signature)
    return 'open'


def verify_certificate(proof, edges, bodies, partners_by_cell, locations, free_origins, field):
    signed_cells, signed_origins, clock = Counter(), Counter(), 0
    for i, weight in proof['terms']:
        left, right = edges[i]
        clock += weight * (right[1] - left[1])
        for (body, t), sign in ((left, -1), (right, 1)):
            target = t if locations is None else locations[body][t]
            signed_cells[body, target] += sign * weight
            signed_origins[body] -= sign * weight
    if locations is None:
        assert all((signed_cells[cell] - signed_cells[mate]) % field == 0
                   for cell, mate in partners_by_cell.items())
    assert not free_origins or not residues(signed_origins, field)
    counts = Counter()
    for (body, t), weight in signed_cells.items():
        counts[bodies[body][t]] += weight
    if proof['kind'] == 'inconsistent':
        assert not residues(counts, field) and clock % field == proof['residue'] != 0
    else:
        first, second = proof['same_rank']
        assert first != second and residues(counts, field) == {first: field - 1, second: 1}
        assert clock % field == 0


def evaluate(equations, edges, bodies, mates, locations, free_origins, field, crosscheck):
    proof = certificate(equations, bodies, free_origins, field)
    kind = proof['kind'] if proof else 'open'
    if crosscheck:
        assert reference_kind(equations, bodies, free_origins, field) == kind
    if proof:
        verify_certificate(proof, edges, bodies, mates, locations, free_origins, field)
    return kind, proof


def disjoint_proofs(edges, bodies, mates, free_origins, cell_disjoint):
    current = list(edges)
    proofs = []
    while current:
        equations = build_system(current, mates, None, FIELD)
        _, proof = evaluate(equations, current, bodies, mates, None, free_origins, FIELD, False)
        if proof is None:
            break
        used = {i for i, _ in proof['terms']}
        proof['edges'] = [[list(cell) for cell in current[i]] for i, _ in proof['terms']]
        proofs.append(proof)
        if cell_disjoint:
            cells = {cell for i in used for cell in current[i]}
            cells |= {mates.get(cell, cell) for cell in cells}
            current = [edge for edge in current if cells.isdisjoint(edge)]
        else:
            current = [edge for i, edge in enumerate(current) if i not in used]
    return proofs


def fixed_positions(geometry):
    primary = {law: [replay.destinations(item['pairs'], len(item['body']), law, 'original')
                     for item in geometry] for law in LAWS if law != 'free'}
    reference = {law: [trial.undo_swaps(range(len(item['body'])), item['pairs'], law, 'original')
                       for item in geometry] for law in primary}
    assert primary == reference
    return primary | {'free': None}, reference | {'free': None}


def flipped_positions(lengths, pairs, rng):
    out = []
    for n, body_pairs in zip(lengths, pairs):
        mapping = list(range(n))
        for a, b in body_pairs:
            if rng.randrange(2):
                mapping[a], mapping[b] = b, a
        out.append(mapping)
    return out


def true_copy_packet(edges, lengths, locations, origins, field, rng, no_double):
    chart = list(range(field))
    rng.shuffle(chart)
    parent = {(body, t): (body, t) for body, n in enumerate(lengths) for t in range(n)}

    def root(cell):
        while parent[cell] != cell:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    for a, b in edges:
        parent[root(b)] = root(a)
    components = {cell: root(cell) for cell in parent}
    adjacent = defaultdict(list)
    if no_double:
        for body, positions in enumerate(locations):
            for a, b in zip(positions, positions[1:]):
                left, right = components[body, a], components[body, b]
                delta = (b - a) % field
                if left == right:
                    assert delta != 0
                else:
                    adjacent[left].append((right, delta))
                    adjacent[right].append((left, -delta))
    plain_by_component = {}
    for component in sorted(set(components.values())):
        forbidden = {(plain_by_component[other] + delta) % field
                     for other, delta in adjacent[component] if other in plain_by_component}
        legal = [rank for rank in range(field) if rank not in forbidden]
        assert legal, (component, len(forbidden))
        plain_by_component[component] = rng.choice(legal)
    plaintext = {cell: plain_by_component[component] for cell, component in components.items()}
    assert all(plaintext[a] == plaintext[b] for a, b in edges)
    bodies = []
    for body, positions in enumerate(locations):
        logical = [chart[(plaintext[body, t] + t + origins[body]) % field] for t in range(lengths[body])]
        physical = [logical[t] for t in positions]
        assert not no_double or all(a != b for a, b in zip(physical, physical[1:]))
        bodies.append(physical)
    return bodies


def exact_tiny(bodies, edges, pairs, field, free_origins):
    bit_positions = [(body, a, b) for body, body_pairs in enumerate(pairs) for a, b in body_pairs]
    offsets = [(0, h) for h in range(field)] if free_origins else [(0, 0)]
    for flips in product((False, True), repeat=len(bit_positions)):
        source = [list(range(len(body))) for body in bodies]
        for enabled, (body, a, b) in zip(flips, bit_positions):
            if enabled:
                source[body][a], source[body][b] = b, a
        logical = [[body[t] for t in positions] for body, positions in zip(bodies, source)]
        for chart in permutations(range(field)):
            for h in offsets:
                if all((chart[logical[b][u]] - chart[logical[a][t]] - h[b] + h[a] - u + t) % field == 0
                       for (a, t), (b, u) in edges):
                    return True
    return False


def qualified_tiny(rng):
    receipts = Counter()
    largest_time = 5
    lengths = [largest_time, largest_time]
    pairs = [[(0, 1), (2, 3)], [(0, 1), (2, 3)]]
    mate_map = partners(pairs)
    all_edges = [((0, t), (1, u)) for t in range(largest_time) for u in range(largest_time)]
    for case in range(96):
        field = (3, 5)[(case // 2) % 2]
        edges = tuple(sorted(rng.sample(all_edges, rng.randrange(2, 10))))
        free_origins = case % 8 < 4
        if case % 2 == 0:
            relocations = flipped_positions(lengths, pairs, rng)
            origins = [rng.randrange(field) for _ in lengths] if free_origins else [0] * len(lengths)
            bodies = true_copy_packet(edges, lengths, relocations, origins, field, rng, False)
        else:
            bodies = [rng.choices(range(field), k=largest_time) for _ in lengths]
        equations = build_system(edges, mate_map, None, field)
        kind, _ = evaluate(equations, edges, bodies, mate_map, None, free_origins, field, True)
        exact = exact_tiny(bodies, edges, pairs, field, free_origins)
        assert not exact or kind == 'open'
        assert case % 2 or exact
        receipts['cases'] += 1
        receipts['exact_feasible'] += exact
        receipts['certified_incompatible'] += kind != 'open'
        receipts['infeasible_left_open'] += not exact and kind == 'open'

    bodies = [[0, 1, 0, 1, 2], [0, 1, 0, 1, 2]]
    conflicting = (((0, 0), (1, 0)), ((0, 1), (1, 1)), ((0, 2), (1, 0)), ((0, 3), (1, 1)))
    equations = build_system(conflicting, mate_map, None, 5)
    kind, _ = evaluate(equations, conflicting, bodies, mate_map, None, True, 5, True)
    assert kind == 'inconsistent' and not exact_tiny(bodies, conflicting, pairs, 5, True)
    tied = (((0, 0), (1, 0)), ((0, 1), (1, 1)))
    bodies = [[0, 0], [1, 2]]
    equations = build_system(tied, {}, None, 5)
    kind, _ = evaluate(equations, tied, bodies, {}, None, True, 5, True)
    assert kind == 'tie' and not exact_tiny(bodies, tied, [[], []], 5, True)
    return dict(receipts)


def qualify(geometry, scopes, systems, mate_map, positions):
    rng = random.Random(PLANT_SEED)
    lengths = [len(item['body']) for item in geometry]
    pairs = [[(a, b) for a, b, _, _ in item['pairs']] for item in geometry]
    passes = []
    for index in range(16):
        law = ('body', 'row', 'free', 'free')[index % 4]
        free_origins = index // 4 % 2 == 1
        origins = [rng.randrange(FIELD) for _ in lengths] if free_origins else [0] * len(lengths)
        locations = positions[law] if law != 'free' else flipped_positions(lengths, pairs, rng)
        bodies = true_copy_packet(scopes['pooled'], lengths, locations, origins, FIELD, rng, True)
        for body, details in zip(bodies, geometry):
            rows = replay.scatter([details['frame']] + body, details['stencil'])
            assert [slot.value for slot in replay.reconstruct(rows)][1:] == body
        checks = []
        for group in GROUPS:
            check_laws = ('free',) if law == 'free' else (law, 'free')
            for check_law in check_laws:
                kind, _ = evaluate(systems[group][check_law], scopes[group], bodies, mate_map,
                                   positions[check_law], free_origins, FIELD, True)
                assert kind == 'open'
                checks.append([group, check_law])
        passes.append({'case': index + 1, 'swaps': law, 'free_origins': free_origins, 'checked': checks})
    return {'plants': passes, 'tiny': qualified_tiny(rng), 'hand_cases': ['contradiction', 'tie']}


def relabeled(bodies, rng):
    packet = []
    for body in bodies:
        counts = Counter(body)
        fixed = set(body[:trial.PREFIX])
        bins = defaultdict(list)
        for glyph in sorted(counts):
            if glyph not in fixed:
                bins[counts[glyph]].append(glyph)
        permutation = {}
        for _, glyphs in sorted(bins.items()):
            values = glyphs.copy()
            rng.shuffle(values)
            permutation.update(zip(glyphs, values))
        candidate = [permutation.get(g, g) for g in body]
        assert candidate[:trial.PREFIX] == body[:trial.PREFIX] and Counter(candidate) == counts
        assert all(a != b for a, b in zip(candidate, candidate[1:]))
        assert len(set(zip(body, candidate))) == len(set(body)) == len(set(candidate))
        packet.append(candidate)
    return packet


class WallLimitReached(Exception):
    pass


def stop_at_cap(signum, frame):
    raise WallLimitReached()


def main():
    started = time.monotonic()
    signal.signal(signal.SIGALRM, stop_at_cap)
    signal.alarm(WALL_LIMIT)
    receipt, control_counts, control_changes, packed, scopes = {}, {}, [], {}, {}
    eye_proofs = {}
    try:
        eyes = trial.read_eyes()
        bodies = [item['body'] for item in eyes.values()]
        assert all(g in range(FIELD) for body in bodies for g in body)
        geometry = list(eyes.values())
        pairs = [[(a, b) for a, b, _, _ in item['pairs']] for item in geometry]
        independent_pairs = [((body, a), (body, b)) for body, item in enumerate(geometry)
                             for a, b, _, _ in replay.plan(item['stencil'])[0]]
        mate_map = partners(pairs)
        locations, reference_locations = fixed_positions(geometry)
        scopes = get_atlas(bodies)
        systems = {scope: {law: build_system(edges, mate_map, positions, FIELD)
                           for law, positions in locations.items()} for scope, edges in scopes.items()}
        receipt['geometry'] = {scope: {'comparisons': len(edges), 'invariant_equations': check_geometry(
            edges, systems[scope]['free'], independent_pairs, FIELD)} for scope, edges in scopes.items()}
        receipt['qualification'] = qualify(geometry, scopes, systems, mate_map, locations)
        receipt['eye'] = {}
        for scope, laws in systems.items():
            receipt['eye'][scope] = {}
            for law, equations in laws.items():
                receipt['eye'][scope][law] = {}
                for origin in ('zero', 'free'):
                    kind, proof = evaluate(equations, scopes[scope], bodies, mate_map, reference_locations[law],
                                           origin == 'free', FIELD, True)
                    receipt['eye'][scope][law][origin] = kind
                    if proof:
                        eye_proofs[f'{scope}/{law}/{origin}'] = proof
        for group in GROUPS:
            for origin in ('zero', 'free'):
                for choice in ('edges', 'cells'):
                    key = f'{group}/{origin}/{choice}'
                    packed[key] = disjoint_proofs(scopes[group], bodies, mate_map, origin == 'free', choice == 'cells')
        rng = random.Random(NULL_SEED)
        menu = tuple(product(GROUPS, LAWS, ('zero', 'free')))
        control_counts = {'/'.join(setting): Counter() for setting in menu}
        for _ in range(NULL_COUNT):
            packet = relabeled(bodies, rng)
            kinds = []
            for group, law, origin in menu:
                kind, _ = evaluate(systems[group][law], scopes[group], packet, mate_map, reference_locations[law],
                                   origin == 'free', FIELD, False)
                kinds.append(kind)
            for setting, kind in zip(menu, kinds):
                control_counts['/'.join(setting)][kind] += 1
            control_changes.append(sum(a != b for x, y in zip(bodies, packet) for a, b in zip(x, y)))
    except WallLimitReached:
        receipt['capped'] = True
    else:
        receipt['capped'] = False
    finally:
        signal.alarm(0)
    bulk = trial.OUT / 'copy_witnesses.json'
    trial.write_json(bulk, {'atlas_scopes': scopes, 'initial_certificates': eye_proofs,
                           'disjoint_certificates': packed})
    receipt.update({'command': 'python3 -B scripts/work/W222/copies.py', 'atlas': trial.manifest(ATLAS),
                    'plant_seed': PLANT_SEED, 'control_seed': NULL_SEED, 'control_changes': control_changes,
                    'control_counts': control_counts, 'control_packets': len(control_changes),
                    'disjoint_counts': {key: len(proofs) for key, proofs in packed.items()},
                    'witnesses': trial.manifest(bulk), 'wall_seconds': round(time.monotonic() - started, 6)})
    trial.write_json(trial.RECEIPTS / 'copies.json', receipt)
    print(f'{len(eye_proofs)} Eye incompatibility certificates, {len(control_changes)} nulls, cap: {receipt["capped"]}')


if __name__ == '__main__':
    main()
