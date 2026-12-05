"""Conditioned Type-2 reference distributions for run-length-matched atlas masks."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby, permutations, product
from math import lcm, prod
from random import Random
from time import monotonic

from controls import (CUT, PANELS, EulerReference, ProtectionReplay, bigrams, free_intervals,
                      load_atlas, load_corpus, no_doubles, protected_positions, trail_support)
from run import EYE_DRAWS, OUT, replay_counts, store

SUPPORT_CAP = 512
GEOMETRY_CAP = 200_000
SEED = 3462026120700


def layout_of(length, fixed):
    return tuple((state, sum(1 for _ in run))
                 for state, run in groupby(i in fixed for i in range(CUT, length)))


def rearrangements(layout):
    unique = [sorted(set(permutations(k for state, k in layout if state == flag))) for flag in (False, True)]
    results = []
    for free, fixed in product(*unique):
        lengths = [iter(free), iter(fixed)]
        results.append(tuple((state, next(lengths[state])) for state, _ in layout))
    assert len(set(results)) == len(results)
    return sorted(results)


def coordinates(layout):
    current = CUT
    protected = set(range(CUT))
    legs = {}
    for ordinal, (fixed, length) in enumerate(layout):
        if fixed:
            protected.update(range(current, current + length))
            legs[ordinal] = [(0, current, current + length)]
        current += length
    return protected, legs


def enumerate_trails(word):
    """Use edge multiplicities directly and reject a disconnected residual graph."""
    edges = bigrams(word)
    outgoing = defaultdict(list)
    neighbors = defaultdict(set)
    for u, v in edges:
        outgoing[u].append(v)
        neighbors[u].add(v)
        neighbors[v].add(u)
    active = Counter(word[:-1])
    active.update(word[1:])
    path = [word[0]]

    def connected(start):
        reached = {start}
        pending = [start]
        while pending:
            u = pending.pop()
            for v in neighbors[u] - reached:
                if edges[u, v] or edges[v, u]:
                    pending.append(v)
                    reached.add(v)
        return all(not degree or vertex in reached for vertex, degree in active.items())

    def visit():
        if len(path) == len(word):
            assert path[-1] == word[-1]
            yield tuple(path)
            return
        u = path[-1]
        for v in outgoing[u]:
            if edges[u, v] > 0:
                edges[u, v] -= 1
                active[u] -= 1
                active[v] -= 1
                if connected(v):
                    path.append(v)
                    yield from visit()
                    path.pop()
                active[v] += 1
                active[u] += 1
                edges[u, v] += 1

    yield from visit()


def small_trail_oracle():
    cases = 0
    for n in range(1, 8):
        groups = defaultdict(list)
        for word in product(range(3), repeat=n):
            if no_doubles(word):
                groups[(word[0], word[-1], tuple(sorted(bigrams(word).items())))].append(word)
        for entries in groups.values():
            enumerated = list(enumerate_trails(entries[0]))
            assert sorted(enumerated) == sorted(entries)
            cases += 1
    return cases


def exact_bodies(body, spans, support):
    variants = [tuple(enumerate_trails(body[lo:hi])) for lo, hi in spans]
    assert prod(map(len, variants)) == support
    for local in variants:
        assert len(local) == len(set(local))
    for changes in product(*variants):
        mutated = list(body)
        for (lo, hi), word in zip(spans, changes):
            mutated[lo:hi] = word
        yield tuple(mutated)


def distribution(body, layout, seed):
    protected, legs = coordinates(layout)
    assert layout_of(len(body), protected) == layout
    spans = free_intervals(len(body), protected)
    check = ProtectionReplay((body,), legs)
    assert spans == [(lo, hi) for lo, hi, _ in check.subpaths[0]]
    reference = EulerReference((body,), (protected,), support=True)
    support = prod(row["distinct_trails"] for row in reference.inventory[0]["intervals"])

    def score(draws):
        counts = Counter()
        for candidate in draws:
            check.verify((candidate,))
            counts[replay_counts(candidate[CUT:])[1]] += 1
        return counts

    if support <= SUPPORT_CAP:
        hist = score(exact_bodies(body, spans, support))
        assert sum(hist.values()) == support
        hists = [hist, hist]
    else:
        hists = []
        for batch in range(2):
            rng = Random(seed + batch)
            hists.append(score(reference.draw(rng)[0] for _ in range(EYE_DRAWS)))
    return {"layout": layout, "support": support, "exact": support <= SUPPORT_CAP,
            "histograms": hists, "draws_per_batch": sum(hists[0].values())}


def mean(hist):
    return Fraction(sum(k * n for k, n in hist.items()), sum(hist.values()))


def geometry_summary(menus, registered, batch):
    average_options = [[mean(option["histograms"][batch]) for option in menu] for menu in menus]
    observed = sum(row[choice] for row, choice in zip(average_options, registered))
    scale = lcm(*(m.denominator for row in average_options for m in row))
    options = [[int(m * scale) for m in row] for row in average_options]
    counts = Counter(map(sum, product(*options)))
    count = prod(map(len, options))
    assert sum(counts.values()) == count
    at = int(observed * scale)
    lower = sum(n for total, n in counts.items() if total <= at)
    ordered = sorted(counts.items())
    middle = [None, None]
    indices = ((count - 1) // 2, count // 2)
    so_far = 0
    for total, n in ordered:
        for i, index in enumerate(indices):
            if so_far <= index < so_far + n:
                middle[i] = total
        so_far += n
    return {"geometry_entries": count, "actual_layout_mean": float(observed), "inclusive_lower_count": lower,
            "inclusive_lower_percentile": lower / count, "ties": counts[at],
            "placebo_min": ordered[0][0] / scale, "placebo_max": ordered[-1][0] / scale,
            "placebo_median": sum(middle) / (2 * scale)}


def convolve(distributions, observed):
    counts = {0: 1}
    for dist in distributions:
        combined = Counter()
        for lhs, lcount in counts.items():
            for rhs, rcount in dist.items():
                combined[lhs + rhs] += lcount * rcount
        counts = combined
    probability = Fraction(sum(n for k, n in counts.items() if k <= observed), sum(counts.values()))
    return {"mean": float(mean(counts)), "inclusive_lower": float(probability),
            "pooled_histogram": counts, "observed": observed}


def main():
    then = monotonic()
    cases = small_trail_oracle()
    bodies = load_corpus()
    atlas, independently_parsed = load_atlas()
    masks = protected_positions(bodies, atlas)
    candidates = [rearrangements(layout_of(len(row), fixed)) for row, fixed in zip(bodies, masks)]
    known = [row.index(layout_of(len(body), fixed)) for row, body, fixed in zip(candidates, bodies, masks)]
    for row, fixed in enumerate(masks):
        replay_mask = set(range(CUT))
        replay_mask.update(k for pair in independently_parsed.values() for p, lo, hi in pair if p == row
                           for k in range(lo, hi))
        assert replay_mask == fixed
    total = prod(map(len, candidates))
    assert 1 <= total <= GEOMETRY_CAP, f"geometry cap: {total} entries"
    menus = []
    opening = []
    for p, (body, layouts) in enumerate(zip(bodies, candidates)):
        panel_seed = SEED + 100 * p
        menu = [distribution(body, layout, panel_seed + 2 * g) for g, layout in enumerate(layouts)]
        menus.append(menu)
        opening_layout = ((False, len(body) - CUT),)
        if opening_layout in layouts:
            opening.append(menu[layouts.index(opening_layout)])
        else:
            opening.append(distribution(body, opening_layout, panel_seed + 2 * len(layouts)))
        print("Follow-up B", PANELS[p], "geometries", len(layouts), flush=True)

    observed = sum(replay_counts(body[CUT:])[1] for body in bodies)
    assert observed == 554
    atlas_layouts = [row[index] for row, index in zip(menus, known)]
    geometry = [geometry_summary(menus, known, batch) for batch in range(2)]
    pooled = {name: [convolve([row["histograms"][batch] for row in rows], observed) for batch in range(2)]
              for name, rows in (("opening", opening), ("atlas", atlas_layouts))}
    store(OUT / "mask_geometry.json", {"trail_oracle_groups": cases, "panels": PANELS, "menus": menus,
                                      "atlas_indices": known, "opening": opening, "geometry": geometry,
                                      "conditional_convolutions": pooled, "seconds": monotonic() - then}, compact=True)
    print(geometry)
    print({name: [c["inclusive_lower"] for c in value] for name, value in pooled.items()})


if __name__ == "__main__":
    main()
