"""Four registered order-four selectors for certified synthetic puzzle pools."""
from collections import Counter
from itertools import combinations

import numpy as np

METHODS = ("mean", "balance", "consensus", "neighbours")
TOP = 20
NEAREST = 4
MAX_CLAUSES = 3
# Origin of grid and step. Retain one interior grid point per distinct cut.
GRID = dict(average=(-3.50, .025), worst=(-5.50, .075), second=(-4.75, .05),
            median=(-3.75, .05), envelope=(-4.00, .05),
            gap=(0, .001), separate=(0, .005), consensus=(-100, 2),
            nearest=(-100, 2), spread=(-170, 5))
ABSOLUTE = {"average", "worst", "second", "median"}
SINGLE = tuple(k for k in GRID if k in ABSOLUTE)


def hamming(text, matrix):
    return np.count_nonzero(matrix != text, axis=1)


def features(texts, average, message_scores):
    """Rank certificates and report answer-free features for each prospective pick."""
    count = len(texts)
    if not count:
        return {}
    weakest = np.sort(message_scores, axis=1)
    ranked = np.argsort(-average, kind="stable")
    top = texts[ranked[:TOP]]
    consensus = np.asarray([Counter(column).most_common(1)[0][0] for column in top.T])
    center_distance = hamming(consensus, top)
    medoid = int(np.argmin(center_distance))
    nearest = min(NEAREST, len(top) - 1)
    pairwise = np.array([hamming(row, top) for row in top])
    neighborhood = np.partition(pairwise, nearest, axis=1)[:, nearest]
    balanced = int(np.argmax(average + .12 * weakest[:, :2].mean(axis=1)))
    supported = int(ranked[np.argmax(average[ranked[:TOP]] - .002 * neighborhood)])
    picks = (int(ranked[0]), balanced, int(ranked[medoid]), supported)
    envelope = message_scores.max(axis=0)
    result = {}
    for name, i in zip(METHODS, picks, strict=True):
        distances = hamming(texts[i], top)
        outside = hamming(texts[i], texts) > 20
        leader_other = ranked[1] if i == ranked[0] and count > 1 else ranked[0]
        result[name] = (i, dict(
            average=float(average[i]), worst=float(weakest[i, 0]), second=float(weakest[i, 1]),
            median=float(weakest[i, 4]), envelope=float(min(message_scores[i] - envelope)),
            gap=float(average[i] - average[leader_other]),
            separate=float(average[i] - average[outside].max()) if np.any(outside) else 0.0,
            consensus=-int(np.count_nonzero(texts[i] != consensus)),
            nearest=-int(np.partition(distances, nearest)[nearest]),
            spread=-int(distances.max()),
        ))
    return result


def accepts(values, count, clauses):
    return any((count == 1) == clause["singleton"]
               and all(values[name] >= value for name, value in clause["minimums"])
               for clause in clauses)


def decide(texts, average, message_scores, config):
    if not len(texts):
        return None
    index, values = features(texts, average, message_scores)[config["method"]]
    return index if accepts(values, len(texts), config["clauses"]) else None


def thresholds(sample, name):
    """Cuts land on the registered grid strictly above a witnessed lower value."""
    origin, step = GRID[name]
    observed = sorted({entry["features"][name] for entry in sample})
    for low, high in zip(observed, observed[1:]):
        middle = (low + high) / 2
        tick = round((middle - origin) / step)
        for i in (tick, tick + 1, tick - 1):
            threshold = round(origin + i * step, 9)
            if low < threshold <= high:
                yield threshold
                break
    yield round(origin + np.floor((observed[0] - origin) / step) * step, 9)


def masks(sample, names):
    cuts = {}
    for name in names:
        cuts[name] = []
        for threshold in set(thresholds(sample, name)):
            passing = sum(1 << i for i, row in enumerate(sample) if row["features"][name] >= threshold)
            if passing:
                cuts[name].append((passing, threshold))
        cuts[name].sort()
    return cuts


def admissible(sample, singleton):
    """Generate one- or two-cut conjunctions accepting none of the wrong views."""
    names = SINGLE if singleton else tuple(GRID)
    cuts = masks(sample, names)
    bad = sum(1 << i for i, row in enumerate(sample) if not row["right"])
    want = sum(1 << i for i, row in enumerate(sample) if row["want"])
    routes = {}
    for name in names:
        if name in ABSOLUTE:
            for mask, threshold in cuts[name]:
                if not mask & bad and mask & want:
                    routes.setdefault(mask & want, ((name, threshold),))
    for a, b in combinations(names, 2):
        if a not in ABSOLUTE and b not in ABSOLUTE:
            continue
        for left, lo in cuts[a]:
            for right, hi in cuts[b]:
                mask = left & right
                if not mask & bad and mask & want:
                    routes.setdefault(mask & want, ((a, lo), (b, hi)))
    rows = []
    for hit, cuts in routes.items():
        labels = {entry["label"] for i, entry in enumerate(sample) if hit & (1 << i)}
        rows.append((labels, dict(singleton=singleton, minimums=[list(cut) for cut in cuts])))
    return rows


def fit(sample):
    """Greedily cover eligible full 7/16 views with at most three registered clauses."""
    routes = []
    for singleton in (True, False):
        subset = [row for row in sample if (row["size"] == 1) == singleton]
        if subset:
            routes.extend(admissible(subset, singleton))
    chosen, covered = [], set()
    lineage = {row["label"]: row["lineage"] for row in sample}
    while len(chosen) < MAX_CLAUSES and routes:
        def cost(route):
            added, clause = route
            uncovered = added - covered
            return (-len(uncovered), -len({lineage[name] for name in uncovered}),
                    len(clause["minimums"]), str(clause))

        hits, clause = min(routes, key=cost)
        if not hits - covered:
            break
        chosen.append(clause)
        covered.update(hits)
    return chosen
