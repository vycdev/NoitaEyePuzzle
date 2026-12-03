"""Cross-check panel chart sharing by unrestricted partition enumeration."""

import json
import resource
from itertools import product
from time import process_time

from scripts.work.W158.replay import (
    DIGITS, PANELS, RESULTS, RULES, compatibility, independent_eyes,
    json_read, replay_pairs, require,
)


def all_partitions(n):
    def extend(current, i):
        if i == n:
            yield tuple(current)
            return
        bit = 1 << i
        for j in range(len(current)):
            current[j] ^= bit
            yield from extend(current, i + 1)
            current[j] ^= bit
        current.append(bit)
        yield from extend(current, i + 1)
        current.pop()

    return extend([], 0)


def independent_covers(support, n):
    def possible(mask):
        return any(mask & candidate == mask for candidate in support)

    masks = {m: possible(m) for m in range(1, 1 << n)}
    free = None
    partition_count = 0
    for partition in all_partitions(n):
        partition_count += 1
        if all(masks[m] for m in partition):
            if free is None or len(partition) < free:
                free = len(partition)

    contiguous = None
    pattern_count = 0
    for cuts in product((False, True), repeat=n - 1):
        pattern_count += 1
        positions = [0, *[i for i, cut in enumerate(cuts, 1) if cut], n]
        blocks = [(1 << b) - (1 << a) for a, b in zip(positions, positions[1:])]
        if all(masks[block] for block in blocks):
            if contiguous is None or len(blocks) < contiguous:
                contiguous = len(blocks)
    return free, contiguous, partition_count, pattern_count


def verify_small():
    from scripts.work.W158.panel_charts import contiguous_cover, minimum_cover

    for memberships in product((False, True), repeat=7):
        supports = [mask for mask, present in enumerate(memberships, 1) if present]
        free, adjacent, _, _ = independent_covers(supports, 3)
        primary_cover = minimum_cover(supports, 3)
        primary_runs = contiguous_cover(supports, 3)
        require(free == (None if primary_cover is None else len(primary_cover)), "Tiny cover differs")
        require(adjacent == (None if primary_runs is None else len(primary_runs)), "Tiny runs differ")


def supports_in_replay(bodies, axes, rule):
    points = [tuple(axes[axis][d] for axis, d in enumerate(digits)) for digits in DIGITS]
    pools, table = compatibility(points)
    return sum(1 << i for i, body in enumerate(bodies) if not replay_pairs(body, pools, table)[1][rule])


def verify_selected(record, bodies, rule):
    free = record["minimum_distinct_charts"]
    if free is not None:
        cover = record["cover"]
        require(free == len(cover), "Incorrect number of explicit charts")
        used = 0
        for entry in cover:
            observed = supports_in_replay(bodies, entry["axes"], rule)
            require(observed == entry["support"], "Explicit cover chart differs")
            require(entry["panels"] == [name for i, name in enumerate(PANELS) if observed & (1 << i)],
                    "Explicit cover panel names differ")
            used |= observed
        require(used == (1 << len(bodies)) - 1, "Explicit chart cover is incomplete")

    fixed = record["minimum_contiguous_runs"]
    if fixed is not None:
        runs = record["contiguous_runs"]
        require(fixed == len(runs), "Incorrect number of explicit runs")
        left = 0
        for entry in runs:
            i, j = entry["panel_slice"]
            require(i == left and i < j <= len(bodies), "Invalid panel run boundary")
            observed = supports_in_replay(bodies, entry["axes"], rule)
            require(observed == entry["support"], "Explicit run chart differs")
            mask = (1 << j) - (1 << i)
            require(observed & mask == mask, "Explicit run chart has a violation")
            left = j
        require(left == len(bodies), "Incomplete coverage by runs")


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    verify_small()
    bodies = independent_eyes()
    target = json_read("panel_charts.json")["results"]
    independent = json_read("axis_replay.json")["full_mode_panel_support"]
    partition_checks = 0
    cut_checks = 0
    results = {}
    for rule, name in enumerate(RULES):
        row = target[name]
        require(independent[rule] == row["support_rows"], "Literal chart support census differs")
        support = [item[0] for item in independent[rule]]
        free, runs, partitions, cuts = independent_covers(support, len(bodies))
        require(free == row["minimum_distinct_charts"], "Independent chart cover differs")
        require(runs == row["minimum_contiguous_runs"], "Independent run optimum differs")
        require(partitions == 21147 and cuts == 256, "Incomplete partition or cut enumeration")
        verify_selected(row, bodies, rule)
        partition_checks += partitions
        cut_checks += cuts
        for side, candidate in enumerate(row["separate_side_charts"]):
            mask = sum(1 << i for i in range(side, len(bodies), 2))
            options = [chart for chart in support if chart & mask == mask]
            require(candidate == min(options, default=None), "Separate side compatibility differs")
        results[name] = [free, runs]

    (RESULTS / "panel_charts_replay.json").write_text(json.dumps({
        "three_panel_menus": 128, "panel_partitions": partition_checks,
        "contiguous_cut_patterns": cut_checks, "minima": results,
        "cpu_seconds": process_time() - start,
    }, separators=(",", ":")) + "\n")
    print(json.dumps(results))


if __name__ == "__main__":
    main()
