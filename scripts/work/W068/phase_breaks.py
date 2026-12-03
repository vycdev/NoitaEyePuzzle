"""Finite prefix certificates for half-clean and one-phase-flip relaxations."""

import argparse
from collections import Counter
import gzip
import hashlib
from itertools import combinations_with_replacement, product
import json
import random
import time

from replay import clusters
from screen import ROOT, SEED, read_input, save, utc

BULK = ROOT / "generated/work_W068"
CAP_SECONDS = 300
SINGLE_BLOCKS = {"half": 2, "third": 3, "cleanquarter": 4}
QUARTER_PAIRS = tuple(combinations_with_replacement(range(4), 2))


def arity_for(menu):
    if menu in SINGLE_BLOCKS:
        return 2 * SINGLE_BLOCKS[menu]
    return 8 if menu == "quarter" else 2 * len(QUARTER_PAIRS)


class RollbackGraph:
    def __init__(self, labels):
        n = len(labels)
        self.indices = {label: index for index, label in enumerate(labels)}
        self.n = n
        self.parent = list(range(2 * n))
        self.size = [1] * (2 * n)
        self.history = []

    def root(self, index):
        while self.parent[index] != index:
            index = self.parent[index]
        return index

    def connect(self, a, b):
        left = self.root(self.n + self.indices[a])
        right = self.root(self.indices[b])
        if left == right:
            return
        if self.size[left] < self.size[right]:
            left, right = right, left
        self.history.append((left, right))
        self.parent[right] = left
        self.size[left] += self.size[right]

    def revert(self, checkpoint):
        while len(self.history) > checkpoint:
            left, right = self.history.pop()
            self.parent[right] = right
            self.size[left] -= self.size[right]

    def biggest(self):
        signatures = Counter((self.root(i), self.root(self.n + i)) for i in range(self.n))
        return max(signatures.values())


def retained_positions(length, menu, choice):
    division, phase = divmod(choice, 2)
    if menu in SINGLE_BLOCKS:
        blocks = SINGLE_BLOCKS[menu]
        lo, hi = division * length // blocks, (division + 1) * length // blocks
        return [cell for cell in range(lo, hi) if (cell + phase) % 2]
    if menu == "twoquarter":
        first, second = QUARTER_PAIRS[division]
        retained = []
        for quarter in range(4):
            if quarter in (first, second):
                continue
            shifts = int(quarter > first) + int(quarter > second)
            lo, hi = quarter * length // 4, (quarter + 1) * length // 4
            retained.extend(cell for cell in range(lo, hi) if (cell + phase + shifts) % 2)
        return retained
    lo, hi = division * length // 4, (division + 1) * length // 4
    return ([cell for cell in range(lo) if (cell + phase) % 2]
            + [cell for cell in range(hi, length) if (cell + phase + 1) % 2])


def physical_positions(edge_count, menu, code):
    """Independent edge selection from explicit intervals and parity tests."""
    buckets = SINGLE_BLOCKS.get(menu, 4)
    cuts = [(edge_count * i) // buckets for i in range(1, buckets)]
    selected = code >> 1
    starts_double = bool(code & 1)
    if menu == "twoquarter":
        pairs = [(i, j) for i in range(buckets) for j in range(i, buckets)]
        a, b = pairs[selected]
    for t in range(edge_count):
        region = sum(t >= stop for stop in cuts)
        starts_here = starts_double != bool(t & 1)
        if menu in SINGLE_BLOCKS:
            if selected == region and starts_here:
                yield t
        elif menu == "twoquarter":
            if region not in (a, b) and starts_here != (a < region < b):
                yield t
        elif (region < selected and starts_here) or (region > selected and not starts_here):
            yield t


def exhaustive_coverage(menus):
    count = 0
    for length in range(1, 13):
        for menu in menus:
            arity = arity_for(menu)
            sets = []
            for choice in range(arity):
                positions = retained_positions(length, menu, choice)
                assert positions == list(physical_positions(length, menu, choice))
                sets.append(set(positions))
            max_flips = {"third": 2, "cleanquarter": 3, "twoquarter": 2}.get(menu, 1)
            for start in range(2):
                for flips in combinations_with_replacement(range(length + 1), max_flips):
                    true = {t for t in range(length) if (t + start + sum(t >= flip for flip in flips)) % 2}
                    assert any(positions <= true for positions in sets), (menu, length, start, flips)
                    count += 1
    return count


def search(bodies, labels, menu, threshold, deadline, emit):
    arity = arity_for(menu)
    options = [[[(body[i], body[i + 1]) for i in retained_positions(len(body) - 1, menu, choice)]
                for choice in range(arity)] for body in bodies]
    graph = RollbackGraph(labels)
    visited = 0

    def visit(prefix, edges):
        nonlocal visited
        visited += 1
        depth = len(prefix)
        if time.perf_counter() >= deadline:
            emit(prefix, None, "cap")
            return
        if depth == len(bodies) or edges >= 2 * threshold - 1:
            largest = graph.biggest()
            if largest >= threshold:
                emit(prefix, largest, "reject")
                return
            if depth == len(bodies):
                emit(prefix, largest, "leaf")
                return
        checkpoint = len(graph.history)
        for choice, pairs in enumerate(options[depth]):
            for a, b in pairs:
                graph.connect(a, b)
            visit(prefix + (choice,), edges + len(pairs))
            graph.revert(checkpoint)

    visit((), 0)
    return visited


def physical_graphs(bodies, labels, menu):
    n = len(labels)
    index = {label: offset for offset, label in enumerate(labels)}
    arity = arity_for(menu)
    return [[[(n + index[body[t]], index[body[t + 1]])
              for t in physical_positions(len(body) - 1, menu, choice)]
             for choice in range(arity)] for body in bodies]


def physical_cohort(physical, labels, prefix):
    n = len(labels)
    graph = [[] for _ in range(2 * n)]
    for options, choice in zip(physical, prefix):
        for tail, head in options[choice]:
            graph[tail].append(head)
            graph[head].append(tail)
    membership = clusters(graph)
    groups = {}
    for index, label in enumerate(labels):
        groups.setdefault((membership[index], membership[index + n]), []).append(label)
    return max(groups.values(), key=len)


def verify_records(physical, labels, menu, threshold, records):
    arity = arity_for(menu)
    histogram, depths, covered_choices = Counter(), Counter(), Counter()
    covered_through = 0
    weakest = None
    reused = None
    for prefix, largest, outcome in records:
        prefix_index = 0
        for choice in prefix:
            assert 0 <= choice < arity
            prefix_index = arity * prefix_index + choice
        span = arity ** (len(physical) - len(prefix))
        assert prefix_index * span == covered_through, (prefix, span, covered_through)
        covered_through += span
        depths[len(prefix)] += 1
        covered_choices[outcome] += span
        if outcome == "cap":
            assert largest is None
            continue
        cohort = physical_cohort(physical, labels, prefix)
        assert len(cohort) == largest, (menu, prefix, largest, cohort)
        if outcome == "reject":
            assert largest >= threshold
            histogram["width5_rejected"] += span
            candidate = {"prefix": prefix, "cohort": cohort, "span": span}
            if weakest is None or largest < len(weakest["cohort"]):
                weakest = candidate
            if reused is None or span > reused["span"]:
                reused = candidate
        else:
            assert outcome == "leaf" and len(prefix) == len(physical) and largest < threshold
            histogram[f"width5_unresolved_cohort_size_{largest}"] += span
        if largest >= 2:
            histogram["width3_4_rejected"] += span
    assert covered_through == arity ** len(physical)
    return {"complete_choices": covered_through, "covered_by_terminal_type": covered_choices,
            "terminal_counts_by_depth": depths, "conclusions": histogram,
            "smallest_certified_cohort": weakest, "largest_reused_prefix": reused}


def controls(menus):
    membership_cover = exhaustive_coverage(menus)
    rng = random.Random(SEED + 1)
    labels = tuple(range(4))
    trials = 0
    for _ in range(8):
        bodies = [tuple(rng.choice(labels) for _ in range(9)) for _ in range(3)]
        for menu in menus:
            arity = arity_for(menu)
            records = []
            search(bodies, labels, menu, 3, float("inf"), lambda *row: records.append(row))
            graphs = physical_graphs(bodies, labels, menu)
            checked = verify_records(graphs, labels, menu, 3, records)
            direct = sum(len(physical_cohort(graphs, labels, phases)) >= 3
                         for phases in product(range(arity), repeat=3))
            assert checked["covered_by_terminal_type"]["reject"] == direct
            trials += arity ** 3
    # Edges are oriented from a tail vertex to a head vertex.
    connected = [[[(4, 1), (4, 2), (4, 3), (5, 0), (6, 0), (7, 0), (5, 2)]]]
    disconnected = [[connected[0][0][:-1]]]
    assert len(physical_cohort(connected, labels, (0,))) == 4
    assert len(physical_cohort(disconnected, labels, (0,))) == 3
    return {"schedule_inclusion_cases": membership_cover, "pruned_vs_exhaustive_choices": trials,
            "manual_graphs": 2, "tiny_seed": SEED + 1}


def file_records(path):
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            yield json.loads(line)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("one", "multiple"), nargs="?", default="one")
    stage = parser.parse_args().stage
    menus = ("half", "quarter") if stage == "one" else ("third", "twoquarter", "cleanquarter")
    start = utc()
    wall = time.perf_counter()
    control_report = controls(menus)
    bodies, physical = read_input()
    labels = tuple(range(83))
    results = {}
    for menu in menus:
        if menu == "twoquarter" and results["third"]["conclusions"]["width5_rejected"] == results["third"]["complete_choices"]:
            continue
        if menu == "cleanquarter" and "twoquarter" in results:
            continue
        filename = BULK / f"phase_{menu}_terminals.jsonl.gz"
        begin = time.perf_counter()
        with filename.open("xb") as raw:
            with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as compressed:
                def emit(*row):
                    compressed.write((json.dumps(row, separators=(",", ":")) + "\n").encode("utf-8"))

                visited = search(bodies, labels, menu, 31, begin + CAP_SECONDS, emit)
        search_time = time.perf_counter() - begin
        independently_checked = verify_records(physical_graphs(physical, labels, menu), labels, menu, 31,
                                               file_records(filename))
        result = {"visited_prefixes": visited, "search_seconds": search_time,
                  "search_plus_replay_seconds": time.perf_counter() - begin,
                  "terminal_receipt": {"file": str(filename.relative_to(ROOT)),
                                       "bytes": filename.stat().st_size,
                                       "sha256": hashlib.sha256(filename.read_bytes()).hexdigest()},
                  **independently_checked}
        results[menu] = result
        print(json.dumps({menu: result}, sort_keys=True), flush=True)
        if stage == "one" and result["conclusions"]["width5_rejected"] == result["complete_choices"]:
            break
    name = "phase_breaks.json" if stage == "one" else "multiple_phase_breaks.json"
    save(name, {"start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - wall,
                "search_cap_seconds_per_menu": CAP_SECONDS, "controls": control_report, "results": results})


if __name__ == "__main__":
    main()
