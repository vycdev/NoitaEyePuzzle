"""Minimum atlas-row omissions to permit a nominated common fixed pool."""

import argparse
from itertools import combinations, product
import json
import random
import resource
import time

from screen import (ANCHOR, RESULTS, SIZE, all_permutations, group, incidences,
                    literal_oracle, oracle_masks, save, utc)
from screen import eyes
from stationary import (complete_maps, graph_model, labels, maximal, popcount,
                        replay_maps, row_masks)

SEED = 2026120432203
CAP = 240


def trim_witness(mask, need, required):
    assert mask & required == required
    output = required
    for v in labels(mask & ~required):
        if popcount(output) == need:
            break
        output |= 1 << v
    assert popcount(output) == need
    return output


def threshold_clique(mask, clash, need, tick, counters):
    """Minimum requested independent-set size by complete colored branching."""
    if need == 0:
        return 0
    if popcount(mask) < need:
        return None

    def greedy(available, k):
        out = 0
        remaining = available
        while remaining:
            v = min(labels(remaining), key=lambda x: (popcount(clash[x] & remaining), x))
            bit = 1 << v
            out |= bit
            k -= 1
            if not k:
                return out
            remaining &= ~(bit | clash[v])
            if popcount(remaining) < k:
                return None
        return None

    quick = greedy(mask, need)
    if quick is not None:
        counters["greedy_witnesses"] += 1
        return quick

    def search(available, k):
        counters["clique_nodes"] += 1
        tick()
        if k == 1:
            return available & -available or None
        if popcount(available) < k:
            return None
        # A color class in the compatibility graph is a clique in the clash graph.
        left = available
        ordered = []
        color = 0
        while left:
            color += 1
            pool = left
            while pool:
                v = (pool & -pool).bit_length() - 1
                bit = 1 << v
                left ^= bit
                ordered.append((color, v, bit))
                pool &= clash[v]
        for bound, v, bit in reversed(ordered):
            if bound < k:
                return None
            deeper = search(available & ~(clash[v] | bit), k - 1)
            if deeper is not None:
                return deeper | bit
            available ^= bit
        return None

    return search(mask, need)


class GraphFrontier:
    def __init__(self, rows, size, budget, anchor, tick):
        self.size = size
        self.required = 0 if anchor is None else 1 << anchor
        self.anchor = anchor
        self.tick = tick
        self.counters = {"tests": 0, "upper_prunes": 0, "greedy_witnesses": 0,
                         "clique_nodes": 0}
        self.local = [graph_model([r], size, budget)[:2] for r in rows]

    def solve(self, selected, need):
        self.counters["tests"] += 1
        self.tick()
        if need > self.size:
            return None
        possible = (1 << self.size) - 1
        required = self.required
        for i in selected:
            allowed, clash = self.local[i]
            possible &= allowed
            if required:
                possible &= ~clash[self.anchor]
            if possible & required != required or popcount(possible) < need:
                self.counters["upper_prunes"] += 1
                return None
        possible &= ~required
        graph = [0] * self.size
        for v in labels(possible):
            for i in selected:
                graph[v] |= self.local[i][1][v]
        chosen = threshold_clique(possible, graph, need - bool(required), self.tick, self.counters)
        return None if chosen is None else chosen | required


class MaskFrontier:
    def __init__(self, rows, size, budget, anchor, tick):
        self.required = 0 if anchor is None else 1 << anchor
        self.size = size
        self.tick = tick
        self.counters = {"tests": 0, "nodes": 0, "root_prunes": 0, "union_prunes": 0}
        self.local = []
        self.unions = []
        for row in rows:
            choices = tuple(m for m in row_masks(row, size, budget)
                            if m & self.required == self.required)
            union = 0
            for m in choices:
                union |= m
            self.local.append(choices)
            self.unions.append(union)

    def solve(self, selected, need):
        self.counters["tests"] += 1
        self.tick()
        root = (1 << self.size) - 1
        for i in selected:
            root &= self.unions[i]
            if popcount(root) < need:
                self.counters["root_prunes"] += 1
                return None
        seen = set()

        def recurse(mask, remaining):
            self.tick()
            self.counters["nodes"] += 1
            if popcount(mask) < need:
                return None
            state = (mask, remaining)
            if state in seen:
                return None
            pivot, choices, rank = None, (), None
            active = []
            union_bound = mask
            for i in remaining:
                projected = [m & mask for m in self.local[i]]
                if mask in projected:
                    continue
                options = maximal(p for p in projected if popcount(p) >= need)
                if not options:
                    return None
                union = 0
                for m in options:
                    union |= m
                union_bound &= union
                if popcount(union_bound) < need:
                    self.counters["union_prunes"] += 1
                    return None
                active.append(i)
                score = (len(options), popcount(options[0]), i)
                if rank is None or score < rank:
                    pivot, choices, rank = i, options, score
            if pivot is None:
                if mask & self.required != self.required:
                    return None
                return trim_witness(mask, need, self.required)
            if union_bound != mask:
                return recurse(union_bound, tuple(active))
            rest = tuple(i for i in active if i != pivot)
            for option in choices:
                result = recurse(option, rest)
                if result is not None:
                    return result
            seen.add(state)
            return None

        return recurse(root, tuple(selected))


def retained_mask(selected):
    return sum(1 << i for i in selected)


def audit_pool(rows, selected, pool, budget, anchor, size, need):
    fixed = set(labels(pool))
    assert len(fixed) == need
    assert anchor is None or anchor in fixed
    for i in selected:
        assert sum(x != y and (x in fixed or y in fixed)
                   for _, x, y in rows[i]) <= budget
    assert all(0 <= x < size for x in fixed)


def tiny_checks():
    rng = random.Random(SEED)
    counts = {"packets": 48, "subsets": 0, "grades": 0}
    for case in range(48):
        size = 2 + case % 6
        count = 1 + case % 5
        rows = []
        for _ in range(count):
            n = rng.randrange(size + 1)
            arrows = list(zip(rng.sample(range(size), n), rng.sample(range(size), n)))
            rows.append(incidences(arrow for arrow in arrows for _ in range(rng.randint(1, 3))))
        perms = all_permutations(size)
        counts["subsets"] += 1 << count
        for budget, anchor in product((0, 1), (None, 0)):
            primary = GraphFrontier(rows, size, budget, anchor, lambda: None)
            verifier = MaskFrontier(rows, size, budget, anchor, lambda: None)
            local = [oracle_masks(row, perms, budget) for row in rows]
            for mask in range(1 << count):
                selected = tuple(labels(mask))
                available = [local[i] for i in selected] or [{(1 << size) - 1}]
                capacity = literal_oracle(available, size, anchor)
                for need in (2, 3):
                    expected = capacity is not None and capacity >= need
                    a = primary.solve(selected, need)
                    b = verifier.solve(selected, need)
                    assert (a is not None) == (b is not None) == expected
                    if expected:
                        for pool in (a, b):
                            audit_pool(rows, selected, pool, budget, anchor, size, need)
                    counts["grades"] += 1
    return counts


def threshold(rows, physical_rows, budget, anchor, need, tick):
    count = len(rows)
    primary = GraphFrontier(rows, SIZE, budget, anchor, tick)
    verifier = MaskFrontier(physical_rows, SIZE, budget, anchor, tick)
    layers = []
    survivors = {}
    for kept in range(count, -1, -1):
        tested = 0
        for selected in combinations(range(count), kept):
            result = primary.solve(selected, need)
            tested += 1
            if result is not None:
                survivors[retained_mask(selected)] = list(labels(result))
                audit_pool(physical_rows, selected, result, budget, anchor, SIZE, need)
        layers.append([kept, tested, len(survivors)])
        if survivors:
            break
    assert survivors
    replayed = {}
    for level in range(kept, min(count, kept + 1) + 1):
        wins = 0
        for selected in combinations(range(count), level):
            mask = retained_mask(selected)
            outcome = verifier.solve(selected, need)
            expected = mask in survivors
            assert (outcome is not None) == expected
            if expected:
                audit_pool(physical_rows, selected, outcome, budget, anchor, SIZE, need)
                wins += 1
        replayed[level] = wins
    mask, fixed = next(iter(survivors.items()))
    retained = list(labels(mask))
    pool = sum(1 << v for v in fixed)
    subset = [rows[i] for i in retained]
    replay = [physical_rows[i] for i in retained]
    budgets = [budget] * len(subset)
    maps, removed = complete_maps(subset, SIZE, pool, budgets)
    replay_maps(replay, SIZE, pool, budgets, maps, removed)
    return {"kept": kept, "omitted": count - kept, "primary_layers": layers,
            "replay_passes_by_level": replayed, "primary": primary.counters,
            "replay": verifier.counters, "maximizers": survivors,
            "representative": {"retained_row_mask": mask, "pool": fixed,
                               "permutations": maps, "removed_offsets": removed}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    parser.add_argument("--trim", choices=(0, 4), type=int)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP + 1))
    start_cpu = time.process_time()
    start = utc()
    if args.phase == "qualify":
        counts = tiny_checks()
        save("frontier_qualification.json", {"counts": counts, "seed": SEED,
             "start_utc": start, "end_utc": utc(), "cpu_s": time.process_time() - start_cpu})
        print(counts, flush=True)
        return

    assert args.trim is not None
    assert json.loads((RESULTS / "frontier_qualification.json").read_text())["counts"]["packets"] == 48
    passages, arrows, physical, _ = eyes()
    rows = group(passages, arrows, args.trim)
    physical_rows = group(passages, physical, args.trim)
    receipt = {"start_utc": start, "cases": {}, "trim_per_end": args.trim, "status": "RUNNING"}

    def tick():
        if time.process_time() - start_cpu >= CAP - 1:
            raise TimeoutError("aggregate CPU cap")

    try:
        for budget, anchor, need in product((0, 1), (None, ANCHOR), (27, 30)):
            key = f"{budget}_{'anchor' if anchor is not None else 'free'}_{need}"
            case = threshold(rows, physical_rows, budget, anchor, need, tick)
            receipt["cases"][key] = case
            print(key, case["kept"], len(case["maximizers"]), flush=True)
        receipt["status"] = "COMPLETE"
    except TimeoutError:
        receipt["status"] = "UNKNOWN"
    receipt["end_utc"] = utc()
    receipt["cpu_s"] = time.process_time() - start_cpu
    save(f"frontier_trim{args.trim}.json", receipt)


if __name__ == "__main__":
    main()
