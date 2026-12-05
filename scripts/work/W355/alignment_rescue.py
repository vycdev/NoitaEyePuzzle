#!/usr/bin/env python3
"""W355 Follow-up 1: complete equality-pattern counts with movable slots."""

import random
import sys
import time
from collections import Counter
from itertools import permutations, product

from replay_qin import literals, physical_cells
from screen_qin import CHART_GLYPHS, GLYPHS, JSON, SHORT_NAMES, ensure_no_doubles, form_tokens, save

sys.path.insert(0, str(JSON.parents[2] / 'scripts'))
from tier1_numeric_isomorphs import pattern_and_order

SEED = 2026120535503
CASES = tuple(product(('syllable', 'letter'), ('GAO', 'WEI'), permutations(range(3))))


def pattern(cells):
    return pattern_and_order(cells)[0]


def bounds(starts, row_pair):
    if row_pair == 0:
        return 1, starts[0]
    return starts[0], starts[1]


def candidates(body, span, form):
    lo, hi = span
    signature = pattern(form)
    results = []
    for position in range(lo, hi - len(form) + 1):
        window = body[position:position + len(form)]
        if pattern(window) == signature:
            results.append((position - lo, window))
    return results


def pair_masks(left, right, left_form, right_form):
    """For each left window, mark all right windows satisfying cross-form identities."""
    repeated = []
    different = []
    for i, token in enumerate(left_form):
        for j, other in enumerate(right_form):
            (repeated if token == other else different).append((i, j))
    masks = []
    for _, first in left:
        mask = 0
        for index, (_, second) in enumerate(right):
            if all(first[i] == second[j] for i, j in repeated) and all(
                first[i] != second[j] for i, j in different
            ):
                mask |= 1 << index
        masks.append(mask)
    return masks


def triples(forms, windows, goal=None):
    left, middle, right = windows
    ab = pair_masks(left, middle, forms[0], forms[1])
    ac = pair_masks(left, right, forms[0], forms[2])
    bc = pair_masks(middle, right, forms[1], forms[2])
    counts = [sum(bin(mask).count('1') for mask in edges) for edges in (ab, ac, bc)]
    right_index = {offset: index for index, (offset, _) in enumerate(right)}
    total = 0
    sync = []
    goal_present = False
    for a, (first, _) in enumerate(left):
        remaining = ab[a]
        while remaining:
            edge = remaining & -remaining
            b = edge.bit_length() - 1
            remaining ^= edge
            compatible = ac[a] & bc[b]
            total += bin(compatible).count('1')
            second = middle[b][0]
            if first == second and first in right_index and compatible & (1 << right_index[first]):
                sync.append(first)
            if goal is not None and (first, second) == goal[:2] and goal[2] in right_index:
                goal_present = bool(compatible & (1 << right_index[goal[2]]))
    return dict(local=list(map(len, windows)), pair=counts, tuples=total, sync=sync,
                injected_present=goal_present if goal is not None else None)


def direct_count(bodies, starts, unit, down, order, row_pair, goal=None):
    """Replay with flattened pair relations, directly enumerating feasible offset tuples."""
    texts = literals(unit, down)
    forms = [texts[rank] for rank in order]
    orbit = []
    for body, native, form in zip(bodies, starts, forms):
        if row_pair:
            lower, upper = native[:2]
        else:
            lower, upper = 1, native[0]
        indices = tuple((i, j) for i in range(len(form)) for j in range(i))
        options = []
        for at in range(lower, upper + 1 - len(form)):
            piece = body[at:at + len(form)]
            if all((piece[i] == piece[j]) == (form[i] == form[j]) for i, j in indices):
                options.append((at - lower, piece))
        orbit.append(options)

    # Compare one complete equality signature per tuple, without a pair-mask join.
    source = tuple(token for form in forms for token in form)
    required = pattern(source)
    length = len(source)
    total, synchronized, found = 0, [], False
    for (a, x), (b, y), (c, z) in product(*orbit):
        combined = x + y + z
        assert len(combined) == length
        if pattern(combined) != required:
            continue
        total += 1
        if a == b == c:
            synchronized.append(a)
        if (a, b, c) == goal:
            found = True
    return total, synchronized, found


def prepare(bodies, starts, forms, row_pair):
    return [[candidates(body, bounds(native, row_pair), form) for form in forms]
            for body, native in zip(bodies, starts)]


def census(bodies, starts):
    records = []
    for unit, down in product(('syllable', 'letter'), ('GAO', 'WEI')):
        forms = form_tokens(unit, down)
        for pair in (0, 1):
            cache = prepare(bodies, starts, forms, pair)
            for order in permutations(range(3)):
                ordered_forms = tuple(forms[rank] for rank in order)
                groups = []
                for first in (0, 3, 6):
                    windows = [cache[first + slot][rank] for slot, rank in enumerate(order)]
                    row = triples(ordered_forms, windows)
                    counted, sync, _ = direct_count(bodies[first:first + 3], starts[first:first + 3],
                                                    unit, down, order, pair)
                    assert (counted, sync) == (row['tuples'], row['sync'])
                    groups.append(row)
                common = sorted(set(groups[0]['sync']).intersection(*(group['sync'] for group in groups[1:])))
                counts = [sum(offset in row['sync'] for row in groups)
                          for offset in sorted({o for group in groups for o in group['sync']})]
                records.append(dict(unit=unit, down=down, order=order, row_pair=pair, groups=groups,
                                    shared_sync_offsets=common, top_same_offset=max(counts, default=0),
                                    independent_sync=sum(bool(row['sync']) for row in groups),
                                    independent_drift=sum(bool(row['tuples']) for row in groups)))
    return records


def generate_plant(lengths, starts, forms, row_pair, offsets, rng, independent=True):
    symbols = sorted({token for form in forms for token in form})
    charts = [dict(zip(symbols, rng.sample(CHART_GLYPHS, len(symbols))))
              for _ in range(3 if independent else 1)]
    packet = []
    for index, (length, native, offset) in enumerate(zip(lengths, starts, offsets)):
        form = forms[index % 3]
        position = bounds(native, row_pair)[0] + offset
        chart = charts[index // 3] if independent else charts[0]
        enciphered = [chart[token] for token in form]
        body = [66] + [None] * (length - 1)
        body[position:position + len(form)] = enciphered
        for current in range(1, len(body)):
            if body[current] is None:
                neighbors = body[current - 1:current] + body[current + 1:current + 2]
                body[current] = rng.choice([glyph for glyph in GLYPHS if glyph not in neighbors])
        assert len(body) == length and body[0] == 66 and ensure_no_doubles(body)
        packet.append(tuple(body))
    return tuple(packet)


def controls(lengths, starts):
    rng = random.Random(SEED)
    results = []
    for index, (unit, down, order) in enumerate(CASES):
        row_pair = index % 2
        variant = index % 3
        canonical = form_tokens(unit, down)
        forms = tuple(canonical[rank] for rank in order)
        common_limit = min(upper - lower - len(forms[i % 3]) + 1
                           for i, native in enumerate(starts)
                           for lower, upper in (bounds(native, row_pair),))
        offsets = rng.sample(range(common_limit), 3 ** variant)
        actual_offsets = tuple(offsets[i // (3 ** (2 - variant))] for i in range(9))
        packet = generate_plant(lengths, starts, forms, row_pair, actual_offsets, rng)
        local_checks = []
        for first in range(0, 9, 3):
            trace = actual_offsets[first:first + 3]
            subseq = packet[first:first + 3]
            seams = starts[first:first + 3]
            windows = [candidates(body, bounds(native, row_pair), form)
                       for body, native, form in zip(subseq, seams, forms)]
            row = triples(forms, windows, trace)
            counted, sync, found = direct_count(subseq, seams, unit, down, order, row_pair, trace)
            assert (counted, sync, found) == (row['tuples'], row['sync'], True)
            assert row['injected_present']
            local_checks.append(row)
        results.append(dict(unit=unit, down=down, order=order, row_pair=row_pair,
                            variant='ABC'[variant], offsets=actual_offsets, groups=local_checks))
    return results


def main():
    began = time.monotonic()
    native = physical_cells(JSON.read_bytes())
    bodies = tuple(tuple(cell[3] for cell in stream[1:]) for stream, _ in native)
    starts = tuple(starts for _, starts in native)
    positive = controls(tuple(map(len, bodies)), starts)
    assert len(positive) == 24 and Counter(row['variant'] for row in positive) == {'A': 8, 'B': 8, 'C': 8}
    eye = census(bodies, starts)
    assert len(eye) == 48
    summary = []
    for unit, down in product(('syllable', 'letter'), ('GAO', 'WEI')):
        rows = [row for row in eye if row['unit'] == unit and row['down'] == down]
        maxima = [max(row[key] for row in rows) for key in ('top_same_offset', 'independent_sync', 'independent_drift')]
        totals = [sum(row[key] == 3 for row in rows) for key in ('top_same_offset', 'independent_sync', 'independent_drift')]
        summary.append(dict(unit=unit, down=down, maxima=maxima, full_configurations=totals,
                            tuples=sum(group['tuples'] for row in rows for group in row['groups']),
                            zeros_missing_unary=sum(not all(group['local']) for row in rows for group in row['groups'])))
    save('alignment.json', dict(seconds=time.monotonic() - began, seed=SEED, panel_names=SHORT_NAMES,
                               controls=positive, eye=eye, summary=summary))
    print(*summary, sep='\n')


if __name__ == '__main__':
    main()
