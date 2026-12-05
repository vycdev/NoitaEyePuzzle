"""Adjacency-level replays for the omission thresholds left open by the first sweep."""

import argparse
from itertools import combinations, product
import json
import random
import resource
import time

from frontier import (GraphFrontier, MaskFrontier, audit_pool, retained_mask, threshold_clique)
from screen import (ANCHOR, RESULTS, SIZE, all_permutations, eyes, group, incidences,
                    literal_oracle, oracle_masks, save, utc)
from stationary import (complete_maps, labels, popcount, replay_maps, row_masks)

CAP = 125
TINY_SEED = 2026120432209
ORDER_SEED = 2026120432210


class ProjectedFrontier(GraphFrontier):
    def __init__(self, rows, size, budget, anchor, tick):
        super().__init__(rows, size, budget, anchor, tick)
        self.options = [tuple(m for m in row_masks(row, size, budget)
                              if m & self.required == self.required) for row in rows]
        self.cache = {}

    def solve(self, selected, need):
        self.tick()
        key = (retained_mask(selected), need)
        if key in self.cache:
            return self.cache[key]
        self.counters["tests"] += 1
        result = self.project_then_branch(selected, need)
        self.cache[key] = result
        return result

    def project_then_branch(self, selected, need):
        possible = (1 << self.size) - 1
        for row in selected:
            allowable, clash = self.local[row]
            possible &= allowable
            if self.anchor is not None:
                possible &= ~clash[self.anchor]
            if popcount(possible) < need or possible & self.required != self.required:
                self.counters["upper_prunes"] += 1
                return None
        while True:
            previous = possible
            for row in selected:
                support = 0
                for template in self.options[row]:
                    b = template & possible
                    if popcount(b) >= need:
                        support |= b
                if popcount(support) < need or support & self.required != self.required:
                    self.counters["upper_prunes"] += 1
                    return None
                possible = support
            if possible == previous:
                break
        possible &= ~self.required
        graph = [0] * self.size
        for v in labels(possible):
            for i in selected:
                graph[v] |= self.local[i][1][v]
        picked = threshold_clique(possible, graph, need - bool(self.required), self.tick,
                                  self.counters)
        return None if picked is None else picked | self.required


def run_level(rows, verifier, size, need, anchor, budget, found, threshold, upper):
    proof = {}
    for kept in (threshold, upper):
        if kept > len(rows):
            continue
        tests, positives = 0, 0
        for selected in combinations(range(len(rows)), kept):
            expected = retained_mask(selected) in found
            answer = verifier.solve(selected, need)
            assert (answer is not None) == expected
            if expected:
                audit_pool(rows, selected, answer, budget, anchor, size, need)
                positives += 1
            tests += 1
        proof[kept] = [tests, positives]
    return proof


def optimized(rows, physical_rows, size, budget, anchor, need, seed_pool, order_seed, tick):
    primary = ProjectedFrontier(rows, size, budget, anchor, tick)
    verifier = MaskFrontier(physical_rows, size, budget, anchor, tick)
    count = len(rows)
    seed_rows = tuple(labels(seed_pool))
    picked = primary.solve(seed_rows, need)
    if picked is None:
        assert not seed_rows
        assert verifier.solve(seed_rows, need) is None
        return None
    rng = random.Random(order_seed)
    best = seed_rows
    for attempt in range(12):
        retained = seed_rows if attempt % 3 == 0 else ()
        order = list(range(count))
        rng.shuffle(order)
        for row in order:
            if row in retained:
                continue
            option = tuple(sorted((*retained, row)))
            if primary.solve(option, need) is not None:
                retained = option
        if len(retained) > len(best):
            best = retained
    layers = []
    initial = len(best)
    ceiling = initial
    while ceiling < count:
        count_checked = 0
        for subset in combinations(range(count), ceiling + 1):
            count_checked += 1
            if primary.solve(subset, need) is not None:
                layers.append([ceiling + 1, count_checked, "some feasible"])
                ceiling += 1
                break
        else:
            layers.append([ceiling + 1, count_checked, "none feasible"])
            break
    found = {}
    for subset in combinations(range(count), ceiling):
        answer = primary.solve(subset, need)
        if answer is not None:
            audit_pool(physical_rows, subset, answer, budget, anchor, size, need)
            found[retained_mask(subset)] = list(labels(answer))
    assert found
    proof = run_level(physical_rows, verifier, size, need, anchor, budget, found,
                      ceiling, ceiling + 1)
    mask, fixed = next(iter(found.items()))
    retained = list(labels(mask))
    pool = sum(1 << x for x in fixed)
    subset = [rows[i] for i in retained]
    replay = [physical_rows[i] for i in retained]
    budgets = [budget] * len(subset)
    maps, removed = complete_maps(subset, size, pool, budgets)
    replay_maps(replay, size, pool, budgets, maps, removed)
    return {"kept": ceiling, "omitted": count - ceiling, "primary_layers": layers,
            "replay_passes_by_level": proof, "primary": primary.counters,
            "replay": verifier.counters, "maximizers": found, "initial_level": initial,
            "representative": {"retained_row_mask": mask, "pool": fixed,
                               "permutations": maps, "removed_offsets": removed}}


def qualify():
    rng = random.Random(TINY_SEED)
    by_size = {n: all_permutations(n) for n in range(2, 8)}
    cases = 0
    for case in range(32):
        size = 2 + case % 6
        count = 1 + case % 5
        rows = []
        for _ in range(count):
            n = rng.randrange(size + 1)
            pairs = zip(rng.sample(range(size), n), rng.sample(range(size), n))
            rows.append(incidences(arrow for arrow in pairs for _ in range(rng.randint(1, 3))))
        for budget, anchor in product((0, 1), (None, 0)):
            local = [oracle_masks(r, by_size[size], budget) for r in rows]
            for need in (2, 3):
                truth = {}
                for mask in range(1 << count):
                    available = [local[i] for i in labels(mask)] or [{(1 << size) - 1}]
                    exact = literal_oracle(available, size, anchor)
                    if exact is not None and exact >= need:
                        truth[mask] = popcount(mask)
                result = optimized(rows, rows, size, budget, anchor, need, 0,
                                   ORDER_SEED + case, lambda: None)
                if not truth:
                    assert result is None
                else:
                    highest = max(truth.values())
                    assert result["kept"] == highest
                    assert set(result["maximizers"]) == {m for m, k in truth.items() if k == highest}
                cases += 1
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    parser.add_argument("--trim", type=int, choices=(0, 4))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP + 1))
    start, started = time.process_time(), utc()
    out = {"start_utc": started, "status": "RUNNING"}

    def tick():
        if time.process_time() - start >= CAP - 1:
            raise TimeoutError("aggregate CPU cap")

    if args.phase == "qualify":
        out.update(seed=TINY_SEED, qualification=qualify(), status="COMPLETE")
        name = "frontier_retry_qualification.json"
    else:
        test = json.loads((RESULTS / "frontier_retry_qualification.json").read_text())
        assert test["qualification"] == 256
        prior = json.loads((RESULTS / f"frontier_trim{args.trim}.json").read_text())
        passages, arrows, physical, _ = eyes()
        rows = group(passages, arrows, args.trim)
        physical_rows = group(passages, physical, args.trim)
        cases = {}
        out.update(cases=cases, trim_per_end=args.trim, order_seed=ORDER_SEED + args.trim)
        try:
            for anchor, need in product((None, ANCHOR), (27, 30)):
                suffix = f"{'anchor' if anchor is not None else 'free'}_{need}"
                if f"1_{suffix}" in prior["cases"]:
                    continue
                seed = int(next(iter(prior["cases"][f"0_{suffix}"]["maximizers"])))
                case = optimized(rows, physical_rows, SIZE, 1, anchor, need,
                                 seed, ORDER_SEED + args.trim, tick)
                cases[f"1_{suffix}"] = case
                print(suffix, case["kept"], len(case["maximizers"]), flush=True)
            out["status"] = "COMPLETE"
        except TimeoutError:
            out["status"] = "UNKNOWN"
        name = f"frontier_retry_trim{args.trim}.json"
    out["end_utc"] = utc()
    out["cpu_s"] = time.process_time() - start
    save(name, out)
    print(out["status"], out["cpu_s"], flush=True)


if __name__ == "__main__":
    main()
