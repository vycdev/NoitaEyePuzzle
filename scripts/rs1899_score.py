"""Letter-free fork contrasts and partial-map persistence for Noita."""

from collections import Counter, defaultdict
from itertools import accumulate, combinations
from math import exp, log
from statistics import mean

SCORES = ("clock contrast", "triple contrast", "practice likelihood ratio")
BAND_ENDS = (8, 24, 60)
MATCHED = "row-relabel"


class Exposures:
    """Bind the fixed coordinate comparisons once for all panel glyph relabels."""

    def __init__(self, lengths, pairs, windows, released):
        starts = list(accumulate(lengths, initial=0))
        omitted = {starts[i] + p for i, p in released}
        self.pairs = [[] for _ in range(len(BAND_ENDS) + 1)]
        self.triples = []
        for i, j, fork in pairs:
            for p in range(fork + 1, min(lengths[i], lengths[j]) - 1):
                left, right = starts[i] + p, starts[j] + p
                if omitted.isdisjoint((left, left + 1, right, right + 1)):
                    band = sum(p - fork > boundary for boundary in BAND_ENDS)
                    self.pairs[band].append((left, right))

        depths = {(i, j): fork for i, j, fork in pairs}
        for bodies in combinations(range(len(lengths)), 3):
            fork = max(depths[pair] for pair in combinations(bodies, 2))
            for p in range(fork + 1, min(lengths[i] for i in bodies) - 1):
                a, b, c = (starts[i] + p for i in bodies)
                if omitted.isdisjoint((a, a + 1, b, b + 1, c, c + 1)):
                    self.triples.append((a, b, c))

        groups = defaultdict(list)
        for w in windows:
            groups[w["i"], w["j"], w["t"] - w["s"]].append(set(range(w["s"], w["s"] + w["n"])))
        self.bridge = set()
        for (i, j, delta), spans in groups.items():
            for first, second in combinations(spans, 2):
                for p in first - second:
                    for q in second - first:
                        a, b = starts[i] + min(p, q), starts[i] + max(p, q)
                        c, d = a - starts[i] + starts[j] + delta, b - starts[i] + starts[j] + delta
                        if omitted.isdisjoint((a, b, c, d)):
                            self.bridge.add((a, b, c, d))

    def counts(self, rows):
        glyphs = [g for row in rows for g in row]
        bands = [[sum(2 * (glyphs[a] == glyphs[b]) - (glyphs[a + 1] == glyphs[b])
                      - (glyphs[a] == glyphs[b + 1]) for a, b in pairs), len(pairs)]
                 for pairs in self.pairs]
        triples = sum(3 * (glyphs[a] == glyphs[b] == glyphs[c])
                      - (glyphs[a + 1] == glyphs[b] == glyphs[c])
                      - (glyphs[a] == glyphs[b + 1] == glyphs[c])
                      - (glyphs[a] == glyphs[b] == glyphs[c + 1])
                      for a, b, c in self.triples)
        both = either = 0
        for a, b, c, d in self.bridge:
            left, right = glyphs[a] == glyphs[b], glyphs[c] == glyphs[d]
            both += left and right
            either += left or right
        return bands, [triples, len(self.triples)], [both, either]


def rate(count, default=0.0):
    numerator, denominator = count
    return numerator / denominator if denominator else default


def features(counts):
    bands, triples, bridge = counts
    return [*(rate(b) for b in bands), rate(triples), rate(bridge, 0.5)]


def fit(by_arm):
    centroids = {arm: [mean(column) for column in zip(*samples, strict=True)]
                 for arm, samples in by_arm.items()}
    degrees = sum(len(samples) - 1 for samples in by_arm.values())
    width = len(next(iter(centroids.values())))
    variance = [sum((row[k] - centroids[arm][k]) ** 2 for arm, samples in by_arm.items()
                    for row in samples) / degrees or 1.0 for k in range(width)]
    return dict(centroids=centroids, variance=variance)


def score(name, counts, model=None):
    bands, triples, _ = counts
    if name == SCORES[0]:
        return rate([sum(n for n, _ in bands), sum(d for _, d in bands)])
    if name == SCORES[1]:
        return rate(triples)
    assert name == SCORES[2] and model
    x = features(counts)
    terms = {arm: -0.5 * sum((a - b) ** 2 / v for a, b, v in zip(x, center, model["variance"], strict=True))
             for arm, center in model["centroids"].items()}
    shared = [v for arm, v in terms.items() if arm.startswith("R")]
    best = max(shared)
    return best + log(mean(exp(v - best) for v in shared)) - max(
        v for arm, v in terms.items() if not arm.startswith("R"))


def brute_counts(rows, pairs, windows, released):
    """Enumerate all exposed comparisons by position on small practice decks."""
    bands = [[0, 0] for _ in range(4)]
    triples = [0, 0]
    bridge = [0, 0]
    all_depths = {(a, b): f for a, b, f in pairs}
    for group_n in (2, 3):
        for bodies in combinations(range(len(rows)), group_n):
            for p in range(min(len(rows[i]) for i in bodies) - 1):
                ages = [p - all_depths[i, j] for i, j in combinations(bodies, 2)]
                if min(ages) < 1 or any((i, p + step) in released for i in bodies for step in (0, 1)):
                    continue
                if group_n == 2:
                    age, = ages
                    k = next(k for k, stop in enumerate((8, 24, 60, float("inf"))) if age <= stop)
                    target = bands[k]
                else:
                    target = triples
                target[1] += 1
                for advancing in (None, *bodies):
                    labels = {rows[i][p + (advancing == i)] for i in bodies}
                    if len(labels) == 1:
                        target[0] += group_n if advancing is None else -1
    for i, j in combinations(range(len(rows)), 2):
        for a, b in combinations(range(len(rows[i])), 2):
            for delta in {w["t"] - w["s"] for w in windows if (w["i"], w["j"]) == (i, j)}:
                c, d = a + delta, b + delta
                if any((r, p) in released for r, p in ((i, a), (i, b), (j, c), (j, d))):
                    continue
                seen = Counter()
                for w in windows:
                    if (w["i"], w["j"], w["t"] - w["s"]) == (i, j, delta):
                        span = range(w["s"], w["s"] + w["n"])
                        seen[a in span, b in span] += 1
                if seen[True, False] and seen[False, True]:
                    equalities = [rows[i][a] == rows[i][b], rows[j][c] == rows[j][d]]
                    bridge[0] += all(equalities)
                    bridge[1] += any(equalities)
    return bands, triples, bridge


def toys():
    from itertools import permutations
    from math import isclose

    from fm1577_common import decrypt, encrypt
    from fs1883_geometry import forks

    totals = {}
    model = dict(centroids={"R4": [0.1] * 6, "R6": [0.2] * 6, "W4": [0.0] * 6,
                            "row-relabel": [-0.1] * 6}, variance=[1.0] * 6)
    windows = [dict(i=0, j=1, s=1, t=2, n=4), dict(i=0, j=1, s=3, t=4, n=5),
               dict(i=0, j=1, s=5, t=6, n=4)]
    lengths = (12, 12, 12)
    plain = [[0, 1, 0, 2, 1, 0, 2, 2, 0, 1, 2, 0],
             [1, 1, 0, 2, 1, 0, 2, 1, 0, 2, 1, 0],
             [2, 1, 0, 2, 0, 0, 2, 1, 2, 2, 1, 0]]
    for cards in range(6, 11):
        reset = list(range(cards))
        totals[cards] = 0
        sites = (0, 2, 4)
        for active in permutations(range(5)):
            moves = [reset, reset, [*active, *range(5, cards)]]
            rows = encrypt(plain, reset, moves, sites)
            assert decrypt(rows, reset, moves, sites) == plain
            pairs = forks(rows)
            for release in (set(), {(0, 2), (2, 8)}):
                oracle = brute_counts(rows, pairs, windows, release)
                exposure = Exposures(lengths, pairs, windows, release)
                exact = exposure.counts(rows)
                assert oracle == exact
                assert score(SCORES[0], exact) == rate([sum(x[0] for x in oracle[0]),
                                                       sum(x[1] for x in oracle[0])])
                assert score(SCORES[1], exact) == rate(oracle[1])
                densities = {a: exp(-sum((x - y) ** 2 for x, y in zip(features(oracle), c, strict=True)) / 2)
                             for a, c in model["centroids"].items()}
                direct = log((densities["R4"] + densities["R6"]) / 2
                             / max(densities["W4"], densities["row-relabel"]))
                assert isclose(direct, score(SCORES[2], exact, model), abs_tol=1e-14)
                shifted = [[(g + i) % cards for g in row] for i, row in enumerate(rows)]
                assert exposure.counts(shifted)[2] == exact[2]
                totals[cards] += 1
    return totals
