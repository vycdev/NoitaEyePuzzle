"""Fresh overlap controls matched on the two shortest shifts."""

import json
import random
from collections import Counter
from time import perf_counter, process_time

from overlap import atlas_graph, component_groups, slice_leg
from replay import pairwise_periods
from screen import OUT, equal_positions, load_atlas, write_report
from shared_bound import pair_arms, short_gap_bound
from solver import CpuLimit, check_limit
from ternary import contains_border
from work.W007.delayed_parity import no_doubles

COUNT = 199
SEED = "W262:conditional17-v1"


def random_order(size, rng):
    selection = list(range(size))
    rng.shuffle(selection)
    return selection


def all_pairs(group, permutation):
    for source, target in zip(permutation, group):
        yield from zip(group[source], target)


def shortest_shift(word, shift):
    return contains_border(word, shift) and not any(contains_border(word, p) for p in range(1, shift))


def draw(original, groups, relevant, ranges, rng, deadline, attempts):
    start, end = min(a for a, _ in ranges), max(b for _, b in ranges)
    while True:
        check_limit(deadline)
        attempts["proposals"] += 1
        orders = {}
        probe = list(original["E4"][start:end])
        for number in relevant:
            group = groups[number]
            order = random_order(len(group), rng)
            orders[number] = order
            for source, target in all_pairs(group, order):
                if target[0] == "E4" and start <= target[1] < end:
                    probe[target[1] - start] = original[source[0]][source[1]]
        if not no_doubles(probe):
            continue
        if not all(shortest_shift(probe[a - start:b - start], 17) for a, b in ranges):
            continue

        attempts["matched_local"] += 1
        candidate = {body: list(word) for body, word in original.items()}
        for number, group in enumerate(groups):
            if number not in orders:
                orders[number] = random_order(len(group), rng)
            for source, target in all_pairs(group, orders[number]):
                candidate[target[0]][target[1]] = original[source[0]][source[1]]
        if all(map(no_doubles, candidate.values())):
            assert candidate["E4"][start:end] == probe
            return candidate, [orders[i] for i in range(len(groups))]


def replay(candidate, ranges, copies, histograms):
    for pid, pair in copies.items():
        left, right = [slice_leg(candidate, leg) for leg in pair]
        assert [Counter(left), Counter(right)] == histograms[pid]
        assert equal_positions(left) == equal_positions(right)
    spectra = {(a, b): pairwise_periods(candidate["E4"][a:b]) for a, b in ranges}
    assert all(periods[0] == 17 for periods in spectra.values())
    first_arms = [(a, b - 17, pairwise_periods(candidate["E4"][a:b - 17])) for a, b in ranges]
    assert all(periods == tuple(p - 17 for p in spectra[(a, b + 17)] if p > 17)
               for a, b, periods in first_arms)
    missing = sum(1 not in periods for a, b, periods in first_arms if b - a > 1)
    item = pair_arms(*ranges, spectra)
    bound = 0
    if item is not None:
        arms, _ = item
        assert arms == first_arms
        bound, _ = short_gap_bound(arms, replay=True)
    return {"lower_bound": bound, "arms_without_shift_one": missing,
            "full_periods": list(spectra.values()), "arm_periods": first_arms}


def main():
    before = perf_counter()
    entries, original = load_atlas()
    connections, roles, copies = atlas_graph(entries)
    groups = [group for group in component_groups(connections, roles) if len(group) > 1]
    histograms = {pid: [Counter(slice_leg(original, leg)) for leg in pair] for pid, pair in copies.items()}
    frozen = json.loads((OUT / "screen.json").read_text(encoding="utf-8"))
    ranges = []
    for row in frozen["targets"]:
        if row["id"] in {"P12", "P13"}:
            leg = row["legs"][0]
            assert leg["body"] == "E4"
            ranges.append((leg["start"], leg["end"]))
    first = min(left for left, _ in ranges)
    last = max(right for _, right in ranges)
    relevant = [number for number, group in enumerate(groups)
                if any(body == "E4" and first <= i < last for component in group for body, i in component)]
    assert replay(original, ranges, copies, histograms)["lower_bound"] == 5

    rng = random.Random(SEED)
    rows = []
    for number in range(1, COUNT + 1):
        cpu = process_time()
        deadline = cpu + 2
        attempts = Counter()
        try:
            candidate, orders = draw(original, groups, relevant, ranges, rng, deadline, attempts)
            result = {"orders": orders, **replay(candidate, ranges, copies, histograms)}
            check_limit(deadline)
        except CpuLimit:
            result = {"lower_bound": None}
        rows.append({"packet": number, **result, **attempts, "cpu_seconds": process_time() - cpu})
    bins = Counter(row["lower_bound"] for row in rows)
    tail = 1 + sum(n for bound, n in bins.items() if bound is not None and bound >= 5)
    result = {
        "ranges": ranges, "relevant_groups": relevant, "packets": rows, "distribution": bins,
        "both_arms_missing_one": sum(row.get("arms_without_shift_one") == 2 for row in rows),
        "proposals": sum(row["proposals"] for row in rows),
        "matched_local": sum(row.get("matched_local", 0) for row in rows),
        "upper_tail_numerators": [tail, tail + bins[None]], "denominator": 1 + len(rows),
        "wall_seconds": perf_counter() - before,
    }
    write_report("conditional.json", result, compact=True)
    print({key: value for key, value in result.items() if key != "packets"}, flush=True)


if __name__ == "__main__":
    main()
