"""Resample pooled mutable cells and audit one-marker placement geometry."""

import argparse
import random
from collections import Counter
from itertools import combinations, product
from time import perf_counter

from exact_gap_null import difference_components, feasible_intervals
from reset_clocks import (
    NAMES, START, distinct_comparisons, dump, marker_stats, no_doubles,
    packet_max, read_catalogue, read_inputs, readout, replay, tail,
)
from reset_followups import open_gaps

POOLED_PACKETS = 3999
POOLED_SEED = 800815
DRAW_CAP = 1000
FILLERS = 82


def mutable_cells(gaps):
    return {name: tuple(cell for start, stop in intervals for cell in range(start, stop))
            for name, intervals in gaps.items()}


def shuffled_body(original, indexes, rng):
    underlying = [original[pos] for pos in indexes]
    copy = list(original)
    for count in range(1, DRAW_CAP + 1):
        rng.shuffle(underlying)
        for pos, value in zip(indexes, underlying):
            copy[pos] = value
        sequence = tuple(copy)
        if no_doubles(sequence):
            assert Counter(sequence) == Counter(original)
            return sequence, count
    raise RuntimeError("pooled shuffling exhausted the body rejection cap")


def pooled():
    start = perf_counter()
    rows, bodies, companion, labels = read_inputs()
    comparisons = distinct_comparisons(rows)
    observed = marker_stats(bodies, comparisons, labels)
    assert readout(observed) == replay(companion, rows, labels)
    movable = mutable_cells(open_gaps(bodies, rows))
    locked = {name: sorted(set(range(len(body))) - set(movable[name])) for name, body in bodies.items()}
    rng = random.Random(POOLED_SEED)
    scores, attempts = [], Counter()
    best_unvetoed, passed_by_label = Counter(), Counter()
    witness = None
    for i in range(POOLED_PACKETS):
        packet = {}
        for name, original in bodies.items():
            body, tries = shuffled_body(original, movable[name], rng)
            assert all(body[pos] == original[pos] for pos in locked[name])
            packet[name] = body
            attempts[name] += tries
        totals = marker_stats(packet, comparisons, labels)
        checked = replay(packet, rows, labels)
        assert readout(totals) == checked
        statistic = packet_max(totals)
        scores.append(statistic)
        best_unvetoed[max((d["hit_pairs"] for d in totals.values() if not d["conflicts"]), default=0)] += 1
        passed_by_label.update(label for label, d in totals.items() if d["qualified"])
        if statistic and witness is None:
            witness = {"packet_one_based": i + 1, "qualifiers": {
                label: d for label, d in totals.items() if d["qualified"]
            }}
    actual = packet_max(observed)
    result = {
        "seed": POOLED_SEED,
        "packets": POOLED_PACKETS,
        "per_body_draw_cap": DRAW_CAP,
        "body_draw_attempts": dict(attempts),
        "observed_max": actual,
        "null_max_histogram": dict(sorted(Counter(scores).items())),
        "null_maximum_unvetoed_body_pairs_histogram": dict(sorted(best_unvetoed.items())),
        "qualifier_counts_by_label": dict(passed_by_label),
        "first_qualifier": witness,
        "p_inclusive": tail(actual, scores),
        "conditional_null_qualifier_rate_upper_95_if_zero": (
            None if any(scores) else 1 - 0.05 ** (1 / POOLED_PACKETS)
        ),
        "elapsed_seconds": perf_counter() - start,
    }
    dump("pooled_null.json", result)
    print(result)


def stable_filler_offsets(rows):
    shifts = {}
    for name in NAMES:
        forbidden = set()
        for row in rows:
            (lhs, a), (rhs, b) = row.left, row.right
            if rhs == name and lhs in shifts:
                forbidden.add((shifts[lhs] - (b - a)) % FILLERS)
            if lhs == name and rhs in shifts:
                forbidden.add((shifts[rhs] + (b - a)) % FILLERS)
        shifts[name] = next(shift for shift in range(FILLERS) if shift not in forbidden)
    return shifts


def layout_score(layout, comparisons):
    hits = set()
    for left, right in comparisons:
        first, second = layout.get(left[0]), layout.get(right[0])
        if first is None or second is None or first >= left[1] or second >= right[1]:
            continue
        if left[1] - first != right[1] - second:
            return 0
        hits.add((left[0], right[0]))
    return len(hits)


def independent_marker_scan(layout, comparisons, bodies):
    # Compare endpoint signatures using slices of a fresh synthetic body.
    hits = set()
    for left, right in comparisons:
        prior = []
        for body, endpoint in (left, right):
            cell = layout.get(body)
            if cell is None:
                break
            original = bodies[body]
            if not (START <= cell < endpoint <= len(original)):
                break
            # One marker is written into a slice of the synthetic carrier.
            segment = original[START:cell] + (FILLERS,) + original[cell + 1:endpoint]
            prior.append(len(segment) - segment.index(FILLERS))
        if len(prior) != 2:
            continue
        if prior[0] != prior[1]:
            return 0
        hits.add(frozenset((left[0], right[0])))
    return len(hits)


def options_for_component(component, domains, equations):
    root, *_ = component
    legal_roots = set.intersection(*(
        {position - offset for position in domains[name]} for name, offset in component.items()
    ))
    edges = [edge for edge in equations if edge[0] in component]
    replayed = set()
    for value in domains[root]:
        positions = {root: value}
        while len(positions) < len(component):
            before = len(positions)
            for left, right, delta in edges:
                if left in positions:
                    positions.setdefault(right, positions[left] + delta)
                if right in positions:
                    positions.setdefault(left, positions[right] - delta)
            assert len(positions) > before
        if (all(pos in domains[name] for name, pos in positions.items())
                and all(positions[right] - positions[left] == delta for left, right, delta in edges)):
            replayed.add(value)
    assert legal_roots == replayed
    return [{name: root_pos + offset for name, offset in component.items()}
            for root_pos in sorted(legal_roots)]


def geometry_layouts(carrier, comparisons, allowed):
    selected_subsets = cyclic = empty = feasible = proposed = 0
    witnesses, checked = {}, {}
    histogram = Counter()
    for edges in combinations(comparisons, 4):
        pairs = {(left[0], right[0]) for left, right in edges}
        if len(pairs) != 4:
            continue
        selected_subsets += 1
        domains = {}
        for left, right in edges:
            for name, endpoint in (left, right):
                before = {cell for cell in allowed[name] if cell < endpoint}
                domains[name] = domains[name] & before if name in domains else before
        if any(not domain for domain in domains.values()):
            empty += 1
            continue
        equations = [(left[0], right[0], right[1] - left[1]) for left, right in edges]
        components = difference_components(equations)
        interval_bound = feasible_intervals(equations, {name: (min(d), max(d)) for name, d in domains.items()})
        if components is None:
            assert not interval_bound
            cyclic += 1
            continue
        options = [options_for_component(component, domains, equations) for component in components]
        if not all(options):
            empty += 1
            continue
        assert interval_bound
        feasible += 1
        for placements in product(*options):
            layout = {name: position for group in placements for name, position in group.items()}
            key = tuple(sorted(layout.items()))
            proposed += 1
            if key in checked:
                continue
            score = layout_score(layout, comparisons)
            checked[key] = score
            if score >= 4:
                assert independent_marker_scan(layout, comparisons, carrier) == score
                histogram[score] += 1
                witnesses.setdefault(score, layout)
    for score, layout in witnesses.items():
        marked = {name: (body[:layout[name]] + (FILLERS,) + body[layout[name] + 1:] if name in layout else body)
                  for name, body in carrier.items()}
        assert all(no_doubles(series) for series in marked.values())
        stats = marker_stats(marked, comparisons, list(range(FILLERS + 1)))
        assert packet_max(stats) >= score
        assert [label for label, stats in stats.items() if stats["hits"]] == [FILLERS]
        assert stats[FILLERS]["hit_pairs"] == score
    return {
        "four_row_distinct_pair_subsets": selected_subsets,
        "bad_offset_cycles": cyclic,
        "no_domain": empty,
        "subsets_with_possible_selected_hits": feasible,
        "proposed_placements_before_dedup": proposed,
        "distinct_proposed_placements": len(checked),
        "winning_body_pair_count_histogram": dict(sorted(histogram.items())),
        "witness_by_pair_count": witnesses,
    }


def geometry():
    start = perf_counter()
    # Read dimensions separately. The placement calculation never sees the ciphertext labels.
    rows, bodies, _, _ = read_inputs()
    lengths = {name: len(body) for name, body in bodies.items()}
    assert max(endpoint - START for row in rows for _, endpoint in (row.left, row.right)) <= FILLERS
    fillers = stable_filler_offsets(rows)
    carrier = {name: tuple((cell + fillers[name]) % FILLERS for cell in range(length))
               for name, length in lengths.items()}
    comparisons = distinct_comparisons(read_catalogue())
    empty = marker_stats(carrier, comparisons, list(range(FILLERS + 1)))
    assert all(not d["hits"] for d in empty.values())
    unrestricted = {name: tuple(range(START, length)) for name, length in lengths.items()}
    outside = mutable_cells(open_gaps(carrier, rows))
    output = {
        "filler_offsets": fillers,
        "unrestricted": geometry_layouts(carrier, comparisons, unrestricted),
        "outside_core": geometry_layouts(carrier, comparisons, outside),
        "elapsed_seconds": perf_counter() - start,
    }
    dump("one_marker_geometry.json", output)
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", choices=["pooled", "geometry"])
    args = parser.parse_args()
    if args.run == "pooled":
        pooled()
    else:
        geometry()
