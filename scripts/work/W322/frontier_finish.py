"""Trim-four omission threshold certificates with verified row implications."""

import argparse
from itertools import combinations, product
import json
import random
import resource
import time
import warnings

from frontier import MaskFrontier, audit_pool, retained_mask
from frontier_retry import ProjectedFrontier
from minimax import Bounds, LinearConstraint, matrix, milp, np
from screen import (ANCHOR, RESULTS, SIZE, all_permutations, eyes, group, incidences,
                    literal_oracle, oracle_masks, save, utc)
from stationary import complete_maps, labels, popcount, replay_maps, row_masks

SEED = 2026120432214
CAP = 180


def support(rows, pool):
    selected = set(pool)
    return sum(1 << i for i, row in enumerate(rows)
               if sum(x != y and (x in selected or y in selected) for _, x, y in row) <= 1)


def numeric_seed(rows, size, anchor, need, seconds):
    full = (1 << size) - 1
    required = 0 if anchor is None else 1 << anchor
    constraints = [[(i, 1) for i in range(size)]]
    lo = [need]
    hi = [need]
    if required:
        constraints.append([(anchor, 1)])
        lo.append(1)
        hi.append(1)
    objective = [0] * size
    cols = size
    for row in rows:
        opts = [m for m in row_masks(row, size, 1) if m & required == required]
        options = [*opts, full]
        weights = list(range(cols, cols + len(options)))
        cols += len(options)
        objective.extend([0] * len(opts) + [1])
        constraints.append([(v, 1) for v in weights])
        lo.append(1)
        hi.append(1)
        for label in range(size):
            applicable = [(v, -1) for m, v in zip(options, weights) if m & (1 << label)]
            if len(applicable) == len(options):
                continue
            constraints.append([(label, 1), *applicable])
            lo.append(-np.inf)
            hi.append(0)
    integer = np.zeros(cols)
    integer[:size] = 1
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected")
        result = milp(objective, integrality=integer,
                      constraints=LinearConstraint(matrix(constraints, cols), lo, hi),
                      bounds=Bounds(np.zeros(cols), np.ones(cols)),
                      options={"threads": 1, "mip_rel_gap": 0.0, "time_limit": seconds})
    chosen = None
    if result.x is not None:
        chosen = [v for v in range(size) if result.x[v] > .5]
        assert len(chosen) == need and (anchor is None or anchor in chosen)
    return chosen, {"status": int(result.status), "reported_omissions": result.fun,
                    "reported_bound": result.get("mip_dual_bound")}


class Lattice:
    """Index necessary local eligibility and implication closure for all row subsets."""
    def __init__(self, rows, size, anchor, tick):
        count = len(rows)
        full = (1 << size) - 1
        required = 0 if anchor is None else 1 << anchor
        opts = [tuple(m for m in row_masks(row, size, 1) if m & required == required) for row in rows]
        implications = []
        allowed = []
        for here in opts:
            implications.append(sum(1 << j for j, there in enumerate(opts)
                                    if all(any(a & b == a for b in there) for a in here)))
            domain = 0
            for mask in here:
                domain |= mask
            allowed.append(domain)
        maximum = 1 << count
        self.closure = [0] * maximum
        self.possible = [full] * maximum
        self.implications = implications
        for mask in range(1, maximum):
            if mask % 4096 == 0:
                tick()
            low = mask & -mask
            rest = mask ^ low
            i = low.bit_length() - 1
            self.closure[mask] = self.closure[rest] | implications[i]
            self.possible[mask] = self.possible[rest] & allowed[i]
        assert all(self.closure[m] & m == m and self.closure[self.closure[m]] == self.closure[m]
                   for m in range(maximum))

    def eligible(self, mask, need):
        closed = self.closure[mask]
        return popcount(self.possible[closed]) >= need


def finish(rows, physical_rows, size, anchor, need, fallback, tick, seconds, checkpoint):
    trial, diagnostics = numeric_seed(rows, size, anchor, need, seconds)
    picks = [p for p in (fallback, trial) if p is not None]
    if not picks:
        assert need > size
        return None
    candidate = max(picks, key=lambda p: popcount(support(physical_rows, p)))
    mask = support(physical_rows, candidate)
    assert support(rows, candidate) == mask
    checkpoint.update(kept_at_least=popcount(mask), witness=candidate,
                      retained_mask=mask, numerical_diagnostic=diagnostics)
    index = Lattice(rows, size, anchor, tick)
    physical_index = Lattice(physical_rows, size, anchor, tick)
    assert index.implications == physical_index.implications
    count = len(rows)
    primary = ProjectedFrontier(rows, size, 1, anchor, tick)
    independent = MaskFrontier(physical_rows, size, 1, anchor, tick)
    graph_cache, raw_cache = {}, {}
    stats = {"level_tests": 0, "level_domain_prunes": 0, "raw_negative_calls": 0}

    def graph_formula(mask):
        stats["level_tests"] += 1
        if not index.eligible(mask, need):
            stats["level_domain_prunes"] += 1
            return None
        closed = index.closure[mask]
        if closed not in graph_cache:
            graph_cache[closed] = primary.solve(tuple(labels(closed)), need)
        return graph_cache[closed]

    level = popcount(mask)
    while level < count:
        for selected in combinations(range(count), level + 1):
            tick()
            answer = graph_formula(retained_mask(selected))
            if answer is not None:
                verified = list(labels(answer))
                covered = support(physical_rows, verified)
                assert retained_mask(selected) & covered == retained_mask(selected)
                level = popcount(covered)
                checkpoint.update(kept_at_least=level, witness=verified, retained_mask=covered)
                break
        else:
            break

    found = {}
    for selected in combinations(range(count), level):
        tick()
        mask = retained_mask(selected)
        answer = graph_formula(mask)
        if answer is not None:
            reservoir = list(labels(answer))
            audit_pool(physical_rows, selected, answer, 1, anchor, size, need)
            assert support(physical_rows, reservoir) == mask
            found[mask] = reservoir

    assert found
    proof = {}
    for level_to_replay in (level, level + 1):
        if level_to_replay > count:
            continue
        positive, negative, pruned = 0, 0, 0
        for selected in combinations(range(count), level_to_replay):
            tick()
            m = retained_mask(selected)
            if m in found:
                pool = set(found[m])
                assert len(pool) == need and (anchor is None or anchor in pool)
                assert support(physical_rows, pool) == m
                positive += 1
                continue
            negative += 1
            if not physical_index.eligible(m, need):
                pruned += 1
                continue
            closed = physical_index.closure[m]
            if closed not in raw_cache:
                stats["raw_negative_calls"] += 1
                raw_cache[closed] = independent.solve(tuple(labels(closed)), need)
            assert raw_cache[closed] is None
        proof[level_to_replay] = {"positive": positive, "negative": negative,
                                  "local_domain_pruned": pruned}
    retained, pool = next(iter(found.items()))
    picked = sum(1 << v for v in pool)
    rs = [rows[i] for i in labels(retained)]
    check = [physical_rows[i] for i in labels(retained)]
    budgets = [1] * len(rs)
    perms, omissions = complete_maps(rs, size, picked, budgets)
    replay_maps(check, size, picked, budgets, perms, omissions)
    return {"kept": level, "omitted": count - level, "maximizers": found,
            "replay_passes_by_level": proof, "stats": stats, "row_implications": index.implications,
            "primary": primary.counters, "replay": independent.counters,
            "representative": {"retained_row_mask": retained, "pool": pool,
                               "permutations": perms, "removed_offsets": omissions}}


def qualify():
    rng = random.Random(SEED)
    by_size = {n: all_permutations(n) for n in range(2, 8)}
    cases = 0
    for i in range(24):
        size = 2 + i % 6
        count = 1 + i % 5
        rows = []
        for _ in range(count):
            n = rng.randrange(size + 1)
            p = zip(rng.sample(range(size), n), rng.sample(range(size), n))
            rows.append(incidences(arrow for arrow in p for _ in range(rng.randint(1, 3))))
        local = [oracle_masks(r, by_size[size], 1) for r in rows]
        for need, anchor in product((2, 3), (None, 0)):
            legal = set()
            for subset in range(1 << count):
                parts = [local[i] for i in labels(subset)] or [{(1 << size) - 1}]
                capacity = literal_oracle(parts, size, anchor)
                if capacity is not None and capacity >= need:
                    legal.add(subset)
            fallback = list(range(need)) if need <= size else None
            answer = finish(rows, rows, size, anchor, need, fallback, lambda: None, 2, {})
            if legal:
                maximum = max(map(popcount, legal))
                assert answer["kept"] == maximum
                assert set(answer["maximizers"]) == {m for m in legal if popcount(m) == maximum}
            else:
                assert answer is None
            cases += 1
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP + 1))
    start, started = time.process_time(), utc()
    out = {"start_utc": started, "status": "RUNNING"}

    def tick():
        if time.process_time() - start >= CAP - 1:
            raise TimeoutError("aggregate CPU cap")

    if args.phase == "qualify":
        out.update(seed=SEED, qualification=qualify(), status="COMPLETE")
        name = "frontier_finish_qualification.json"
    else:
        test = json.loads((RESULTS / "frontier_finish_qualification.json").read_text())
        assert test["qualification"] == 96
        p, arrows, physical, _ = eyes()
        rows = group(p, arrows, 4)
        physical_rows = group(p, physical, 4)
        earlier = json.loads((RESULTS / "frontier_trim4.json").read_text())
        out.update(cases={}, provisional={}, trim_per_end=4)
        try:
            for anchor, need in product((None, ANCHOR), (27, 30)):
                suffix = f"{'anchor' if anchor is not None else 'free'}_{need}"
                # The callable into the numerical optimizer may consume all ten seconds.
                if time.process_time() - start > CAP - 12:
                    raise TimeoutError("CPU reserve")
                checkpoint = out["provisional"][suffix] = {}
                fallback = earlier["cases"][f"0_{suffix}"]["representative"]["pool"]
                result = finish(rows, physical_rows, SIZE, anchor, need, fallback, tick, 10, checkpoint)
                out["cases"][f"1_{suffix}"] = result
                print(suffix, result["kept"], len(result["maximizers"]), result["stats"], flush=True)
            out["status"] = "COMPLETE"
        except TimeoutError:
            out["status"] = "UNKNOWN"
        name = "frontier_finish_trim4.json"
    out["end_utc"] = utc()
    out["cpu_s"] = time.process_time() - start
    save(name, out)
    print(out["status"], out.get("qualification"), out["cpu_s"], flush=True)


if __name__ == "__main__":
    main()
