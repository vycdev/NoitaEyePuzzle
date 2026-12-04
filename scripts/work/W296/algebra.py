"""Exact collision tests for registered XOR and prime-order translations."""

from collections import Counter, defaultdict, deque
from itertools import combinations
from typing import NamedTuple


class Arrow(NamedTuple):
    row: int
    offset: int
    source: int
    target: int


def set_bits(value):
    while value:
        low = value & -value
        yield low.bit_length() - 1
        value ^= low


def collision_groups(keys):
    grouped = defaultdict(list)
    for glyph, key in enumerate(keys):
        grouped[key].append(glyph)
    return [members for members in grouped.values() if len(members) > 1]


def pair_count(groups):
    return sum(len(group) * (len(group) - 1) // 2 for group in groups)


def xor_rows(arrows, glyph_count, ids):
    """Reduce original equation rows, carrying a bitset of physical incidences."""
    pivots = {}
    for index in ids:
        a = arrows[index]
        value = (1 << a.source) ^ (1 << a.target) ^ (1 << (glyph_count + a.row))
        witness = 1 << index
        while value:
            pivot = value.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = value, witness
                break
            prior, proof = pivots[pivot]
            value ^= prior
            witness ^= proof

    residues = []
    reductions = []
    order = sorted(pivots, reverse=True)
    for glyph in range(glyph_count):
        form, trace = 1 << glyph, 0
        for pivot in order:
            if form & (1 << pivot):
                row, proof = pivots[pivot]
                form ^= row
                trace ^= proof
        residues.append(form)
        reductions.append(trace)

    groups = collision_groups(residues)
    witnesses = []
    for group in groups:
        anchor, *others = group
        witnesses.append([reductions[anchor] ^ reductions[g] for g in others])
    return len(pivots), groups, witnesses


def xor_columns(arrows, glyph_count, row_count, ids):
    """Derive a kernel basis by reducing the columns of the incidence matrix."""
    columns = [0] * (glyph_count + row_count)
    for local_index, index in enumerate(ids):
        a = arrows[index]
        bit = 1 << local_index
        for column in (a.source, a.target, glyph_count + a.row):
            columns[column] ^= bit

    basis = {}
    null = []
    for variable, col in reversed(list(enumerate(columns))):
        relation = 1 << variable
        for position, (earlier, expression) in sorted(basis.items()):
            if col & (1 << position):
                col ^= earlier
                relation ^= expression
        if not col:
            null.append(relation)
        else:
            basis[(col & -col).bit_length() - 1] = col, relation

    signatures = [0] * glyph_count
    for bit, relation in enumerate(null):
        for variable in set_bits(relation):
            if variable < glyph_count:
                signatures[variable] |= 1 << bit
    return len(basis), collision_groups(signatures)


def cancel_witness(arrows, retained, incidence_ids, pair):
    """Replay physical incidences as literal integer endpoint and row counts."""
    assert incidence_ids and len(incidence_ids) == len(set(incidence_ids))
    assert set(incidence_ids) <= retained
    glyphs = Counter()
    masks = Counter()
    for index in incidence_ids:
        row, _, left, right = arrows[index]
        glyphs.update((left, right))
        masks[row] += 1
    odd_glyphs = {g for g, count in glyphs.items() if count % 2}
    assert odd_glyphs == set(pair)
    assert all(count % 2 == 0 for count in masks.values())
    return odd_glyphs


def verify_xor(arrows, physical_arrows, glyph_count, row_count, ids, physical_ids=None,
               factorized_replay=False):
    if physical_ids is None:
        physical_ids = ids
    rank, groups, witnesses = xor_rows(arrows, glyph_count, ids)
    assert (rank, groups) == xor_columns(physical_arrows, glyph_count, row_count, physical_ids)
    retained = set(ids)
    verified = 0
    for group, traces in zip(groups, witnesses):
        if factorized_replay:
            # First cancel literal incidence coefficients on each anchor witness.
            # Cancellation is linear on symmetric differences of these supports.
            parities = [set()]
            for glyph, trace in zip(group[1:], traces):
                parities.append(cancel_witness(
                    physical_arrows, retained, list(set_bits(trace)), (group[0], glyph)
                ))
        for (i, a), (j, b) in combinations(enumerate(group), 2):
            if factorized_replay:
                assert parities[i] ^ parities[j] == {a, b}
            else:
                left = traces[i - 1] if i else 0
                right = traces[j - 1]
                cancel_witness(physical_arrows, retained, list(set_bits(left ^ right)), (a, b))
            verified += 1
    assert verified == pair_count(groups)
    return rank, groups, witnesses


def z83_direct(arrows, glyph_count, ids):
    """Eliminate the original sparse prime-field equations."""
    prime = 83
    pivots = {}

    def subtract(row, pivot):
        factor = row[pivot]
        for col, value in pivots[pivot].items():
            row[col] = (row.get(col, 0) - factor * value) % prime
            if row[col] == 0:
                del row[col]

    for index in ids:
        a = arrows[index]
        equation = {glyph_count + a.row: prime - 1}
        if a.source != a.target:
            equation[a.source] = prime - 1
            equation[a.target] = 1
        while equation:
            pivot = max(equation)
            if pivot in pivots:
                subtract(equation, pivot)
            else:
                inverse = pow(equation[pivot], -1, prime)
                pivots[pivot] = {col: value * inverse % prime for col, value in equation.items()}
                break

    order = sorted(pivots, reverse=True)
    residues = []
    for glyph in range(glyph_count):
        form = {glyph: 1}
        for pivot in order:
            if pivot in form:
                subtract(form, pivot)
        residues.append(tuple(sorted(form.items())))
    return len(pivots), collision_groups(residues)


def z83_graph(arrows, glyph_count, row_count, ids):
    """Substitute forest potentials and eliminate only mask equations from chords."""
    prime = 83
    adjacent = [[] for _ in range(glyph_count)]
    for index in ids:
        m, _, u, v = arrows[index]
        adjacent[u].append((v, m, 1))
        adjacent[v].append((u, m, -1))

    root = [None] * glyph_count
    potentials = [None] * glyph_count
    components = 0
    for glyph in range(glyph_count):
        if root[glyph] is not None:
            continue
        components += 1
        root[glyph] = glyph
        potentials[glyph] = [0] * row_count
        queue = deque([glyph])
        while queue:
            u = queue.popleft()
            for v, m, sign in adjacent[u]:
                if root[v] is None:
                    root[v] = glyph
                    potentials[v] = potentials[u].copy()
                    potentials[v][m] += sign
                    queue.append(v)

    pivots = [None] * row_count
    for index in reversed(ids):
        m, _, u, v = arrows[index]
        chord = [(b - a) % prime for a, b in zip(potentials[u], potentials[v])]
        chord[m] = (chord[m] - 1) % prime
        for i, vector in enumerate(pivots):
            if not chord[i]:
                continue
            if vector is None:
                inverse = pow(chord[i], -1, prime)
                pivots[i] = [value * inverse % prime for value in chord]
                break
            chord = [(a - chord[i] * b) % prime for a, b in zip(chord, vector)]

    for weight in potentials:
        for i, vector in enumerate(pivots):
            if vector is not None and weight[i] % prime:
                factor = weight[i]
                weight[:] = [(a - factor * b) % prime for a, b in zip(weight, vector)]
    keys = [(r, tuple(w % prime for w in weights)) for r, weights in zip(root, potentials)]
    rank = glyph_count - components + sum(v is not None for v in pivots)
    return rank, collision_groups(keys)


def verify_z83(arrows, physical_arrows, glyph_count, row_count, ids, physical_ids=None):
    if physical_ids is None:
        physical_ids = ids
    result = z83_graph(arrows, glyph_count, row_count, ids)
    assert result == z83_direct(physical_arrows, glyph_count, physical_ids)
    return result
