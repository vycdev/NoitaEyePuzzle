"""Count whole-window subsets allowed by the universal two-bank invariant."""

from collections import Counter
import itertools
from math import comb
from random import Random
import re
from time import perf_counter, process_time

import physical
from run import (
    ATLAS, LENGTHS, NAMES, RANKS, RESULT, SHORT_NAMES, json_bytes, load_corpus, load_passages,
    now, settings,
)


class Components:
    """Union by size with snapshots for the window-subset traversal."""

    def __init__(self, size):
        self.parents = [-1] * size
        self.changes = []

    def root(self, index):
        while self.parents[index] >= 0:
            index = self.parents[index]
        return index

    def join(self, a, b):
        a, b = self.root(a), self.root(b)
        if a == b:
            return
        if self.parents[a] > self.parents[b]:
            a, b = b, a
        self.changes.append((a, b, self.parents[b]))
        self.parents[a] += self.parents[b]
        self.parents[b] = a

    def revert(self, snapshot):
        while len(self.changes) > snapshot:
            a, b, old = self.changes.pop()
            self.parents[a] -= old
            self.parents[b] = old

    def sizes(self):
        return sorted(-parent for parent in self.parents if parent < 0)


def size_allows_banks(sizes):
    if sizes[0] != 1 or sizes[-1] > 41:
        return False
    reachable = 1
    for size in sizes[1:]:
        reachable |= reachable << size
    return bool(reachable & (1 << 41))


def fast_counts(windows):
    count = len(windows)
    graph = Components(83)
    survivors = Counter()
    size_cache = {}
    visited = 0

    def visit(index, chosen):
        nonlocal visited
        if index == count:
            visited += 1
            shape = tuple(graph.sizes())
            if shape not in size_cache:
                size_cache[shape] = size_allows_banks(shape)
            survivors[chosen] += size_cache[shape]
            return
        visit(index + 1, chosen)
        snap = len(graph.changes)
        for left, right in windows[index]:
            graph.join(left, right)
        visit(index + 1, chosen + 1)
        graph.revert(snap)

    visit(0, 0)
    assert visited == 1 << count
    return survivors, {"subsets": visited, "distinct_component_size_shapes": len(size_cache)}


def graph_counts(windows):
    graph = [[] for _ in RANKS]
    for edges in windows:
        for left, right in edges:
            graph[left].append(right)
            graph[right].append(left)
    reached = set()
    sizes = []
    for rank in RANKS:
        if rank in reached:
            continue
        reached.add(rank)
        stack = [rank]
        count = 0
        while stack:
            node = stack.pop()
            count += 1
            for other in graph[node]:
                if other not in reached:
                    reached.add(other)
                    stack.append(other)
        sizes.append(count)
    return sorted(sizes)


def independently_allows_banks(windows):
    sizes = graph_counts(windows)
    if sizes[0] != 1 or sizes[-1] > 41:
        return False
    seen = {0}
    for size in sizes[1:]:
        seen |= {n + size for n in seen if n + size <= 41}
    return 41 in seen


def deduplicate_pairs(first, second):
    return tuple(sorted({tuple(sorted((x, y))) for x, y in zip(first, second) if x != y}))


def graph_from_periodic_packet(packet, passages):
    return [deduplicate_pairs(packet[left][a:a + length], packet[right][b:b + length])
            for _, left, a, right, b, length, _, _ in passages]


def independently_load_windows(messages):
    """Use literal atlas interval fields and physical rows, separately from CSV."""
    table = ATLAS.read_text(encoding="utf-8").split("## Passage table\n", 1)[1]
    table = table.split("## Context termination table", 1)[0]
    rows = [line.split("|") for line in table.splitlines() if line.startswith("| P")]
    packet = {
        label: tuple(t[-1] for t in list(physical.physical_triangles(messages[name]["rows"]))[1:])
        for label, name in zip(SHORT_NAMES, NAMES)
    }
    windows = []
    for row in rows:
        first, second = row[2].strip().split(" / ")
        parts = [re.fullmatch(r"([EW][1-5]) \[(\d+),(\d+)\)", segment).groups()
                 for segment in (first, second)]
        ranges = [packet[name][int(lo):int(hi)] for name, lo, hi in parts]
        windows.append(deduplicate_pairs(*ranges))
    assert len(windows) == 18
    return windows


def supplied_copy_controls(menu, passages):
    controls = []
    for i in range(8):
        rng = Random(126400 + i)
        chart = list(RANKS)
        rng.shuffle(chart)
        rows = physical.swapped_rows(tuple(chart))
        shifts = menu[2 * (i % 3)].shifts
        positive = []
        negative = []
        for _, _, a, _, b, length, _, _ in passages:
            plain = [rng.randrange(83) for _ in range(length)]
            first = [rows[shifts[(a + j) % len(shifts)]][x] for j, x in enumerate(plain)]
            second = [rows[shifts[(b + j) % len(shifts)]][x] for j, x in enumerate(plain)]
            perm = list(RANKS)
            rng.shuffle(perm)
            renamed = [perm[label] for label in second]
            positive.append(deduplicate_pairs(first, second))
            negative.append(deduplicate_pairs(first, renamed))

        rows_result = {"seed": 126400 + i}
        for contrast, packet in (("true_copies", positive), ("renamed_targets", negative)):
            sizes = graph_counts(packet)
            components = Components(83)
            for edges in packet:
                for left, right in edges:
                    components.join(left, right)
            assert components.sizes() == sizes
            positive_arm = independently_allows_banks(packet)
            assert positive_arm == size_allows_banks(components.sizes())
            rows_result[contrast] = {"component_sizes": sizes, "allow_banks": positive_arm}
        assert rows_result["true_copies"]["allow_banks"]
        controls.append(rows_result)
    return controls


def overlapping_controls(menu, passages):
    cuts = [0, *itertools.accumulate(LENGTHS)]
    positions = Components(cuts[-1])
    for _, left, a, right, b, length, _, _ in passages:
        for offset in range(length):
            positions.join(cuts[left] + a + offset, cuts[right] + b + offset)
    assert min(positions.sizes()) == 1

    results = []
    for i in range(8):
        seed = 126900 + i
        rng = Random(seed)
        chart = list(RANKS)
        rng.shuffle(chart)
        rows = physical.swapped_rows(tuple(chart))
        shifts = menu[2 * (i % 3)].shifts
        source = {
            index: rng.randrange(83) for index in range(cuts[-1]) if positions.root(index) == index
        }
        packet = tuple(tuple(
            rows[shifts[(index - lo) % len(shifts)]][source[positions.root(index)]]
            for index in range(lo, hi)
        ) for lo, hi in zip(cuts, cuts[1:]))

        windows = graph_from_periodic_packet(packet, passages)
        assert independently_allows_banks(windows)
        sizes = graph_counts(windows)
        assert size_allows_banks(sizes)
        results.append({
            "seed": seed, "component_sizes": sizes, "source_classes": len(source),
            "allow_banks": True,
        })
    return results


def main():
    start, wall, cpu = now(), perf_counter(), process_time()
    menu = tuple(settings())
    passages = load_passages()
    known = supplied_copy_controls(menu, passages)
    overlapping = overlapping_controls(menu, passages)
    messages, cipher = load_corpus()
    windows = graph_from_periodic_packet(cipher, passages)
    independent = independently_load_windows(messages)
    assert independent == windows
    counts, stats = fast_counts(windows)
    best = max(size for size, accepted in counts.items() if accepted)
    recount = {}
    for size in range(best, len(passages) + 1):
        checked = sum(independently_allows_banks(packet) for packet in itertools.combinations(independent, size))
        assert checked == counts[size]
        recount[size] = {"rechecked": comb(len(passages), size), "compatible": checked}
    result = {
        "start_utc": start, "genuine_and_renamed": known, "genuine_shared_geometry": overlapping,
        "subset_census": stats, "best_whole_window_count": best,
        "compatible_by_subset_size": counts, "upper_end_recount": recount,
        "full_components": graph_counts(independent),
        "distinct_nondirected_nontrivial_arrows": len(set().union(*map(set, independent))),
    }
    result["end_utc"] = now()
    result["wall_seconds"] = perf_counter() - wall
    result["cpu_seconds"] = process_time() - cpu
    (RESULT / "banks.json").write_bytes(json_bytes(result))


if __name__ == "__main__":
    main()
