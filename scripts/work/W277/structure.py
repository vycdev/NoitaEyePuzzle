"""Checked class and exception lower bounds under each shared-start law."""

from argparse import ArgumentParser
from collections import Counter
import json
import math
import random
import time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, OptimizeWarning, linprog, milp
from scipy.sparse import coo_array

from bags import ARMS, BitStarts, BULK, DomainStarts, OffsetOracle, OUT, bounded, csv_bodies
from bags import groups_at, physical_bodies, read_json, vectors, write_json
from finalcheck import physical_spread
from fixtures import all_partitions, fixtures, literal_domains
from replay import spread_at_prefixes

UNIT = 1_000_000


def matrix_for(n, catalog, k=None):
    rows, cols = [], []
    for c, bag in enumerate(catalog):
        rows.extend(bag)
        cols.extend([c] * len(bag))
    required = [1] * n
    if k is not None:
        rows.extend([n] * len(catalog))
        cols.extend(range(len(catalog)))
        required.append(k)
    matrix = coo_array((np.ones(len(rows)), (rows, cols)),
                       shape=(len(required), len(catalog))).tocsc()
    return matrix, np.asarray(required)


def rounded_certificate(n, catalog, costs, dual, k):
    w = [round(float(dual[i]) * UNIT) for i in range(n)]
    weights = [sum(w[a] for a in bag) for bag in catalog]
    if k is None:
        assert all(cost == 1 for cost in costs)
        cap = max(weights)
        if cap <= 0:
            return None
        total = sum(w)
        return {"weights": w, "capacity": cap, "total": total,
                "lower_bound": (total + cap - 1) // cap}
    price = min(int(cost) * UNIT - value for cost, value in zip(costs, weights, strict=True))
    total = sum(w) + k * price
    return {"weights": w, "slot_price": price, "integer_scale": UNIT, "total": total,
            "lower_bound": (total + UNIT - 1) // UNIT}


def verify_bound(n, catalog, costs, cert, k):
    if cert is None:
        return None
    w = cert["weights"]
    assert len(w) == n and all(type(value) is int for value in w)
    weight_sum = [sum(w[a] for a in bag) for bag in catalog]
    if k is None:
        cap = cert["capacity"]
        assert cap == max(weight_sum) and cap > 0 and all(cost == 1 for cost in costs)
        total = sum(w)
        bound = (total + cap - 1) // cap
    else:
        price, scale = cert["slot_price"], cert["integer_scale"]
        assert all(value + price <= int(cost) * scale
                   for value, cost in zip(weight_sum, costs, strict=True))
        total = sum(w) + k * price
        bound = (total + scale - 1) // scale
    assert total == cert["total"] and bound == cert["lower_bound"]
    return bound


def solve(n, catalog, costs, k, deadline, target=None, max_mip=65):
    matrix, required = matrix_for(n, catalog, k)
    bounded(deadline)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options")
        lp = linprog(costs, A_eq=matrix, b_eq=required, bounds=(0, None), method="highs",
                     options={"time_limit": max(0.1, min(30, deadline - time.process_time())),
                              "threads": 1})
    proof = rounded_certificate(n, catalog, costs, lp.eqlin.marginals, k) if lp.success else None
    floor = verify_bound(n, catalog, costs, proof, k)
    result = {"lp_status": int(lp.status), "lp_value": float(lp.fun) if lp.success else None,
              "certificate": proof, "lower_bound": floor}
    if (target is not None and floor is not None and floor > target) or max_mip <= 0:
        return result, None
    bounded(deadline)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=RuntimeWarning, message="Unrecognized options")
        primal = milp(costs, integrality=np.ones(len(catalog)),
                      bounds=Bounds(0, 1), constraints=LinearConstraint(matrix, required, required),
                      options={"time_limit": max(0.1, min(max_mip, deadline - time.process_time())),
                               "threads": 1, "mip_rel_gap": 0.0})
    result["optimizer_status"] = int(primal.status)
    result["optimizer_nodes"] = getattr(primal, "mip_node_count", None)
    if primal.x is None:
        return result, None
    chosen = [catalog[i] for i, x in enumerate(primal.x) if x > 0.5]
    assert sorted(a for bag in chosen for a in bag) == list(range(n))
    if k is not None:
        assert len(chosen) == k
    result["upper_bound"] = sum(int(costs[i]) for i, x in enumerate(primal.x) if x > 0.5)
    result["value_proved"] = result["upper_bound"] == floor
    return result, chosen


def clique(n, strict, seed):
    neighbors = [((1 << n) - 1) ^ (1 << a) for a in range(n)]
    for a, b in strict:
        neighbors[a] &= ~(1 << b)
        neighbors[b] &= ~(1 << a)
    rng = random.Random(seed)
    answer = ()
    base = list(range(n))
    for _ in range(32):
        rng.shuffle(base)
        for initial in base:
            picked = [initial]
            available = neighbors[initial]
            while available:
                a = max((x for x in base if available & (1 << x)),
                        key=lambda x: (available & neighbors[x]).bit_count())
                picked.append(a)
                available &= neighbors[a]
            if len(picked) > len(answer):
                answer = tuple(sorted(picked))
    return answer


def literal_forms(bodies, csv, groups, roster, strict_set):
    assert sorted(a for bag in roster for a in bag) == list(range(83))
    witnesses = []
    for bag in sorted(roster):
        lead = 1 if bag in strict_set else 2
        starts = []
        for group in groups:
            possible = [start for start in vectors(len(bag), lead)
                        if all(physical_spread(bodies[p], bag, start) <= lead for p in group)]
            independently = [start for start in vectors(len(bag), lead)
                             if all(spread_at_prefixes(csv[p], bag, start) <= lead for p in group)]
            assert possible and independently == possible
            if lead == 2:
                independently_strict = any(
                    all(spread_at_prefixes(csv[p], bag, start) <= 1 for p in group)
                    for start in vectors(len(bag), 1))
                if not independently_strict:
                    starts.append((possible[0], True))
                    continue
            starts.append((possible[0], False))
        if lead == 2:
            assert any(negative for _, negative in starts)
        witnesses.append((bag, lead, starts))
    return {"bags": witnesses, "size_count": Counter(map(len, roster)),
            "genuine_exceptions": sum(lead == 2 for _, lead, _ in witnesses),
            "class_prefix_states_per_source": len(roster) * sum(1 + len(x) for x in bodies)}


def qualify(utc):
    from itertools import combinations
    start = time.process_time()
    results = []
    for name, n, slots, sizes, bodies in fixtures():
        if name not in ("opposite_strict_starts", "opposite_broad_starts",
                        "nested_opening", "changed_277001", "zero_reset_277001"):
            continue
        oracle = OffsetOracle(bodies, n, start + 75)
        for width in (0, 5, 9):
            groups = groups_at(bodies, width)
            check = DomainStarts(oracle, groups)
            catalog = check.strict(2)
            strict = set(check.strict())
            for s in range(1, min(n, 5) + 1):
                for bag in combinations(range(n), s):
                    for L, columns in ((1, strict), (2, catalog)):
                        masks = literal_domains(bodies, bag, L)
                        assert (bag in columns) == all(
                            any(all(masks[panel] & (1 << i) for panel in group)
                                for i in range(len(vectors(len(bag), L)))) for group in groups)
            costs = np.asarray([bag not in strict for bag in catalog], dtype=float)
            k = slots + len(sizes)
            exact = min((sum(bag not in strict for bag in part)
                         for part in all_partitions(n, k) if all(bag in catalog for bag in part)),
                        default=None)
            outcome, chosen = solve(n, catalog, costs, k, start + 75, max_mip=3)
            assert (chosen is None) == (exact is None)
            if chosen is not None:
                assert outcome["upper_bound"] == exact
                assert outcome["lower_bound"] <= exact
            results.append({"name": name, "width": width, "bags": k, "exact": exact,
                            "LP_lower_bound": outcome["lower_bound"],
                            "witness_cost": outcome.get("upper_bound")})
    data = {"utc": utc, "cells": results, "cpu_seconds": time.process_time() - start}
    write_json(OUT / "structure_qualification.json", data)
    print("qualified structure", len(results), data["cpu_seconds"], flush=True)


def run(arm, utc, cpu, native=False, catalog_only=False):
    start = time.process_time()
    deadline = start + cpu
    bodies, csv = physical_bodies(), csv_bodies()
    assert bodies == csv
    width = ARMS[arm]
    groups = groups_at(bodies, width)
    saved = read_json(OUT / "opening_groups.json")
    assert [list(group) for group in groups] == saved["arms"][arm]["groups"]
    producer = BitStarts(bodies, 83, groups, deadline)
    checker = DomainStarts(OffsetOracle(csv, 83, deadline), groups)
    strict_primary = producer.strict()
    strict_checked = checker.strict()
    assert strict_primary == strict_checked == list(map(tuple, read_json(BULK / f"{arm}_csv_strict.json")))
    strict_set = set(strict_checked)
    split = clique(83, [bag for bag in strict_primary if len(bag) == 2], 277900 + width)
    from itertools import combinations
    for bag in combinations(split, 2):
        for source, spread in ((bodies, physical_spread), (csv, spread_at_prefixes)):
            assert any(not any(all(spread(source[p], bag, offsets) <= 1 for p in group)
                               for offsets in vectors(2, 1)) for group in groups)
    strict_sol, strict_roster = solve(83, strict_primary, np.ones(len(strict_primary)), None, deadline)
    strict_floor = max(len(split), strict_sol["lower_bound"] or 0)
    if strict_roster is not None:
        assert len(strict_roster) >= strict_floor
        strict_sol["witness"] = literal_forms(bodies, csv, groups, strict_roster, strict_set)
        strict_sol["value_proved"] = len(strict_roster) == strict_floor
    result = {"utc": utc, "arm": arm, "strict_clique": split, "strict_floor": strict_floor,
              "exception_floor_by_singletonization": math.ceil((strict_floor - 27) / 4),
              "three_exception_scope_excluded": strict_floor > 39,
              "strict": strict_sol}
    write_json(OUT / f"structure_{arm}.json", result)
    print(arm, "strict bounds", strict_floor, strict_sol.get("upper_bound"), flush=True)
    independent_strict = set(map(tuple, read_json(BULK / "independent_csv_strict.json")))
    if native:
        from native_menu import two_routes, unpack
        data, stats = two_routes(f"native_{arm}", 83, bodies, csv, groups, 2, 90)
        result["native_relaxed_catalog"] = stats
        size_counts = dict(enumerate(stats["workers"]["csv"]["per_size"], 1))
        # Materialize only a modest menu. price.py scans larger catalogs in
        # their compact representation and solves on a restricted working set.
        if len(data) > 250_000:
            catalog_only = True
            result["full_optimizer"] = "use the bounded working-menu pricing pass"
        if not catalog_only:
            broad_primary = broad_checked = unpack(data)
    else:
        broad_primary = producer.strict(2)
        broad_checked = checker.strict(2)
        assert broad_primary == broad_checked and strict_set <= set(broad_primary)
        size_counts = Counter(map(len, broad_checked))

    # Every independently lead-one-feasible bag satisfies lead two from
    # zero offsets in every panel: drop the phase and the spread grows by at most one.
    assert strict_set <= independent_strict
    demoted = sorted(independent_strict - strict_set)
    if not catalog_only:
        assert set(demoted) <= set(broad_checked)
    demotion_receipt = {"utc": utc, "arm": arm, "by_size": Counter(map(len, demoted)),
                        "bags": demoted}
    (OUT / f"demoted_{arm}.json").write_text(
        json.dumps(demotion_receipt, separators=(",", ":"), sort_keys=True) + "\n",
        encoding="utf-8")
    result.update(broad_catalog_size_counts=size_counts, catalog_verified_by_two_routes=True,
                  cpu_seconds=time.process_time() - start)
    if catalog_only:
        write_json(OUT / f"structure_{arm}.json", result)
        print(arm, "verified catalog", size_counts, result["cpu_seconds"], flush=True)
        return
    costs = np.asarray([bag not in strict_set for bag in broad_checked], dtype=float)
    broad_sol, broad_roster = solve(83, broad_primary, np.ones(len(broad_primary)), None,
                                   deadline, target=27)
    result.update(broad_catalog_size_counts=Counter(map(len, broad_checked)),
                  catalog_verified_by_two_routes=True,
                  unrestricted_min_bags=broad_sol)
    if broad_sol["lower_bound"] is not None and broad_sol["lower_bound"] > 27:
        result["unrestricted_27"] = "REFUTED"
    elif broad_roster is not None and len(broad_roster) <= 27:
        extension = list(broad_roster)
        while len(extension) < 27:
            part = extension.pop(max(range(len(extension)), key=lambda i: len(extension[i])))
            assert len(part) >= 2
            extension.extend(((part[0],), part[1:]))
        extens_cost = sum(bag not in strict_set for bag in extension)
        result["unrestricted_27"] = "FEASIBLE"
        if time.process_time() < deadline - 10:
            best, best_roster = solve(83, broad_checked, costs, 27, deadline)
        else:
            best, best_roster = {"lower_bound": result["exception_floor_by_singletonization"]}, None
        if best_roster is None or extens_cost < best["upper_bound"]:
            best_roster, best["upper_bound"] = extension, extens_cost
        best["lower_bound"] = max(best["lower_bound"] or 0,
                                  result["exception_floor_by_singletonization"])
        best["value_proved"] = best["lower_bound"] == best["upper_bound"]
        assert best["lower_bound"] <= best["upper_bound"]
        best["witness"] = literal_forms(bodies, csv, groups, best_roster, strict_set)
        result["exceptions_at_27"] = best
    else:
        result["unrestricted_27"] = "UNKNOWN"
    result["cpu_seconds"] = time.process_time() - start
    write_json(OUT / f"structure_{arm}.json", result)
    print(arm, "broad", len(broad_checked), broad_sol["lower_bound"],
          broad_sol.get("upper_bound"), result["unrestricted_27"], result["cpu_seconds"], flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("arm", choices=("qualify", "first9", "first5"))
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", default=420, type=float)
    parser.add_argument("--native", action="store_true")
    parser.add_argument("--catalog-only", action="store_true")
    args = parser.parse_args()
    if args.catalog_only and not args.native:
        parser.error("--catalog-only requires --native")
    if args.arm == "qualify":
        qualify(args.utc)
    else:
        run(args.arm, args.utc, args.cpu, args.native, args.catalog_only)


if __name__ == "__main__":
    main()
