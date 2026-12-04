"""Merge exact motif factors without keeping flags for finalized witness keys."""

import itertools
import json
import math
import signal
import sys
from collections import Counter
from fractions import Fraction
from functools import reduce
from operator import or_
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from work.W056 import screen as w056
from work.W250.exact import Budget, Capped, choose_flags, event_count, fractions, joint_run, labelled_count, paths
from work.W250.regrade import PacketDeadline, timeout
from work.W250.screen import OUT, bigrams, dump, maximal_runs, plant, relabel, timestamp


def bits(values):
    return reduce(or_, values, 0)


def local_factors(run_values, budget):
    all_paths = tuple(tuple(paths(bigrams(run)) for run in group) for group in run_values)
    flags, comparison = choose_flags(all_paths)
    factors = []
    for panel_index, group in enumerate(run_values):
        for i, run in enumerate(group):
            edges = bigrams(run)
            total = labelled_count(edges, run[0], run[-1])
            local = {order: flags[panel_index, order] for order in all_paths[panel_index][i]
                     if (panel_index, order) in flags}
            counts = {order: event_count(edges, order, run[0], run[-1]) for order in local}
            factor, _ = joint_run(run, local, counts, total, budget)
            factors.append((bits(factor), factor))
    available = bits(scope for scope, _ in factors)
    keys = []
    for key, pairs in comparison.items():
        realizable = tuple(flags[a] | flags[b] for a, b in pairs
                           if available & flags[a] and available & flags[b])
        if realizable:
            keys.append((bits(realizable), key[1:], realizable))
    return factors, keys


def schedule(factors, keys):
    remaining = set(range(len(factors)))
    added = 0
    unresolved = list(keys)
    while remaining:
        plans = []
        for index in sorted(remaining):
            introduced, values = factors[index]
            future = bits(factors[j][0] for j in remaining - {index})
            later = [key for key in unresolved if key[0] & future]
            live = (added | introduced) & bits(mask for mask, _, _ in later)
            plans.append((bin(live).count("1"), len(values), index, future, live, later))
        _, _, index, future, live, later = min(plans)
        finalized = [key for key in unresolved if not key[0] & future]
        yield factors[index][1], live, finalized, index
        unresolved = later
        remaining.remove(index)
        added |= factors[index][0]
    assert not unresolved


def aggregate(run_values):
    budget = Budget()
    factors, keys = local_factors(run_values, budget)
    panel_edges = sorted({edge for _, edge, _ in keys})
    edge_flags = {edge: 1 << i for i, edge in enumerate(panel_edges)}
    disjoint_with = {edge: bits(edge_flags[other] for other in panel_edges if not set(edge) & set(other))
                     for edge in panel_edges}
    frontier = Counter({(0, 0, 0): 1})
    sizes = [1]
    order = []
    width = 0
    for distribution, keep, finalize, index in schedule(factors, keys):
        order.append(index)
        width = max(width, bin(keep).count("1"))
        merged = Counter()
        for (past, score, seen), past_count in frontier.items():
            for added, run_count in distribution.items():
                state = past | added
                score_now = score
                seen_now = seen
                for _, edge, alternatives in finalize:
                    if any(state & flags == flags for flags in alternatives):
                        score_now += 1
                        if seen_now != -1:
                            seen_now = -1 if seen_now & disjoint_with[edge] else seen_now | edge_flags[edge]
                merged[state & keep, score_now, seen_now] += past_count * run_count
            budget.check(states=len(merged))
        frontier = merged
        sizes.append(len(merged))
    histogram = Counter()
    for (remaining, score, seen), n in frontier.items():
        assert remaining == 0
        histogram[score, seen == -1] += n
    total = sum(histogram.values())
    assert total == math.prod(sum(factor.values()) for _, factor in factors)
    return {"histogram": histogram, "total": total, "peak_states": max(sizes),
            "peak_live_flags": width, "run_order": order, "local_subsets": budget.subsets}


def run_packet(bodies, runs, remaining):
    if remaining <= 0:
        raise PacketDeadline("aggregate elapsed cap")
    values = tuple(tuple(body[lo:hi] for lo, hi in spans) for body, spans in zip(bodies, runs))
    try:
        signal.setitimer(signal.ITIMER_REAL, min(12, remaining))
        return aggregate(values)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


def score_dict(rows):
    return {(row["score"], row["disjoint"]): row["labelled_count"] for row in rows}


def main():
    signal.signal(signal.SIGALRM, timeout)
    started = timestamp()
    clock = perf_counter()
    deadline = clock + 600
    original = json.loads((OUT / "controls.json").read_text(encoding="utf-8"))
    regrade = json.loads((OUT / "regrade.json").read_text(encoding="utf-8"))
    exact_eye = json.loads((OUT / "exact_eye.json").read_text(encoding="utf-8"))
    assert exact_eye["complete"]
    masks, runs = maximal_runs()
    eye = run_packet(w056.read_eye_bodies(), runs, deadline - perf_counter())
    assert eye["histogram"] == score_dict(exact_eye["histogram"])
    eye.pop("histogram")
    rows = []
    for saved, previous in zip(original["cases"], regrade["cases"]):
        assert saved["case"] == previous["case"]
        case = saved["case"]
        planted = plant(case, masks, runs)[0]
        match = relabel(planted, saved["relabels"])
        for arm, bodies in (("plant", planted), ("control", match)):
            try:
                result = run_packet(bodies, runs, deadline - perf_counter())
            except (Capped, PacketDeadline) as exc:
                rows.append({"case": case, "arm": arm, "complete": False, "cap": str(exc)})
                continue
            histogram = result.pop("histogram")
            baseline = previous[arm]
            if baseline["complete"]:
                assert histogram == score_dict(baseline["nominal_score_histogram"]), (case, arm)
            observed = baseline["observed"]
            n = sum(n for (score, _), n in histogram.items() if score >= observed)
            result.update(
                case=case, arm=arm, complete=True, parity_checked=baseline["complete"],
                exact_tail=fractions(Fraction(n, result["total"])),
                exact_detected=(baseline["disjoint"] and Fraction(n, result["total"]) <= Fraction(1, 20)),
                histogram=[(score, disjoint, n) for (score, disjoint), n in sorted(histogram.items())],
            )
            rows.append(result)
    result = {
        "started_utc": started, "finished_utc": timestamp(), "elapsed_seconds": perf_counter() - clock,
        "eye_replay": eye, "cases": rows,
        "parity_checks": sum(row.get("parity_checked", False) for row in rows),
        "resolved_cases": [row for row in rows if row["complete"] and not row["parity_checked"]],
    }
    dump("frontier.json", result)
    print({"parity_checks": result["parity_checks"], "resolved_cases": result["resolved_cases"],
           "elapsed_seconds": result["elapsed_seconds"]})


if __name__ == "__main__":
    main()
