#!/usr/bin/env python3
"""Screen a fixed budget of zero, one or two damaged mirror columns."""

import gzip
import json
import time
from collections import Counter, defaultdict
from itertools import combinations, product

from replay import check_edges, edges, local_view
from screen import DRAWS, GENERATED, RESULTS, geometry, holm, load_inputs, no_double

BUDGET = 2
REPLAY_DRAWS = 8


def mirror_units(windows, coupled):
    columns = [
        [((leg, index, len(window) - 1 - index),
          tuple(sorted((window[index], window[-1 - index]))))
         for index in range(len(window) // 2)]
        for leg, window in enumerate(windows)
    ]
    if coupled:
        assert len(columns[0]) == len(columns[1])
        return list(zip(*columns))
    return [(unit,) for units in columns for unit in units]


def kept_labels(windows, columns, mask):
    removed = [set(), set()]
    for index, units in enumerate(columns):
        if (1 << index) & mask:
            for (leg, left, right), _ in units:
                removed[leg].update((left, right))
    return tuple(tuple(a for index, a in enumerate(window) if index not in removed[leg])
                 for leg, window in enumerate(windows))


def solve(windows, coupled, budget=BUDGET):
    """Pick a bounded cover of incompatible mirror arrows with complete column drops."""
    columns = mirror_units(windows, coupled)
    mandatory_bit = 1 << len(columns)
    locations = defaultdict(int)
    for index, column in enumerate(columns):
        for _, edge in column:
            locations[edge] |= 1 << index
    for window in windows:
        if len(window) % 2:
            a = window[len(window) // 2]
            locations[(a, a)] |= mandatory_bit
    incident = defaultdict(list)
    for edge, bits in locations.items():
        for a in set(edge):
            incident[a].append(bits)
    conflicts = sorted({tuple(sorted((a, b))) for group in incident.values()
                        for a, b in combinations(group, 2)})
    seen = set()
    witnesses = []
    best_cost = budget

    def search(removed):
        nonlocal best_cost
        cost = bin(removed).count("1")
        if cost > best_cost or removed in seen:
            return
        seen.add(removed)
        active = ~removed
        for a, b in conflicts:
            if a & active and b & active:
                for bits in (a, b):
                    if not bits & mandatory_bit:
                        search(removed | bits)
                return

        swap_edges = sorted((a, b) for (a, b), bits in locations.items() if a < b and bits & active)
        if len(swap_edges) < 2:
            return
        kept = kept_labels(windows, columns, removed)
        if min(sum(n >= 2 for n in Counter(window).values()) for window in kept) < 2:
            return
        if cost < best_cost:
            witnesses.clear()
            best_cost = cost
        witnesses.append((removed, swap_edges))

    search(0)
    if not witnesses:
        return 0, []
    return 3 - best_cost, sorted(witnesses)


def brute(windows, coupled, budget=BUDGET):
    widths = [len(window) for window in windows]
    choices = [(None, index) for index in range(widths[0] // 2)] if coupled else [
        (leg, index) for leg, width in enumerate(widths) for index in range(width // 2)
    ]
    for cost in range(budget + 1):
        successful = []
        for indices in combinations(range(len(choices)), cost):
            masked = [list(window) for window in windows]
            for index in indices:
                leg, pos = choices[index]
                for target in range(2) if leg is None else (leg,):
                    masked[target][pos] = None
                    masked[target][-pos - 1] = None
            retained = [tuple(a for a in word if a is not None) for word in masked]
            if any(sum(n >= 2 for n in Counter(word).values()) < 2 for word in retained):
                continue
            matching = check_edges(edges(local_view(word, "whole") for word in retained))
            if matching is not None and len(matching) >= 2:
                successful.append((sum(1 << index for index in indices), list(map(tuple, matching))))
        if successful:
            return 3 - cost, sorted(successful)
    return 0, []


def legal_rotations(window):
    return [(shift, rotated) for shift in range(len(window))
            if no_double(rotated := window[shift:] + window[:shift])]


def phase_draws(windows, coupled):
    left, right = map(legal_rotations, windows)
    if coupled:
        assert [shift for shift, _ in left] == [shift for shift, _ in right]
        pairs = zip(left, right)
    else:
        pairs = product(left, right)
    return [(a, b) for (_, a), (_, b) in pairs]


def validated_solve(windows, coupled):
    score, witnesses = solve(windows, coupled)
    brute_score, brute_witnesses = brute(windows, coupled)
    assert (score, witnesses) == (brute_score, brute_witnesses)
    return score, witnesses


def p_values(histogram, observed, pseudocount):
    total = sum(histogram.values())
    exceed = sum(count for score, count in histogram.items() if score >= observed)
    return (exceed + pseudocount) / (total + pseudocount)


def significant_shared_pairs(rows, items):
    evaluated = {ident: (windows, forward is not None)
                 for ident, _, _, windows, forward in items}
    eligible = [row for row in rows if row["eye_score"] and
                max(row["p_multiset_holm"], row["p_phases_holm"]) <= 0.05]
    compatible_pairs = []
    for a, b in combinations(eligible, 2):
        body_pairs = [sorted(endpoint[0] for endpoint in row["endpoints"]) for row in (a, b)]
        if body_pairs[0] == body_pairs[1]:
            continue
        candidates = []
        for row in (a, b):
            windows, coupled = evaluated[row["comparison"]]
            columns = mirror_units(windows, coupled)
            candidates.append([
                edges(local_view(window, "whole") for window in kept_labels(windows, columns, mask))
                for mask, _ in row["eye_witnesses"]
            ])
        for first, last in product(*candidates):
            matching = check_edges(first | last)
            if matching is not None:
                compatible_pairs.append([a["comparison"], b["comparison"], matching])
                break
    return compatible_pairs


def main():
    start = time.monotonic()
    atlas, bodies, _ = load_inputs()
    items, _ = geometry(atlas, bodies)
    draw_bank = gzip.decompress((GENERATED / "primary_draws.bin.gz").read_bytes())
    rows = []
    legs = {}
    cursor = 0
    for ident, left, right, windows, forward in items:
        coupled = forward is not None
        eye_score, witnesses = validated_solve(windows, coupled)
        for endpoint, values in zip((left, right), windows):
            if endpoint not in legs:
                score, masks = validated_solve((values, values), True)
                legs[endpoint] = {"endpoint": endpoint.label(), "score": score, "witnesses": masks}
        multiset = Counter()
        for trial in range(DRAWS):
            a = draw_bank[cursor:cursor + left.width]
            cursor += left.width
            b = draw_bank[cursor:cursor + right.width]
            cursor += right.width
            scorer = validated_solve if trial < REPLAY_DRAWS else solve
            score, _ = scorer((a, b), coupled)
            multiset[score] += 1
        phase = Counter()
        for trial, rotated in enumerate(phase_draws(windows, coupled)):
            scorer = validated_solve if trial < REPLAY_DRAWS else solve
            score, _ = scorer(rotated, coupled)
            phase[score] += 1
        rows.append({
            "comparison": ident, "endpoints": [left.label(), right.label()], "coupled": coupled,
            "columns_available": len(mirror_units(windows, coupled)),
            "independent_leg_scores": [legs[left]["score"], legs[right]["score"]],
            "eye_score": eye_score, "eye_witnesses": witnesses,
            "multiset_score_counts": dict(multiset), "phases_score_counts": dict(phase),
            "p_multiset": p_values(multiset, eye_score, 1),
            "p_phases": p_values(phase, eye_score, 0),
        })
    assert cursor == len(draw_bank)
    for key in ("p_multiset", "p_phases"):
        adjusted = holm([row[key] for row in rows])
        for row, p in zip(rows, adjusted):
            row[key + "_holm"] = p
    output = {"budget": BUDGET, "replayed_draws_per_reference_row": REPLAY_DRAWS,
              "unique_individual_legs": list(legs.values()), "rows": rows,
              "shared_significant_witness_pairs": significant_shared_pairs(rows, items),
              "seconds": time.monotonic() - start}
    (RESULTS / "damaged.json").write_text(json.dumps(output, indent=2) + "\n")
    print(Counter(row["eye_score"] for row in rows), f"{output['seconds']:.3f}s")


if __name__ == "__main__":
    main()
