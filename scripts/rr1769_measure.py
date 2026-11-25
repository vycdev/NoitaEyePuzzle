"""Count cross-message, unequal-clock returns on a reset-prefix tree."""

from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from math import lgamma, log

from fm1577_common import encrypt

N = 83
SITES = tuple(range(0, 79, 3))
IDENTITY = list(range(N))
WINDOWS = (6, 9, 12, 18, 24, 36)


def rotation():
    """Probe every reader and phase with reset labels equal to reset sites."""
    grid = list(zip(*encrypt([[letter] * N for letter in range(len(SITES))],
                             IDENTITY, [IDENTITY] * len(SITES), SITES), strict=True))
    starts_after = grid[0] != SITES
    advance = (grid[1][0] - grid[0][0]) % N
    assert not starts_after and advance in (1, N - 1)
    step = advance if advance == 1 else -1
    assert grid == [tuple((site + step * t) % N for site in SITES) for t in range(N)]
    return grid, step


def geometry(pairs, maximum):
    """Each row of nodes contains one representative and its membership mask."""
    common = {(i, j): depth for i, j, depth in pairs}
    levels = []
    for t in range(maximum):
        groups = opening_groups(common, t)
        levels.append(tuple((members[0], sum(1 << j for j in members))
                            for members in groups.values()))
    return levels


def opening_groups(common, t):
    groups = defaultdict(list)
    for message in range(9):
        parent = next((i for i in range(message) if common[i, message] > t), message)
        groups[parent].append(message)
    return groups


def occurrences(cipher, nodes):
    by_glyph = defaultdict(list)
    for t, level in enumerate(nodes):
        for i, membership in level:
            by_glyph[cipher[i][t]].append((t, membership))
    return by_glyph


def measure(by_glyph, windows):
    """Return [same-residue pairs, all eligible same-glyph pairs] for each T."""
    pairs, agreements = [0] * max(windows), [0] * max(windows)
    for hits in by_glyph.values():
        for (t, a), (u, b) in combinations(hits, 2):
            if t != u and not a & b:
                pairs[u] += 1
                agreements[u] += (u - t) % 3 == 0
    return [[sum(agreements[:T]), sum(pairs[:T])] for T in windows]


def independent(cipher, windows):
    """Rebuild the actual prefix trie and enumerate its node pairs."""
    by_prefix = defaultdict(set)
    for i, body in enumerate(cipher):
        for t in range(max(windows)):
            by_prefix[tuple(body[:t + 1])].add(i)
    groups = defaultdict(list)
    for prefix, members in by_prefix.items():
        groups[prefix[-1]].append((len(prefix) - 1, members))
    rows = [(t, u) for items in groups.values() for (t, a), (u, b) in combinations(items, 2)
            if t != u and a.isdisjoint(b)]
    return [[sum(max(t, u) < T and t % 3 == u % 3 for t, u in rows),
             sum(max(t, u) < T for t, u in rows)] for T in windows]


def value(row):
    agreeing, pairs = row
    return Fraction(agreeing, pairs) if pairs else Fraction(-1)


def pure_checks(by_glyph, reset, text, grid, advance):
    """Audit exact wrapped phase and distinguish wraps from actual violations."""
    inverse = {g: site for site, g in enumerate(reset)}
    checks, wraps, expected_wrap_disagreements = 0, 0, [0] * len(WINDOWS)
    for glyph, hits in by_glyph.items():
        expected = inverse[glyph]
        wrapped = []
        for t, mask in hits:
            clocks = [text[i][t] for i in range(len(text)) if mask & (1 << i)]
            assert len(set(clocks)) == 1
            letter = clocks[0]
            assert grid[t % N][letter] == expected
            wrap_count, site = divmod(SITES[letter] + advance * t, N)
            assert site == expected and site % 3 == (advance * t - wrap_count * N) % 3
            checks += 1
            wraps += wrap_count != 0
            wrapped.append((t, mask, wrap_count))
        for (t, a, w), (u, b, z) in combinations(wrapped, 2):
            if t != u and not a & b:
                predicts_disagreement = (w - z) * N % 3 != 0
                assert predicts_disagreement == ((u - t) % 3 != 0)
                for j, T in enumerate(WINDOWS):
                    expected_wrap_disagreements[j] += u < T and predicts_disagreement
    return checks, wraps, expected_wrap_disagreements


def hints(by_glyph, T, grid):
    """Vote with the residues physically compatible with each unperturbed read."""
    residues = [set(site % 3 for site in level) for level in grid]
    rows = []
    for glyph, hits in sorted(by_glyph.items()):
        times = [t for t, _ in hits if t < T]
        votes = [sum(r in residues[t] for t in times) for r in range(3)]
        best = max(votes)
        if best and votes.count(best) == 1:
            chosen = votes.index(best)
            distinct = len({t for t in times if chosen in residues[t]})
            if distinct >= 2:
                rows.append(dict(glyph=glyph, residue=chosen, support=best,
                                 supporting_clocks=distinct, conflicts=len(times) - best,
                                 emissions=len(times), compatible_votes=votes))
    return rows


def naming_bits(rows):
    """Conditional savings if every proposed class assignment were true."""
    capacities = [len(range(r, N, 3)) for r in range(3)]
    counts = [sum(row['residue'] == r for row in rows) for r in range(3)]
    if any(k > n for k, n in zip(counts, capacities, strict=True)):
        return None
    remaining = lgamma(N - len(rows) + 1)
    remaining += sum(lgamma(n + 1) - lgamma(n - k + 1)
                     for n, k in zip(capacities, counts, strict=True))
    return (lgamma(N + 1) - remaining) / log(2)
