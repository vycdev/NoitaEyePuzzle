"""Enumerate exact optimum stationary pools and distinguish literal support."""

import argparse
from itertools import combinations
import json
import random
import resource
import time

from screen import (RESULTS, SIZE, all_permutations, eyes, group, incidences,
                    oracle_masks, save, utc)
from stationary import (complete_maps, graph_model, graph_solve, labels, maximal,
                        popcount, replay_maps, row_masks)

SEED = 2026120432212
CAP = 30


def enumerate_graph(allowed, clash, need, tick):
    answer = set()

    def branch(pool, free):
        tick()
        missing = need - popcount(pool)
        if not missing:
            answer.add(pool)
            return
        if popcount(free) < missing:
            return
        pivot = max(labels(free), key=lambda x: (popcount(clash[x] & free), -x))
        if not clash[pivot] & free:
            for picked in combinations(labels(free), missing):
                answer.add(pool | sum(1 << x for x in picked))
            return
        bit = 1 << pivot
        rest = free ^ bit
        branch(pool | bit, rest & ~clash[pivot])
        branch(pool, rest)

    branch(0, allowed)
    return answer


def enumerate_masks(physical_rows, size, budget, allowed, need, tick):
    local = [row_masks(row, size, budget) for row in physical_rows]
    seen, answer = set(), set()

    def recurse(pool, pending):
        tick()
        state = pool, pending
        if state in seen or popcount(pool) < need:
            return
        seen.add(state)
        todo = []
        best = None
        for row in pending:
            projected = maximal(x & pool for x in local[row])
            if pool in projected:
                continue
            eligible = tuple(m for m in projected if popcount(m) >= need)
            if not eligible:
                return
            todo.append(row)
            rank = (len(eligible), popcount(eligible[0]), row)
            if best is None or rank < best[0]:
                best = rank, eligible
        if best is None:
            for pick in combinations(labels(pool), need):
                answer.add(sum(1 << x for x in pick))
            return
        remaining = tuple(row for row in todo if row != best[0][2])
        for option in best[1]:
            recurse(option, remaining)

    recurse(allowed, tuple(range(len(local))))
    return answer, len(seen)


def cases(rows, physical_rows, size, budget, tick, compare=None):
    observed = {x for row in physical_rows for _, x, y in row if x == y}
    anchor_observed = sum(1 << x for x in observed)
    allowed, clash, reasons = graph_model(rows, size, budget)
    full = (1 << size) - 1
    result = {}
    for scope, restriction in (("all", full), ("identity_supported", anchor_observed)):
        optimum, _ = graph_solve(allowed & restriction, clash, None, tick)
        need = popcount(optimum)
        primary = enumerate_graph(allowed & restriction, clash, need, tick)
        replay, checked = enumerate_masks(physical_rows, size, budget, restriction, need, tick)
        assert replay == primary
        better, _ = enumerate_masks(physical_rows, size, budget, restriction, need + 1, tick)
        assert not better
        if compare is not None:
            legal = {m for m in compare if not m & ~restriction}
            assert primary == {m for m in legal if popcount(m) == need}
            assert need == max(map(popcount, legal))
        union, common = 0, full
        for pool in sorted(primary):
            union |= pool
            common &= pool
            rules = [budget] * len(rows)
            maps, offsets = complete_maps(rows, size, pool, rules)
            replay_maps(physical_rows, size, pool, rules, maps, offsets)
        result[scope] = {"size": need, "count": len(primary), "raw_replay_states": checked,
                         "always": list(labels(common)), "ever": list(labels(union)),
                         "reservoirs": [list(labels(m)) for m in sorted(primary)]}
    result["observed_identity_labels"] = sorted(observed)
    result["observed_labels"] = sorted({v for row in physical_rows for _, x, y in row for v in (x, y)})
    result["identity_label_exclusion_counts"] = {x: reasons.get(x, []) for x in sorted(observed)}
    return result


def qualify():
    rng = random.Random(SEED)
    by_size = {n: all_permutations(n) for n in range(2, 8)}
    for trial in range(64):
        size = 2 + trial % 6
        rows = []
        for _ in range(1 + trial % 5):
            n = rng.randrange(size + 1)
            p = zip(rng.sample(range(size), n), rng.sample(range(size), n))
            rows.append(incidences(arrow for arrow in p for _ in range(rng.randint(1, 3))))
        for budget in (0, 1):
            legal_per_row = [oracle_masks(row, by_size[size], budget) for row in rows]
            legal = {m for m in range(1 << size)
                     if all(any(m & p == m for p in allowed) for allowed in legal_per_row)}
            cases(rows, rows, size, budget, lambda: None, legal)
    return 256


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
        out.update(seed=SEED, qualification=qualify(), status="COMPLETE")
        name = "maxima_qualification.json"
    else:
        test = json.loads((RESULTS / "maxima_qualification.json").read_text())
        assert test["qualification"] == 256
        passages, arrows, physical, _ = eyes()
        rows = group(passages, arrows, args.trim)
        replay = group(passages, physical, args.trim)
        out["cases"] = {}
        out["trim_per_end"] = args.trim
        try:
            for budget in (0, 1):
                out["cases"][budget] = cases(rows, replay, SIZE, budget, tick)
            out["status"] = "COMPLETE"
        except TimeoutError:
            out["status"] = "UNKNOWN"
        name = f"maxima_trim{args.trim}.json"
    out["end_utc"] = utc()
    out["cpu_s"] = time.process_time() - start
    save(name, out)
    print(out["status"], out.get("qualification"), out["cpu_s"], flush=True)


if __name__ == "__main__":
    main()
