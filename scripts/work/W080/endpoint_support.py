"""Enumerate reset-age support under reserved-marker and pooled-shuffle geometry."""

import random
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb, prod
from time import perf_counter

from exact_gap_null import difference_components, report_mass
from pooled_geometry import mutable_cells
from reset_clocks import START, distinct_comparisons, dump, marker_stats, read_inputs
from reset_followups import open_gaps

SEED = 800817
BRUTE_CAP = 2_000_000
MISSING = -1


def direct_vector(positions, starts):
    return tuple(max((cell for cell in positions if cell < start), default=MISSING) for start in starts)


def intervals(starts, indexes):
    boundaries = [START, *starts]
    return [tuple(cell for cell in indexes if lo <= cell < hi)
            for lo, hi in zip(boundaries, starts)]


def reserved_vectors(starts, movable):
    """Keep only effective non-neighbouring marker positions."""
    vectors = {}
    choices = [(MISSING, *slots) for slots in intervals(starts, movable)]
    for placement in product(*choices):
        written = sorted(cell for cell in placement if cell != MISSING)
        if any(b - a == 1 for a, b in zip(written, written[1:])):
            continue
        vector = direct_vector(written, starts)
        vectors[vector] = 1
    return vectors


def pooled_vectors(sequence, starts, movable, marker):
    total_markers = sum(sequence[cell] == marker for cell in movable)
    fixed = {cell for cell in range(START, starts[-1])
             if cell not in movable and sequence[cell] == marker}
    slots_by_interval = intervals(starts, movable)
    states = {(tuple(), 0): 1}
    previous_start = START
    for start, slots in zip(starts, slots_by_interval):
        fixed_latest = max((cell for cell in fixed if previous_start <= cell < start), default=MISSING)
        options = [(0, MISSING, 1)]
        for index, cell in enumerate(slots):
            options.extend((added, cell, comb(index, added - 1))
                           for added in range(1, min(index + 1, total_markers) + 1))
        next_states = defaultdict(int)
        for (vector, used), count in states.items():
            previous = vector[-1] if vector else MISSING
            for added, latest, ways in options:
                if used + added <= total_markers:
                    age = max(previous, latest, fixed_latest)
                    next_states[vector + (age,), used + added] += count * ways
        states = next_states
        previous_start = start

    tail = sum(cell >= starts[-1] for cell in movable)
    vectors = defaultdict(int)
    for (vector, used), count in states.items():
        remaining = total_markers - used
        if remaining <= tail:
            vectors[vector] += count * comb(tail, remaining)
    assert sum(vectors.values()) == comb(len(movable), total_markers)
    return dict(vectors)


def control():
    rng = random.Random(SEED)
    enumerated = 0
    for _ in range(160):
        size = rng.randint(3, 10)
        values = (0,) * START + tuple(rng.randrange(3) for _ in range(size))
        starts = sorted(rng.sample(range(START + 1, START + size + 1), rng.randint(1, size)))
        movable = tuple(cell for cell in range(START, START + size) if rng.getrandbits(1))
        marker = rng.randrange(3)
        count = sum(values[cell] == marker for cell in movable)
        frozen = {cell for cell in range(START, START + size)
                  if cell not in movable and values[cell] == marker}
        counts = Counter(direct_vector(frozen | set(placement), starts)
                         for placement in combinations(movable, count))
        assert counts == pooled_vectors(values, starts, movable, marker)
        enumerated += sum(counts.values())
    return {"tiny_packets": 160, "brute_marker_placements": enumerated}


def geometry(rows):
    by_pair = defaultdict(list)
    for left, right in distinct_comparisons(rows):
        by_pair[left[0], right[0]].append((left[1], right[1]))
    endpoints = defaultdict(set)
    for (lhs, rhs), edges in by_pair.items():
        for start_l, start_r in edges:
            endpoints[lhs].add(start_l)
            endpoints[rhs].add(start_r)
    starts = {name: sorted(ends) for name, ends in endpoints.items()}
    parts = difference_components([(lhs, rhs, 0) for lhs, rhs in by_pair])
    components = [tuple(sorted(component)) for component in parts]
    return by_pair, starts, components


def compare_pair(vector_l, vector_r, indexes_l, indexes_r, edges):
    hit = False
    for left, right in edges:
        before_l, before_r = vector_l[indexes_l[left]], vector_r[indexes_r[right]]
        if min(before_l, before_r) < 0:
            continue
        if before_r - before_l != right - left:
            return -1
        hit = True
    return int(hit)


def compatible_histogram(vectors, names, edges, shared_starts):
    indices = {name: {start: i for i, start in enumerate(shared_starts[name])} for name in names}
    weights = {name: list(vectors[name].values()) for name in names}
    choices = {name: list(vectors[name]) for name in names}
    lookup = {}
    for pair, comparisons in edges.items():
        lhs, rhs = pair
        lookup[pair] = [
            [compare_pair(first, second, indices[lhs], indices[rhs], comparisons) for second in choices[rhs]]
            for first in choices[lhs]
        ]
    counts, histogram = Counter(), Counter()
    best, winning = -1, {}
    placed = {}

    def visit(remaining, score, mass):
        nonlocal best, winning
        if not remaining:
            histogram[score] += mass
            counts[score] += 1
            if score > best:
                best = score
                winning = {name: choices[name][index] for name, index in placed.items()}
            return
        name, *rest = remaining
        for candidate, weight in enumerate(weights[name]):
            contributions = [
                lookup[first, second][placed[first]][candidate] if name == second
                else lookup[first, second][candidate][placed[second]]
                for first, second in edges
                if (name == first and second in placed) or (name == second and first in placed)
            ]
            if any(value < 0 for value in contributions):
                continue
            placed[name] = candidate
            visit(rest, score + sum(contributions), mass * weight)
            del placed[name]

    visit(list(names), 0, 1)
    return best, winning, histogram, counts


def dense_histogram(vectors, names, edges, shared_starts):
    dimensions = tuple(len(vectors[name]) for name in names)
    total = prod(dimensions)
    if total > BRUTE_CAP:
        raise RuntimeError(f"independent vector product exceeded {BRUTE_CAP} for {names}")
    indices = {name: index for index, name in enumerate(names)}
    weights = [list(vectors[name].values()) for name in names]
    age_views = {
        name: [{start: start - position for start, position in zip(shared_starts[name], vector)
                if position >= 0} for vector in vectors[name]] for name in names
    }
    tables = []
    for (lhs, rhs), comparisons in edges.items():
        table = []
        for left_ages in age_views[lhs]:
            options = []
            for right_ages in age_views[rhs]:
                differences = {left_ages[a] - right_ages[b] for a, b in comparisons
                               if a in left_ages and b in right_ages}
                options.append(-1 if differences - {0} else int(bool(differences)))
            table.append(options)
        tables.append((indices[lhs], indices[rhs], table))

    counts, histogram = Counter(), Counter()
    for assignment in product(*(range(size) for size in dimensions)):
        grades = [table[assignment[lhs]][assignment[rhs]] for lhs, rhs, table in tables]
        if -1 in grades:
            continue
        score = sum(grades)
        counts[score] += 1
        histogram[score] += prod(options[index] for options, index in zip(weights, assignment))
    return counts, histogram, total


def component_audit(vectors, by_pair, starts, components):
    rows = []
    for names in components:
        comparisons = {pair: edges for pair, edges in by_pair.items() if set(pair) <= set(names)}
        best, winning, histogram, counts = compatible_histogram(vectors, names, comparisons, starts)
        brute_counts, brute_weight, products = dense_histogram(vectors, names, comparisons, starts)
        assert brute_counts == counts
        assert brute_weight == histogram
        rows.append({
            "bodies": names,
            "best": best,
            "winning": winning,
            "score_pattern_histogram": dict(sorted(counts.items())),
            "score_weight_histogram": dict(sorted(histogram.items())),
            "total_weight": prod(sum(vectors[name].values()) for name in names),
            "products_replayed": products,
        })
    return rows


def merged_probability(rows):
    total = prod(row["total_weight"] for row in rows)
    hit = sum(prod(weight for _, weight in results) for results in product(*(
        row["score_weight_histogram"].items() for row in rows
    )) if sum(score for score, _ in results) >= 4)
    return Fraction(hit, total)


def main():
    start = perf_counter()
    controls = control()
    rows, bodies, _, labels = read_inputs()
    by_pair, starts, components = geometry(rows)
    movable = mutable_cells(open_gaps(bodies, rows))
    reserved = {name: reserved_vectors(starts[name], movable[name]) for name in starts}
    raw = component_audit(reserved, by_pair, starts, components)
    reserved_max = sum(row["best"] for row in raw)
    # Replay the exact maximum from a single synthetic glyph written only where mutable.
    marker = 82
    plan = {name: set(vector) - {MISSING} for row in raw for name, vector in row["winning"].items()}
    planted = {name: tuple(marker if cell in plan.get(name, ()) else cell % marker
                           for cell in range(len(body))) for name, body in bodies.items()}
    assert all(not ({cell - 1 for cell in positions} & positions) for positions in plan.values())
    observed = marker_stats(planted, distinct_comparisons(rows), [marker])[marker]
    assert observed["hit_pairs"] == reserved_max and not observed["conflicts"]

    observed_vectors = 0
    probabilities = {}
    bounds = {}
    unknown = []
    products = 0
    for label in labels:
        vectors = {name: pooled_vectors(bodies[name], ends, movable[name], label)
                   for name, ends in starts.items()}
        for name, ends in starts.items():
            original = {i for i in range(START, len(bodies[name])) if bodies[name][i] == label}
            assert direct_vector(original, ends) in vectors[name]
            observed_vectors += 1
        try:
            grades = component_audit(vectors, by_pair, starts, components)
        except RuntimeError as err:
            unknown.append({"label": label, "reason": str(err)})
            continue
        products += sum(x["products_replayed"] for x in grades)
        attainable = -1 if any(x["best"] < 0 for x in grades) else sum(x["best"] for x in grades)
        bounds[label] = attainable
        probability = merged_probability(grades)
        assert (attainable >= 4) == bool(probability)
        if probability:
            probabilities[label] = (probability, grades)
    result = {
        "controls": controls,
        "independent_product_cap": BRUTE_CAP,
        "reserved": raw,
        "reserved_max": reserved_max,
        "reserved_marker_cells": {name: sorted(positions) for name, positions in plan.items()},
        "pooled_relaxed_original_vectors_checked": observed_vectors,
        "pooled_relaxed_products_replayed": products,
        "pooled_relaxed_maximum_pairs_histogram": dict(sorted(Counter(bounds.values()).items())),
        "pooled_relaxed_max_by_label": bounds,
        "pooled_relaxed_positive_labels": {
            label: {"probability": report_mass(probability), "components": details}
            for label, (probability, details) in probabilities.items()
        },
        "pooled_relaxed_lower_any_qualifier": report_mass(
            max((prob for prob, _ in probabilities.values()), default=Fraction(0))
        ),
        "pooled_relaxed_upper_any_qualifier": (
            report_mass(min(1, sum(prob for prob, _ in probabilities.values()))) if not unknown else None
        ),
        "unknown": unknown,
        "elapsed_seconds": perf_counter() - start,
    }
    dump("endpoint_support.json", result)
    print({key: value for key, value in result.items()
           if key not in {"pooled_relaxed_max_by_label", "pooled_relaxed_positive_labels"}})
    print("relaxed positive labels", len(probabilities))


if __name__ == "__main__":
    main()
