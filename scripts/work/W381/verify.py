"""Independently replay original-cell certificates and audit them against oracles."""

import argparse
import csv
import json
import random
import resource
from collections import Counter
from copy import deepcopy
from itertools import permutations, product
from pathlib import Path
from time import process_time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W381"
PANELS = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]


def read_csv():
    raw = {name: {} for name in PANELS}
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as records:
        for item in csv.DictReader(records):
            name, idx = item["message"], int(item["index"])
            assert idx not in raw[name]
            glyph = int(item["digits_base5"], 5)
            assert glyph == int(item["value"])
            raw[name][idx] = (int(item["row_pair"]), glyph)

    panels = []
    for name in PANELS:
        indexed = raw[name]
        assert sorted(indexed) == list(range(len(indexed)))
        per_row = {}
        for idx in range(1, len(indexed)):
            row, glyph = indexed[idx]
            per_row.setdefault(row, []).append(glyph)
        assert list(per_row) == list(range(len(per_row)))
        panels.append(tuple(tuple(word) for word in per_row.values()))
    assert tuple(map(len, bodies_of(panels))) == (98, 102, 117, 101, 136, 123, 118, 119, 113)
    return tuple(panels)


def bodies_of(panels):
    return tuple(sum(panel, ()) for panel in panels)


def rows_of(panels):
    return sum(tuple(panels), ())


def comparisons(segments):
    return [(seg, j, glyphs[j], glyphs[j + 1]) for seg, glyphs in enumerate(segments)
            for j in range(len(glyphs) - 1)]


def vertex_pair(edge, mask):
    variable, offset, first, second = edge
    expect_ascent = (mask & (2 ** variable) != 0) == (offset % 2 == 0)
    return (first, second) if expect_ascent else (second, first)


def check_cycle(cycle, edges, mask):
    assert cycle and len(set(cycle)) == len(cycle)
    assert all(0 <= j < len(edges) for j in cycle)
    directed = [vertex_pair(edges[j], mask) for j in cycle]
    incoming, outgoing = zip(*directed)
    assert len(set(incoming)) == len(directed)
    assert outgoing == incoming[1:] + incoming[:1]


def check_order(order, segments, labels, mask=None):
    assert len(order) == len(labels) and set(order) == set(labels)
    rank = {label: i for i, label in enumerate(order)}
    for variable, word in enumerate(segments):
        if len(word) < 2:
            continue
        up = rank[word[0]] < rank[word[1]] if mask is None else bool(mask & 2 ** variable)
        for i in range(len(word) - 1):
            first, second = rank[word[i]], rank[word[i + 1]]
            assert (first < second) if up else (first > second)
            up = not up


def check_uninterrupted(result, segments, labels):
    edges = comparisons(segments)
    assert len(result["decisions"]) == 2 ** len(segments)
    feasible = 0
    for mask, row in enumerate(result["decisions"]):
        if "order" in row:
            assert set(row) == {"order"}
            check_order(row["order"], segments, labels, mask)
            feasible += 1
        else:
            assert set(row) == {"cycle"}
            check_cycle(row["cycle"], edges, mask)
    assert feasible == result["feasible"]
    return feasible


def check_lazy(result, segments, labels):
    edges = comparisons(segments)
    banned_assignments = []
    for record in result["cycles"]:
        cycle, support, values = (record[k] for k in ("edges", "support", "prohibited"))
        check_cycle(cycle, edges, values)
        variables = {edges[j][0] for j in cycle}
        assert support == sum(2 ** var for var in variables)
        assert 0 <= values <= support and support & values == values
        banned_assignments.append({var: (values // 2 ** var) % 2 for var in variables})

    if result["status"] == "feasible":
        assert 0 <= result["mask"] < 2 ** len(segments)
        check_order(result["order"], segments, labels, result["mask"])
        return 0

    assert result["status"] == "excluded"

    def cover(node, path):
        if isinstance(node, int):
            assert 0 <= node < len(banned_assignments)
            assert banned_assignments[node].items() <= path.items()
            return 2 ** (len(segments) - len(path))
        var, no, yes = node
        assert 0 <= var < len(segments) and var not in path
        return cover(no, {**path, var: 0}) + cover(yes, {**path, var: 1})

    covered = cover(result["proof"], {})
    assert covered == 2 ** len(segments)
    return covered


def bit_columns(count):
    return [sum(2 ** mask for mask in range(2 ** count) if mask & (2 ** seg)) for seg in range(count)]


def count_by_closure(segments, labels, columns):
    """Eliminate opposed pairs as bitsets, then test reachability of each remainder."""
    domain = (1 << (1 << len(segments))) - 1
    first_occurrence = {}
    possible = domain
    for seg, offset, left, right in comparisons(segments):
        if left == right:
            return 0, 0
        up_column = columns[seg]
        if bool(offset % 2) != (left > right):
            up_column ^= domain
        pair = tuple(sorted((left, right)))
        if pair in first_occurrence:
            possible &= domain ^ (first_occurrence[pair] ^ up_column)
            if not possible:
                return 0, 0
        else:
            first_occurrence[pair] = up_column

    rank = {label: index for index, label in enumerate(labels)}
    feasible, checked = 0, 0
    while possible:
        mask_as_bit = possible & -possible
        possible ^= mask_as_bit
        checked += 1
        reachable = [0] * len(labels)
        for (low, high), upward in first_occurrence.items():
            source, dest = (low, high) if upward & mask_as_bit else (high, low)
            reachable[rank[source]] |= 1 << rank[dest]
        for j, targets in enumerate(reachable):
            for k, reach in enumerate(reachable):
                if reach & (1 << j):
                    reachable[k] |= targets
        feasible += all(not reach & 2 ** k for k, reach in enumerate(reachable))
    return feasible, checked


def regenerate_null(bodies, number):
    rng = random.Random(f"W381|body-null|{number}")
    shuffled, counts = [], []
    for word in bodies:
        for count in range(1, 100_001):
            trial = list(word)
            rng.shuffle(trial)
            if sum(a == b for a, b in zip(trial[:-1], trial[1:])) == 0:
                assert Counter(trial) == Counter(word)
                shuffled.append(tuple(trial))
                counts.append(count)
                break
        else:
            raise AssertionError("could not regenerate null")
    return shuffled, counts


def verify_sorted(panels):
    logged = json.loads((OUT / "sorted.json").read_text())
    assert logged["row_lengths"] == [list(map(len, panel)) for panel in panels]
    for key, segments in (("body", bodies_of(panels)), ("row", rows_of(panels))):
        for word, row in zip(segments, logged[key]):
            deltas = [end - start for start, end in zip(word[:-1], word[1:])]
            assert row["ascents"] == sum(delta > 0 for delta in deltas)
            assert row["descents"] == sum(delta < 0 for delta in deltas)
            assert row["ties"] == deltas.count(0)
            failed = [j for j, (a, b) in enumerate(zip(deltas[:-1], deltas[1:])) if a * b >= 0]
            assert row["triples"] == max(0, len(word) - 2)
            assert row["failed_triples"] == len(failed)
            assert row["first_failed_triple"] == (failed[0] if failed else None)
            matches = sum(delta > 0 for delta in deltas[::2]) + sum(delta < 0 for delta in deltas[1::2])
            assert 0 not in deltas
            assert row["best_edge_errors"] == min(matches, len(deltas) - matches)


def corruptions(eye, positive, bodies, rows, planted_bodies, labels):
    def rejected(check, *args):
        try:
            check(*args)
        except AssertionError:
            return 1
        raise AssertionError("corrupted certificate accepted")

    bad = deepcopy(eye["uninterrupted"])
    bad["decisions"].pop()
    failures = rejected(check_uninterrupted, bad, bodies, labels)

    bad = deepcopy(eye["uninterrupted"])
    cycle = next(record["cycle"] for record in bad["decisions"] if "cycle" in record)
    cycle[1] = cycle[0]
    failures += rejected(check_uninterrupted, bad, bodies, labels)

    bad = deepcopy(eye["row"])
    clause = next(record for record in bad["cycles"] if bin(record["support"]).count("1") == 2)
    clause["prohibited"] ^= clause["support"] & -clause["support"]
    failures += rejected(check_lazy, bad, rows, labels)

    bad = deepcopy(eye["row"])
    bad["proof"] = bad["proof"][1]
    failures += rejected(check_lazy, bad, rows, labels)

    bad = deepcopy(positive)
    order = next(record["order"] for record in bad["decisions"] if "order" in record)
    order.reverse()
    failures += rejected(check_uninterrupted, bad, planted_bodies, labels)
    return failures


def big():
    from zigzag import plant

    panels = read_csv()
    bodies, rows = bodies_of(panels), rows_of(panels)
    labels = sorted(set(sum(bodies, ())))
    columns = bit_columns(len(bodies))
    verify_sorted(panels)
    certificates = json.loads((OUT / "certificates.json").read_text())
    eye = certificates["eye"]
    eye_count = check_uninterrupted(eye["uninterrupted"], bodies, labels)
    eye_covered = check_lazy(eye["row"], rows, labels)
    eye_oracle, eye_closures = count_by_closure(bodies, labels, columns)
    assert eye_oracle == eye_count
    odd = ((0, 1, 3, 4, 1, 2, 3, 4, 2, 0),)
    assert check_uninterrupted(certificates["odd"], odd, range(5)) == 0
    assert count_by_closure(odd, range(5), bit_columns(1)) == (0, 2)
    plant_closures = []
    faults_rejected = 0
    for archived in certificates["plants"]:
        is_restart, number = archived["restart"], archived["number"]
        planted, order = plant(panels, labels, is_restart, number)
        assert archived["planted_order"] == order
        reference = rows_of(planted) if is_restart else bodies_of(planted)
        check_order(order, reference, labels)
        control_bodies, control_rows = bodies_of(planted), rows_of(planted)
        oracle, closure_count = count_by_closure(control_bodies, labels, columns)
        plant_closures.append(closure_count)
        assert check_uninterrupted(archived["uninterrupted"], control_bodies, labels) == oracle
        assert bool(oracle) == (not is_restart)
        assert archived["row"]["status"] == "feasible"
        check_lazy(archived["row"], control_rows, labels)
        if not is_restart and number == 0:
            faults_rejected = corruptions(eye, archived["uninterrupted"], bodies, rows, control_bodies, labels)
    draws = json.loads((OUT / "nulls.json").read_text())["draws"]
    assert [row["number"] for row in draws] == list(range(199))
    null_closures = 0
    for archived in draws:
        shuffled, attempts = regenerate_null(bodies, archived["number"])
        assert archived["attempts"] == attempts
        oracle, closure_count = count_by_closure(shuffled, labels, columns)
        null_closures += closure_count
        assert archived["feasible"] == oracle
    return {"fixed_diagnostics_replayed": True, "eye_body_masks_replayed": len(eye["uninterrupted"]["decisions"]),
            "eye_row_assignments_covered": eye_covered, "eye_closure_graphs": eye_closures,
            "plants_replayed": len(certificates["plants"]), "plant_closure_graphs": plant_closures,
            "nulls_replayed": len(draws), "null_closure_graphs": null_closures, "odd_starts_replayed": 2,
            "faults_rejected": faults_rejected}


def tiny_oracle():
    from zigzag import compile_edges, graph_decision, tiny

    labels = tuple(range(5))
    orders = list(permutations(labels))
    rank_maps = [dict(zip(order, labels)) for order in orders]

    def orientations(word):
        for rank in rank_maps:
            signs = [((rank[a] > rank[b]) - (rank[a] < rank[b])) for a, b in zip(word[:-1], word[1:])]
            yield signs

    def alternating(signs):
        return not signs or (signs[0] != 0 and all(a == -b for a, b in zip(signs, signs[1:])))

    archived = json.loads((OUT / "tiny.json").read_text())["rows"]
    by_length = []
    results = tiny()
    for length in range(1, 7):
        counts = {"length": length, "continuous_cases": 0, "continuous_sat": 0,
                  "restart_cases": 0, "restart_sat": 0, "restart_rescues": 0}
        for word in product(labels, repeat=length):
            legal = False
            split_legal = set()
            for signs in orientations(word):
                legal |= alternating(signs)
                for position in range(1, length):
                    if alternating(signs[:position - 1]) and alternating(signs[position:]):
                        split_legal.add(position)
            whole = (word,)
            for mask in (0, 1):
                order, cycle = graph_decision(compile_edges(whole), labels, mask)
                assert (order is not None) == legal
                if order is not None:
                    check_order(order, whole, labels, mask)
                else:
                    check_cycle(cycle, comparisons(whole), mask)
            counts["continuous_cases"] += 1
            counts["continuous_sat"] += legal
            for split in range(1, length):
                state, result = next(results)
                assert state == (word, split)
                passes = split in split_legal
                assert (result["status"] == "feasible") == passes
                check_lazy(result, (word[:split], word[split:]), labels)
                counts["restart_cases"] += 1
                counts["restart_sat"] += passes
                counts["restart_rescues"] += passes and not legal
        by_length.append(counts)
    state, compiled = next(results)
    assert state is None and by_length == compiled == archived
    return by_length


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("big", "tiny"))
    parser.add_argument("--cpu-cap", type=int, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (args.cpu_cap, args.cpu_cap))
    started = process_time()
    report = big() if args.stage == "big" else tiny_oracle()
    receipt = {"report": report, "cpu_seconds": process_time() - started}
    (OUT / f"verify_{args.stage}.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
    print(receipt)


if __name__ == "__main__":
    main()
