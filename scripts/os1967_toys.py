"""Independent exhaustive opening schedules and physical small-deck checks."""

from collections import defaultdict
from itertools import combinations, product
from random import Random

from os1967_filter import BASE, Census, forced_equalities, statistics


def bare_costs(limit):
    return [(0, None)] + [(1, 3)] * (limit - 1) + [(None, 0)]


def oracle(glyphs, masks, limit, *, filtered=True):
    """Brute check complete schedules by collecting observations before comparisons."""
    k = len(glyphs[0])
    prefixes = {}
    anchors = defaultdict(list)
    for i, body in enumerate(glyphs):
        history = ()
        age = 0
        for t in range(k):
            space = bool(masks[i] & (1 << t))
            if space and age == 0 or not space and age == limit:
                return False
            prefix = tuple(body[:t + 1])
            if prefixes.setdefault(prefix, space) != space:
                return False
            anchors[history].append((t, body[t], space))
            if space:
                history = (*history, t)
                age = 0
            else:
                age += 1
    if not filtered:
        return True
    for observations in anchors.values():
        for (t, g, space), (u, h, other) in combinations(observations, 2):
            if t == u and ((g == h and space != other) or (space and other and g != h)):
                return False
            if g == h and (abs(t - u) == 1 or (t != u and space and other)):
                return False
    return True


def physical(rows, reset, readers, move):
    n = len(reset)
    glyphs, states = [], []
    for row in rows:
        deck = reset
        glyphs.append([])
        states.append([])
        for rank in row:
            states[-1].append(deck)
            glyphs[-1].append(deck[readers[rank]])
            deck = deck[1:] + deck[:1]
            if rank == 1:
                deck = tuple(deck[i] for i in move)
    return glyphs, states


def verify_pair(rows, glyphs, states, move):
    n = len(move)
    affected = {i for i, old in enumerate(move) if old != i}
    inverse = {old: new for new, old in enumerate(move)}
    for a, b in combinations(range(len(rows)), 2):
        support = set()
        exact = True
        mismatches = 0
        for t, (x, y) in enumerate(zip(rows[a], rows[b], strict=True)):
            actual = {i for i in range(n) if states[a][t][i] != states[b][t][i]}
            assert actual <= support and len(actual) <= len(affected) * mismatches
            if exact:
                assert actual == support
            if mismatches == 0:
                assert (glyphs[a][t] == glyphs[b][t]) == (x == y)
            shifted = {(i - 1) % n for i in support}
            if x != y:
                support = shifted | affected
                exact = not shifted
                mismatches += 1
            elif x == 1:
                support = {inverse[i] for i in shifted}
            else:
                support = shifted
        for t in range(len(rows[a])):
            if glyphs[a][:t + 1] == glyphs[b][:t + 1]:
                assert rows[a][:t + 1] == rows[b][:t + 1]


def toy_checks(seed, tick):
    rng = Random(seed)
    results = []
    for index in range(36):
        tick()
        n = 6 + index % 2
        k = 4 + index % 2
        limit = 2 + index % 2
        width = 2 + index % 2
        bodies = 2 + (index % 3 == 0)
        reset = tuple(rng.sample(range(n), n))
        start = rng.randrange(n)
        readers = (start, (start + rng.randrange(2, n - 1)) % n)
        sites = rng.sample(range(n), width)
        move = list(range(n))
        for dst, src in zip(sites, sites[1:] + sites[:1], strict=True):
            move[dst] = src
        schedules = list(product(range(1 << k), repeat=bodies))
        legal_rows = [m for m in range(1 << k)
                      if oracle([[0] * k], [m], limit, filtered=False)]
        physical_checks = 0
        for masks in product(legal_rows, repeat=bodies):
            rows = [[(m >> t) & 1 for t in range(k)] for m in masks]
            glyphs, states = physical(rows, reset, readers, move)
            verify_pair(rows, glyphs, states, move)
            assert oracle(glyphs, masks, limit)
            for a, b in forced_equalities(glyphs, masks):
                assert rows[a[0]][a[1]] == rows[b[0]][b[1]]
            physical_checks += 1

        planted = tuple(rng.choice(legal_rows) for _ in range(bodies))
        rows = [[(m >> t) & 1 for t in range(k)] for m in planted]
        glyphs, _ = physical(rows, reset, readers, move)
        if index % 2:
            i, t = rng.randrange(bodies), rng.randrange(k)
            glyphs[i][t] = rng.randrange(n)
        filtered = Census(glyphs, bare_costs(limit), tick)
        baseline = Census(glyphs, bare_costs(limit), tick, filtered=False)
        expected = {m for m in schedules if oracle(glyphs, m, limit)}
        base = {m for m in schedules if oracle(glyphs, m, limit, filtered=False)}
        counts = filtered.coefficients(filtered.roots)
        ranks = [filtered.unrank(i) for i in range(1, sum(counts) + 1)]
        assert {tuple(m) for _, m in ranks} == expected
        assert len(ranks) == len(expected) and sum(baseline.coefficients(baseline.roots)) == len(base)
        assert [score for score, _ in ranks] == sorted(filtered.score(m) for m in expected)
        assert all(filtered.rank(m) == i for i, (_, m) in enumerate(ranks, 1))
        stats = statistics(filtered, baseline)
        mass = sum(BASE ** score for score, _ in ranks)
        base_mass = sum(BASE ** baseline.score(m) for m in base)
        assert stats['prior_mass_kept'] == float(mass / base_mass)
        for percent in (50, 90):
            reached = None
            running = 0
            for i, (score, _) in enumerate(ranks, 1):
                running += BASE ** score
                if running * 100 >= percent * mass:
                    reached = i
                    break
            assert stats['guesses'][str(percent)] == reached
        results.append(dict(index=index, cards=n, glyph_schedules=len(schedules),
                            physical_sheets=physical_checks, survivors=len(expected), baseline=len(base)))
        filtered.clear()
        baseline.clear()
    return results
