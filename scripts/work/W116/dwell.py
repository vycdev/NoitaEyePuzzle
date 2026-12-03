#!/usr/bin/env python3
"""Find the minimum number of period-15 inner settings after closing the copies."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations
import json
from random import Random
from time import process_time

import closure
import graph
import main
import schedules


PERIOD = schedules.PERIOD
ALL = schedules.ALL


def subsets(block):
    value = block
    while True:
        yield value
        if value == 0:
            break
        value = (value - 1) & block


def fast_count(allowed, width, deadline):
    """Bottom-up exact partition polynomial for each residue subset."""
    totals = [(1,) + (0,) * width]
    for mask in range(1, 1 << width):
        if process_time() >= deadline:
            raise TimeoutError("partition DP")
        anchor = 1 << (mask.bit_length() - 1)
        suffix = mask ^ anchor
        row = [0] * (width + 1)
        for extra in subsets(suffix):
            if (extra | anchor) in allowed:
                for k, count in enumerate(totals[suffix ^ extra][:-1]):
                    row[k + 1] += count
        totals.append(tuple(row))
    return totals


def replay_count(allowed, width, deadline):
    """Recursively remove whole admissible blocks containing the first remaining residue."""
    for_anchor = defaultdict(list)
    for block in allowed:
        for_anchor[block & -block].append(block)

    @lru_cache(maxsize=None)
    def visit(left):
        if not left:
            return (1,) + (0,) * width
        if process_time() >= deadline:
            raise TimeoutError("independent partition count")
        row = [0] * (width + 1)
        for block in for_anchor[left & -left]:
            if block & left == block:
                for degree, value in enumerate(visit(left ^ block)[:-1]):
                    if value:
                        row[degree + 1] += value
        return tuple(row)

    return visit((1 << width) - 1)


def fixed_cardinality(allowed, totals, left, count):
    if left == 0:
        if count == 0:
            yield ()
        return
    if count <= 0:
        return
    anchor = 1 << (left.bit_length() - 1)
    suffix = left ^ anchor
    for extra in subsets(suffix):
        block = extra | anchor
        rest = suffix ^ extra
        if block in allowed and totals[rest][count - 1]:
            for remainder in fixed_cardinality(allowed, totals, rest, count - 1):
                yield (block, *remainder)


def all_words(width):
    def visit(word, slots):
        if len(word) == width:
            yield word
            return
        for label in range(slots + 1):
            yield from visit((*word, label), max(slots, label + 1))
    return visit((), 0)


def tiny():
    rng = Random("W116/D/tiny")
    charts = tuple(permutations(range(5), 4))
    words = tuple(all_words(6))
    assert len(words) == 203
    counts = Counter()
    for packet in range(64):
        equations = [(rng.randrange(6), rng.randrange(6), graph.Edge(i, rng.randrange(4),
                                                                    rng.randrange(4), rng.randrange(5)))
                     for i in range(packet % 19)]
        feasible, prohibited, literal = set(), set(), set()
        for subset in range(1, 64):
            edges = [e for ra, rb, e in equations if subset & (1 << ra) and subset & (1 << rb)]
            actual = any(all((chart[e.target] - chart[e.source]) % 5 == e.delta for e in edges)
                         for chart in charts)
            if any(subset & failed == failed for failed in prohibited):
                assert not actual
            else:
                cert, comps = graph.traverse(edges, 5)
                result = None if cert else graph.pack(comps, 5, float("inf"))
                assert (result is not None and result["status"] == "SAT") == actual
                if actual:
                    feasible.add(subset)
                else:
                    if cert:
                        graph.replay_graph(edges, cert, 5)
                    prohibited.add(subset)
            if actual:
                literal.add(subset)
        assert feasible == literal
        expected = [0] * 7
        for word in words:
            blocks = schedules.partition_from(word)
            if set(blocks) <= literal:
                expected[len(blocks)] += 1
        table = fast_count(feasible, 6, float("inf"))
        actual = table[-1]
        assert actual == tuple(expected) == replay_count(feasible, 6, float("inf"))
        if sum(actual):
            best = next(k for k, count in enumerate(actual) if count)
            found = list(fixed_cardinality(feasible, table, 63, best))
            assert len(found) == actual[best] and all(len(p) == best and schedules.mask(
                r for block in p for r in range(6) if block & (1 << r)) == 63 for p in found)
        counts["graphs"] += 1
        counts["literal_partitions"] += len(words)
        counts["toy_block_cases"] += 63
        counts["partition_feasible"] += sum(actual)
    return dict(counts)


def plant_checks(pairs, closed, regmap):
    checks = []
    for i, sizes in enumerate(((1, 2, 12), (1, 5, 9), (2, 5, 8), (3, 4, 8), (4, 4, 7), (4, 5, 6))):
        residue_order = Random(f"W116/D/schedule/{i}").sample(range(PERIOD), PERIOD)
        blocks, cursor = [], 0
        for size in sizes:
            blocks.append(schedules.mask(residue_order[cursor:cursor + size]))
            cursor += size
        word = schedules.word_from(blocks, PERIOD)
        charts = schedules.active_row_clocks(word)
        packets = schedules.make_plant(pairs, charts, f"W116/D/packet/{i}")
        output = []
        for packet in packets:
            truth = closure.refine_partition(word, closed, pairs, regmap,
                                             closure.raw_rows(pairs, closed, packet, packet), float("inf"))
            assert all(map(closure.is_compatible, truth))
            output.append([row["status"] for row in truth])
        checks.append({"sizes": sizes, "blocks": blocks, "statuses": output})
    return checks


def publish_details(details):
    raw = json.dumps(details, separators=(",", ":"), sort_keys=True).encode("utf-8") + b"\n"
    if len(raw) < 750000:
        return details
    dest = main.ROOT / "generated/work_W116/dwell_detail.json"
    with dest.open("xb") as handle:
        handle.write(raw)
    return {"path": str(dest.relative_to(main.ROOT)), "bytes": len(raw), "sha256": main.digest(raw)}


def experiment(pairs, closed, regmap, token_data, deadline):
    pair_masks = tuple((1 << (a[1] % PERIOD)) | (1 << (b[1] % PERIOD)) for a, b, _ in closed)
    pooled_indices = [i for i, value in enumerate(pair_masks) if (value & (value - 1)) == 0]
    pooled = closure.checked(pooled_indices, closed, pairs, regmap, token_data, deadline)
    allowed, rules, minimal, placements = set(), {}, {}, {}
    for block in range(1, ALL + 1):
        if process_time() >= deadline:
            raise TimeoutError("subset grading")
        removed_bit = next((1 << i for i in range(PERIOD)
                            if block & (1 << i) and (block ^ (1 << i)) in rules), None)
        if removed_bit is not None:
            rules[block] = rules[block ^ removed_bit]
            continue
        indices = [i for i, value in enumerate(pair_masks) if value & block == value]
        row = closure.checked(indices, closed, pairs, regmap, token_data, deadline)
        if row["status"] == "CAP":
            raise TimeoutError("subset packing")
        if row["status"] in {"SAT", "SPARSE"}:
            allowed.add(block)
            placements[block] = row
        else:
            minimal[block] = row
            rules[block] = block
    independent_bad = {}
    for rule in minimal:
        for extras in subsets(ALL ^ rule):
            independent_bad.setdefault(rule | extras, rule)
    assert independent_bad.keys() == rules.keys()
    assert len(allowed) + len(rules) == ALL
    counts = fast_count(allowed, PERIOD, deadline)
    assert counts[-1] == replay_count(allowed, PERIOD, deadline)
    count_summary = dict(enumerate(counts[-1]))
    best = next(k for k, n in count_summary.items() if n)
    common_counts, reports, minimum = Counter(), [], None
    for partition in fixed_cardinality(allowed, counts, ALL, best):
        if process_time() >= deadline:
            common_counts["CAP"] += count_summary[best] - sum(common_counts.values())
            break
        if minimum is None:
            minimum = [{"block": block, "witness": placements[block]} for block in partition]
            for block in partition:
                for i, pair_mask in enumerate(pair_masks):
                    if pair_mask & block == pair_mask:
                        closure.check_physical_path(closed[i], pairs, regmap)
        word = schedules.word_from(partition, PERIOD)
        indices = [i for i, (a, b, _) in enumerate(closed) if word[a[1] % PERIOD] == word[b[1] % PERIOD]]
        common = closure.checked(indices, closed, pairs, regmap, token_data, deadline)
        common_counts[common["status"]] += 1
        reports.append({"partition": partition, "status": common["status"],
                        "proof": common.get("proof"), "coordinates": common.get("coordinates")})
    assert sum(common_counts.values()) == count_summary[best]
    return {
        "status": "COMPLETE", "pooled_residues": pooled, "partition_counts": count_summary,
        "minimum_settings_split": best, "minimum_split_witness": minimum,
        "minimum_common_counts": dict(common_counts), "allowed_cardinality": dict(Counter(
            bin(block).count("1") for block in allowed)), "minimal_impossible_by_size": dict(Counter(
            bin(block).count("1") for block in minimal)), "pruned_supersets": len(rules) - len(minimal),
        "details": publish_details({
            "minimal_impossible": minimal, "min_split_partitions": reports,
            "subsets": "".join("A" if block in allowed else "X" if block in minimal else "P"
                               for block in range(1, ALL + 1)),
        }),
    }


def run():
    start = process_time()
    atlas, pairs, _, regmap, _ = main.load_geometry()
    closed, _ = closure.closed_pairs(pairs, regmap)
    control = tiny()
    plants = plant_checks(pairs, closed, regmap)
    raw, bodies, physical = main.load_eye()
    deadline = process_time() + 420
    token_data = closure.raw_rows(pairs, closed, bodies, physical)
    try:
        result = experiment(pairs, closed, regmap, token_data, deadline)
    except TimeoutError as cap:
        result = {"status": "CAP", "stage": str(cap)}
    result.update(tiny=control, controls=plants, atlas_sha256=main.digest(atlas),
                  input_sha256={path: main.digest(data) for path, data in raw.items()},
                  code_sha256=main.digest(main.Path(__file__).read_bytes()), cpu_s=process_time() - start)
    main.dump("dwell.json", result)
    print(f"dwell: {result['status']}; {result['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    run()
