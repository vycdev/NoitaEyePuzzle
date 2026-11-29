"""Filter copy-window offsets and place the surviving components by exact S."""

from collections import defaultdict
from itertools import combinations, product
from typing import NamedTuple

from dr2012_model import N
from ws2081_runtime import check


class Observation(NamedTuple):
    a: tuple[int, int]
    b: tuple[int, int]
    windows: frozenset[int]


def observations(windows):
    supports = defaultdict(set)
    for window, (i, s, j, t, width) in enumerate(windows):
        for k in range(width):
            a, b = sorted(((i, s + k), (j, t + k)))
            supports[a, b].add(window)
    return [Observation(a, b, frozenset(w)) for (a, b), w in sorted(supports.items())]


def equation(glyphs, row):
    (i, s), (j, t), _ = row
    a, b, d = glyphs[i][s], glyphs[j][t], (t - s) % N
    if a > b:
        return (b, a, -d % N), (row.b, row.a, row.windows)
    return (a, b, d), row


def independent_cycle(cycle):
    """Exclude closures forced by a walk through aligned clock cells."""
    for choices in product(*cycle):
        changed = sum(previous[1] != current[0]
                      for previous, current in zip(choices[-1:] + choices[:-1], choices, strict=True))
        if changed < 2:
            continue
        if any(len(set(windows)) == len(choices) for windows in product(*(x[2] for x in choices))):
            return True
    return False


def cycle_support(equations):
    votes = {edge: [0, 0, 0] for edge in equations}
    neighbors = defaultdict(list)
    for edge, rows in equations.items():
        a, b, d = edge
        neighbors[a].append((b, d, edge, rows))
        neighbors[b].append((a, -d % N, edge, [(y, x, w) for x, y, w in rows]))
        for first, second in combinations(rows, 2):
            reverse = (second[1], second[0], second[2])
            if independent_cycle(([first], [reverse])):
                votes[edge][0] += 1

    def walk(root, vertices, delta, route):
        for node, d, edge, rows in neighbors[vertices[-1]]:
            if node == root:
                if len(vertices) < 3 or vertices[1] > vertices[-1] or (delta + d) % N:
                    continue
                cycle = [*route, (edge, rows)]
                if independent_cycle([choices for _, choices in cycle]):
                    for member, _ in cycle:
                        votes[member][len(cycle) - 2] += 1
            elif node > root and node not in vertices and len(vertices) < 4:
                walk(root, [*vertices, node], (delta + d) % N, [*route, (edge, rows)])

    for root in sorted(neighbors):
        walk(root, [root], 0, [])
    return votes


def options(component):
    return [sum(1 << ((slot + r) % N) for slot in component.values()) for r in range(N)]


def pack(components, random=None):
    """Find disjoint rotations. Fix the first rotation by cyclic symmetry."""
    masks = [options(group) for group in components]
    if not masks:
        return []
    choices = list(range(N))
    if random is not None:
        random.shuffle(choices)
    remaining = 4096

    def visit(index, used):
        nonlocal remaining
        if index == len(masks):
            return []
        for shift in choices:
            mask = masks[index][shift]
            if mask & used:
                continue
            if remaining <= 0:
                return None
            remaining -= 1
            tail = visit(index + 1, used | mask)
            if tail is not None:
                return [shift, *tail]
        return None

    tail = visit(1, masks[0][0])
    return None if tail is None else [0, *tail]


def filter_windows(glyphs, rows):
    equations = defaultdict(list)
    row_equations = []
    for row in rows:
        edge, orientation = equation(glyphs, row)
        row_equations.append(edge)
        if edge[0] != edge[1]:
            equations[edge].append(orientation)
    votes = cycle_support(equations)

    def rank(edge):
        pair, triangle, square = votes[edge]
        clock = min(max(a[1], b[1]) for a, b, _ in equations[edge])
        return (-(8 * pair + 4 * triangle + square) * 2 ** (-clock / 32), edge)

    groups = {a: {a: 0} for a in range(N)}
    kept = set()
    supported = sorted((edge for edge in equations if any(votes[edge])), key=rank)
    for edge in supported:
        a, b, d = edge
        left, right = groups[a], groups[b]
        shift = (left[a] + d - right[b]) % N
        if left is right:
            if shift == 0:
                kept.add(edge)
            continue
        merged = left | {glyph: (pos + shift) % N for glyph, pos in right.items()}
        if len(set(merged.values())) != len(merged):
            continue
        other = [g for glyph, g in groups.items() if glyph == min(g) and len(g) > 1
                 and g is not left and g is not right]
        proposed = sorted([merged, *other], key=lambda g: (-len(g), min(g)))
        if pack(proposed) is None:
            continue
        for glyph in merged:
            groups[glyph] = merged
        kept.add(edge)
    components = sorted((g for glyph, g in groups.items() if len(g) > 1 and glyph == min(g)),
                        key=lambda g: (-len(g), min(g)))
    for a, b, d in kept:
        assert groups[a] is groups[b] and (groups[b][b] - groups[a][a]) % N == d
    return dict(components=components, kept=[i for i, edge in enumerate(row_equations) if edge in kept],
                equations=len(equations), supported=len(supported), kept_equations=len(kept))


def place(components, score, random):
    constrained = {glyph for group in components for glyph in group}
    rest = sorted(set(range(N)) - constrained)
    masks = [options(group) for group in components]
    fallback = pack(components)
    assert fallback is not None
    best = (float('inf'), None)
    evaluations = 0

    def evaluate(shifts, fill):
        nonlocal evaluations
        deck = [-1] * N
        for group, r in zip(components, shifts, strict=True):
            for glyph, pos in group.items():
                deck[(pos + r) % N] = glyph
        filler = iter(fill)
        deck = [next(filler) if a < 0 else a for a in deck]
        evaluations += 1
        value = score(deck)
        assert value >= 0
        return (value, deck)

    for _ in range(16):
        check()
        shifts = pack(components, random)
        if shifts is None:
            shifts = fallback
        fill = random.sample(rest, len(rest))
        rotations = range(N) if components else range(1)
        value, deck, shift = min((*evaluate([(r + t) % N for r in shifts], fill), t) for t in rotations)
        shifts = [(r + shift) % N for r in shifts]
        for _ in range(2):
            changed = False
            order = random.sample(range(len(components)), len(components))
            for i in order:
                occupied = sum(mask[r] for j, (mask, r) in enumerate(zip(masks, shifts, strict=True)) if j != i)
                for r in range(N):
                    if r == shifts[i] or masks[i][r] & occupied:
                        continue
                    trial = shifts[:]
                    trial[i] = r
                    result = evaluate(trial, fill)
                    if result[0] < value:
                        value, deck = result
                        shifts = trial
                        changed = True
            if not changed:
                break
        if value < best[0]:
            best = (value, deck)
    value, deck = best
    assert sorted(deck) == list(range(N))
    return dict(deck=deck, score=value, score_evaluations=evaluations)
