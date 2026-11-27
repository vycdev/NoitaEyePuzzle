"""Exhaustive toy schedules and physical checks for the shared move filter."""

from collections import defaultdict
from itertools import combinations, permutations, product
from random import Random

from os1967_filter import Census
from os1967_toys import bare_costs, oracle, physical
from sm1968_portfolio import equalities, ranked


def neighbors(coords, n):
    return {(x + d) % n for x in coords for d in (-1, 1)}


def reference(glyphs, masks, n, width, alphabet):
    """Set-based rendition of the proved relaxation with explicit clockwise sites."""
    history = ()
    observations = {history: defaultdict(set)}
    pinned = {history: {}}
    incoming = {}
    for row, mask in zip(glyphs, masks, strict=True):
        history = ()
        for t, glyph in enumerate(row):
            observations[history][glyph].add(t)
            if mask >> t & 1:
                pinned[history][glyph] = t
                parent = history
                history = (*history, t)
                incoming[history] = (parent, t + 1, glyph)
                observations.setdefault(history, defaultdict(set))
                pinned.setdefault(history, {})
    # Native order is first-seen anchor, then first pin encountered in each body.
    points = list(dict.fromkeys(
        (tuple(u for u in range(t) if mask >> u & 1), glyph, t)
        for row, mask in zip(glyphs, masks, strict=True)
        for t, glyph in enumerate(row) if mask >> t & 1
    ))
    bank = {0} | {(x - t) % n for h, g, x in points for t in observations[h][g]}
    if len(bank) > alphabet or bank & neighbors(bank, n):
        return False
    bad = neighbors(bank, n) | {0}
    inverse = {h: {x: g for g, x in pins.items()} for h, pins in pinned.items()}

    def admissible(h, g, x):
        if x in inverse[h] and inverse[h][x] != g:
            return False
        if g in pinned[h]:
            return x == pinned[h][g]
        return all((x - t) % n not in bad for t in observations[h].get(g, ()))

    required, fixed = set(), set()
    arcs = {}
    ages = set()
    options = set(range(n))
    for h, (parent, origin, g) in incoming.items():
        options = {q for q in options if admissible(h, g, (origin + q) % n)}
        ages.update(t - origin for t in observations[h].get(g, ()))
        changes = set()
        for glyph, arr in observations[h].items():
            previous = observations[parent].get(glyph, ())
            x = pinned[parent].get(glyph)
            y = pinned[h].get(glyph)
            if x is not None and y is not None:
                src, dst = (x - origin) % n, (y - origin) % n
                if (src in arcs and arcs[src] != dst) or (src not in arcs and dst in arcs.values()):
                    return False
                arcs[src] = dst
                if src == dst:
                    fixed.add(src)
                else:
                    required.update((src, dst))
            if set(previous) & neighbors(arr, n):
                changes.add(glyph)
                required.update((clock - origin) % n for clock in (x, y) if clock is not None)
        if len(changes) > width:
            return False
    if required & fixed or ages & neighbors(ages, n):
        return False

    for src, dst in arcs.items():
        for child, (parent, origin, _) in incoming.items():
            x, y = (src + origin) % n, (dst + origin) % n
            for a, b, p, q in ((parent, child, x, y), (child, parent, y, x)):
                if p in inverse[a] and not admissible(b, inverse[a][p], q):
                    return False

    clauses = []
    for h, g, x in points:
        for j in observations:
            if h == j or admissible(j, g, x):
                continue
            common = 0
            for t, u in zip(h, j):
                if t != u:
                    break
                common += 1
            sites = {(x - t - 1) % n for t in (*h[common:], *j[common:])} - fixed
            if not sites:
                return False
            if sites & required:
                continue
            if len(sites) == 1:
                required.update(sites)
            else:
                clauses.append(sites)
    disjoint = set(required)
    used = len(required)
    for sites in sorted(clauses, key=len):
        if disjoint.isdisjoint(sites):
            used += 1
            disjoint.update(sites)
    if used > width or len(fixed) > n - width:
        return False

    source = n - 1
    for q in options:
        if (source in arcs and arcs[source] != q) or (source not in arcs and q in arcs.values()):
            continue
        if q == source:
            if q in required or len(fixed | {q}) > n - width:
                continue
        elif {source, q} & fixed or len(required | {source, q}) > width:
            continue
        readers = bank | {(q - a) % n for a in ages}
        if len(readers) <= alphabet and not readers & neighbors(readers, n):
            return True
    return False


def decks(n, width):
    for sites in combinations(range(n), width):
        for inverse in permutations(sites):
            if all(a != b for a, b in zip(sites, inverse, strict=True)):
                row = list(range(n))
                for dest, src in zip(sites, inverse, strict=True):
                    row[dest] = src
                yield row


def verify(checker, seed, tick):
    rng = Random(seed)
    rows = []
    for i in range(30):
        tick()
        n, k, width = 7 + i % 5, 5 + (i % 3 == 0), 2 + i % 3
        bodies, limit = 2 + (i % 3 == 0), 2 + i % 3
        readers = tuple(rng.choice([a for a in combinations(range(n), n // 2)
                                    if not set(a) & neighbors(a, n)]))
        reset = tuple(rng.sample(range(n), n))
        legal = [m for m in range(1 << k) if oracle([[0] * k], [m], limit, filtered=False)]
        masks = [rng.choice(legal) for _ in range(bodies)]
        plaintext = [[1 if m >> t & 1 else rng.choice([a for a in range(len(readers)) if a != 1])
                      for t in range(k)] for m in masks]
        moves = list(decks(n, width))
        target, _ = physical(plaintext, reset, readers, rng.choice(moves))
        local = checker.panel(target, n, width, len(readers))
        baseline = Census(target, bare_costs(limit), tick)
        original, surviving = set(), set()
        try:
            for schedule in product(legal, repeat=bodies):
                keep = oracle(target, schedule, limit)
                assert keep == baseline.contains(schedule)
                if keep:
                    original.add(schedule)
                    new = not local(schedule)
                    assert new == reference(target, schedule, n, width, len(readers)), (
                        target, schedule, local(schedule), n, width, len(readers))
                    if new:
                        surviving.add(schedule)
            stream = list(ranked(baseline, len(original), tick))
            assert {tuple(schedule) for _, schedule in stream} == original
            assert all(item == baseline.unrank(r) for r, item in enumerate(stream, 1))
            assert tuple(masks) in surviving
        finally:
            baseline.clear()
        # Enumerate the complete support/permutation family for this toy source and reader bank.
        for inverse in moves:
            glyphs, _ = physical(plaintext, reset, readers, inverse)
            assert oracle(glyphs, masks, limit) and checker.panel(glyphs, n, width, len(readers))(masks) == 0
            for (a, t), (b, u) in equalities(glyphs, masks, True):
                assert plaintext[a][t] == plaintext[b][u]
        rows.append(dict(deck=i + 1, cards=n, width=width, alphabet=len(readers),
                         bodies=bodies, depth=k, candidates=len(legal) ** bodies,
                         baseline=len(original), new=len(surviving), physical_moves=len(moves)))
    return rows
