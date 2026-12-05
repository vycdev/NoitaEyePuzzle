"""Decide shared-chart feasibility by searching for cuts, without building a chart."""

import itertools
import json
import math
import time
from collections import Counter
from pathlib import Path

from fixed_order_bounds import SETTINGS
from localize_bounds import intersect_domains, panel_domains
from order_and_nulls import local_draws, original_draws
from trial import RESULTS, pin, read_eyes, write_json

PER_CASE = 250_000
AGGREGATE = 10_000_000


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def cardinality(mask):
    return bin(mask).count("1")


def transverse(missing, rank_count):
    columns = [0] * rank_count
    for label, places in enumerate(missing):
        for rank in bits(places):
            columns[rank] |= 1 << label
    return tuple(columns)


def core_rows_first(missing, columns, need_labels, need_ranks):
    rows = (1 << len(missing)) - 1
    ranks = (1 << len(columns)) - 1
    while True:
        left = sum(1 << r for r in bits(rows)
                   if cardinality(missing[r] & ranks) >= need_ranks)
        if cardinality(left) < need_labels:
            return None
        right = sum(1 << r for r in bits(ranks)
                    if cardinality(columns[r] & left) >= need_labels)
        if cardinality(right) < need_ranks:
            return None
        if (left, right) == (rows, ranks):
            return left, right
        rows, ranks = left, right


def core_ranks_first(missing, columns, need_labels, need_ranks):
    rows, ranks = set(range(len(missing))), set(range(len(columns)))
    while True:
        old_sizes = (len(rows), len(ranks))
        left_mask = sum(1 << label for label in rows)
        ranks = {rank for rank in ranks if cardinality(columns[rank] & left_mask) >= need_labels}
        right_mask = sum(1 << rank for rank in ranks)
        rows = {label for label in rows if cardinality(missing[label] & right_mask) >= need_ranks}
        if len(rows) < need_labels or len(ranks) < need_ranks:
            return None
        if (len(rows), len(ranks)) == old_sizes:
            return sum(1 << label for label in rows), right_mask


def verified_cut(domains, labels):
    ranks = 0
    for label in labels:
        ranks |= domains[label]
    assert cardinality(ranks) < len(labels)
    return {"labels": tuple(labels), "ranks": tuple(bits(ranks))}


def exact_hall(domains, ranks, budget):
    ordered = tuple(sorted(domains))
    if len(ordered) > ranks:
        return "incompatible", verified_cut(domains, ordered[:ranks + 1]), 0, 0
    universe = (1 << ranks) - 1
    missing = tuple(universe ^ domains[label] for label in ordered)
    columns = transverse(missing, ranks)
    possible = []
    pruned = 0
    for k in range(1, len(ordered) + 1):
        complement = ranks - k + 1
        core = core_rows_first(missing, columns, k, complement)
        assert core == core_ranks_first(missing, columns, k, complement)
        if core is None:
            pruned += 1
            continue
        rows, sites = core
        n_left = math.comb(cardinality(rows), k)
        n_right = math.comb(cardinality(sites), complement)
        possible.append((min(n_left, n_right), k, rows, sites, n_left <= n_right))
    evaluations = 0
    for count, k, rows, sites, via_labels in sorted(possible):
        group, length = (rows, k) if via_labels else (sites, ranks - k + 1)
        consumed = 0
        for choice in itertools.combinations(bits(group), length):
            if evaluations >= budget:
                return "UNKNOWN", None, evaluations, pruned
            consumed += 1
            evaluations += 1
            if via_labels:
                common = sites
                for label in choice:
                    common &= missing[label]
                if cardinality(common) >= ranks - k + 1:
                    return "incompatible", verified_cut(domains,
                                                        [ordered[i] for i in choice]), evaluations, pruned
            else:
                common = rows
                for rank in choice:
                    common &= columns[rank]
                if cardinality(common) >= k:
                    labels = [ordered[i] for i in itertools.islice(bits(common), k)]
                    return "incompatible", verified_cut(domains, labels), evaluations, pruned
        assert consumed == count
    return "compatible", None, evaluations, pruned


def exhaustive_controls():
    cases = Counter()
    for left, right in ((3, 5), (4, 3)):
        injections = tuple(itertools.permutations(range(right), left))
        for graph in itertools.product(range(1 << right), repeat=left):
            brute = any(all(mask & (1 << rank) for mask, rank in zip(graph, order))
                        for order in injections)
            verdict, evidence, work, _ = exact_hall(dict(enumerate(graph)), right, PER_CASE)
            assert verdict == ("compatible" if brute else "incompatible")
            assert bool(evidence) == (not brute)
            cases[f"{left}_by_{right}_graphs"] += 1
            cases["enumeration_tests"] += work
    return dict(cases)


def join(domains):
    result = {}
    for domain in domains:
        result = intersect_domains(result, domain)
    return result


def group_report(panels, remaining, retain_cuts=False):
    result, total_used = {}, 0
    for setting in SETTINGS:
        full = [panel_domains(panel, setting)[0] for panel in panels]
        inside = [panel_domains(panel, setting, interior=True)[0] for panel in panels]
        probes = [
            ("+".join((panels[a].name, panels[b].name)), join((full[a], full[b])))
            for a, b in itertools.combinations(range(len(panels)), 2)
        ]
        probes.extend((("all_interiors", join(inside)), ("all_panels", join(full))))
        rows = {}
        for name, domains in probes:
            budget = min(PER_CASE, max(0, remaining - total_used))
            status, cut, work, pruned = exact_hall(domains, 83, budget)
            total_used += work
            rows[name] = {"status": status, "enumerations": work, "pruned_subset_sizes": pruned,
                          "observed_labels": len(domains)}
            if retain_cuts and cut:
                rows[name]["cut"] = cut
        result[setting.label] = rows
    return result, total_used


def compact(family):
    return {setting: {
        "pair_verdicts": dict(Counter(record["status"] for name, record in rows.items()
                                      if name not in ("all_interiors", "all_panels"))),
        "all_interiors": rows["all_interiors"], "all_panels": rows["all_panels"],
    } for setting, rows in family.items()}


def main():
    start = time.perf_counter()
    validation = exhaustive_controls()
    panels, _ = read_eyes()
    eye, work = group_report(panels, AGGREGATE, retain_cuts=True)
    previous = json.loads((RESULTS / "localize_bounds.json").read_text(encoding="utf-8"))["eye"]
    for setting, checks in eye.items():
        assert checks["all_panels"]["status"] == "incompatible"
        if previous[setting]["interiors"]["witness"]:
            assert checks["all_interiors"]["status"] == "incompatible"
    matched = {}
    for label, generate in (("original", original_draws), ("block_preserving", local_draws)):
        result = {}
        for draw, _, control, _ in generate(panels):
            if draw not in (1, 39):
                continue
            assert control is not None
            report, extra = group_report(control, AGGREGATE - work)
            result[draw] = compact(report)
            work += extra
        matched[label] = result
    receipt = {"command": "python3 -B scripts/work/W356/pair_feasibility.py",
               "source": pin(Path(__file__)), "controls": validation,
               "per_case_budget": PER_CASE, "aggregate_budget": AGGREGATE,
               "enumerations_used": work, "eye": eye, "nulls": matched,
               "seconds": time.perf_counter() - start}
    write_json(RESULTS / "pair_feasibility.json", receipt)
    print(json.dumps({"controls": validation, "enumerations": work, "seconds": receipt["seconds"],
                      "eye": compact(eye)}, indent=2))


if __name__ == "__main__":
    main()
