"""Minimum number of bags that need independent starts at the 14-label frontier."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import combinations
import time
import warnings

import numpy as np
from pysat.card import CardEnc, EncType
from scipy.optimize import Bounds, LinearConstraint, OptimizeWarning, linprog, milp
from scipy.sparse import coo_array

from bags import ARMS, BitStarts, BULK, DomainStarts, OffsetOracle, OUT, bounded, csv_bodies
from bags import groups_at, physical_bodies, read_json, vectors, write_json
from fixtures import all_partitions, fixtures, literal_domains
from interface import load_menu
from refinements import certified_sat, clauses_for, verify_rup

SCALE = 1_000_000


def typed_matrix(n, entries, counts):
    types = {kind: i for i, kind in enumerate(counts, n)}
    cells, cols = [], []
    for c, (bag, kind, _) in enumerate(entries):
        cells.extend((*bag, types[kind]))
        cols.extend([c] * (len(bag) + 1))
    needs = np.asarray([1] * n + list(counts.values()))
    matrix = coo_array((np.ones(len(cells)), (cells, cols)),
                       shape=(len(needs), len(entries))).tocsc()
    return matrix, needs


def verify_dual(n, entries, count, bound):
    weights = bound["label_weights"]
    prices = bound["type_prices"]
    assert len(weights) == n and len(prices) == len(count)
    assert all(type(value) is int for value in [*weights, *prices.values()])
    assert all(sum(weights[a] for a in bag) + prices[kind] <= cost * SCALE
               for bag, kind, cost in entries)
    total = sum(weights) + sum(count[kind] * prices[kind] for kind in count)
    assert total == bound["total"]
    exact = (total + SCALE - 1) // SCALE
    assert exact == bound["lower_bound"]
    return exact


def optimize(n, entries, counts, deadline, mip_time):
    matrix, required = typed_matrix(n, entries, counts)
    costs = np.asarray([cost for _, _, cost in entries], dtype=float)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options")
        lp = linprog(costs, A_eq=matrix, b_eq=required, bounds=(0, None), method="highs",
                     options={"threads": 1, "time_limit": min(40, deadline - time.process_time())})
    result = {"lp_status": int(lp.status), "lp_value": float(lp.fun) if lp.success else None,
              "certificate": None, "lower_bound": 0}
    if lp.success:
        w = [round(x * SCALE) for x in lp.eqlin.marginals[:n]]
        price = {kind: min(cost * SCALE - sum(w[a] for a in bag)
                           for bag, other, cost in entries if other == kind) for kind in counts}
        total = sum(w) + sum(counts[kind] * price[kind] for kind in counts)
        dual = {"label_weights": w, "type_prices": price, "total": total,
                "lower_bound": (total + SCALE - 1) // SCALE, "scale": SCALE}
        result.update(certificate=dual, lower_bound=verify_dual(n, entries, counts, dual))
    if time.process_time() >= deadline - 2 or lp.status == 2:
        return result, None
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=RuntimeWarning, message="Unrecognized options")
        fit = milp(costs, integrality=np.ones(len(entries)), bounds=Bounds(0, 1),
                   constraints=LinearConstraint(matrix, required, required),
                   options={"threads": 1, "time_limit": min(mip_time, deadline - time.process_time()),
                            "mip_rel_gap": 0.0})
    result["integer_optimizer_status"] = int(fit.status)
    result["integer_optimizer_nodes"] = getattr(fit, "mip_node_count", None)
    if fit.x is None:
        return result, None
    chosen = [entry for entry, x in zip(entries, fit.x, strict=True) if x > 0.5]
    assert sorted(a for bag, _, _ in chosen for a in bag) == list(range(n))
    assert Counter(kind for _, kind, _ in chosen) == counts
    return result, chosen


def chosen_witness(entries, bodies, csv, groups):
    records = []
    prefixes = 0
    for bag, kind, cost in sorted(entries):
        lead = 2 if kind else 1
        matrix = literal_domains(bodies, bag, lead)
        other = literal_domains(csv, bag, lead)
        assert matrix == other and all(matrix)
        pool = vectors(len(bag), lead)
        starts, broken = [], []
        for g in groups:
            possible = [i for i in range(len(pool)) if all(matrix[p] & (1 << i) for p in g)]
            if not possible:
                broken.append(g)
            elif not cost:
                starts.append(pool[possible[0]])
        assert cost == bool(broken)
        if cost:
            starts = [pool[(cell & -cell).bit_length() - 1] for cell in matrix]
        if lead == 2:
            q = literal_domains(bodies, bag, 1)
            assert q == literal_domains(csv, bag, 1) and not all(q)
        records.append({"labels": bag, "lead": lead, "repair": cost, "independent_needed_in": broken,
                        "normalized_starts": starts})
        prefixes += sum(1 + len(panel) for panel in bodies)
    return {"columns": records, "cost": sum(row["repair"] for row in records),
            "class_prefix_states_per_source": prefixes,
            "repaired_strict": sum(row["repair"] for row in records if row["lead"] == 1),
            "repaired_exceptional": sum(row["repair"] for row in records if row["lead"] == 2)}


def qualify(utc):
    start = time.process_time()
    deadline = start + 75
    rows = []
    for name, n, slots, sizes, bodies in fixtures():
        if name not in ("opposite_strict_starts", "opposite_broad_starts",
                        "nested_opening", "changed_277001", "zero_reset_277001"):
            continue
        oracle = OffsetOracle(bodies, n, deadline)
        old = DomainStarts(oracle, groups_at(bodies, 0))
        menus = {bag: all(literal_domains(bodies, bag, 1))
                 for k in range(1, min(n, 5) + 1) for bag in combinations(range(n), k)}
        for width in (5, 9):
            clusters = groups_at(bodies, width)
            shared = DomainStarts(oracle, clusters)
            counts = {0: slots, **Counter(sizes)}
            eligible = [*( (bag, 0, int(not shared.fits(1, bag))) for bag in old.strict()),
                        *((bag, len(bag), int(not shared.fits(2, bag))) for bag in old.strict(2)
                           if len(bag) in sizes and not menus[bag])]
            by_bag = {}
            for bag, kind, cost in eligible:
                masks = literal_domains(bodies, bag, 2 if kind else 1)
                pool = vectors(len(bag), 2 if kind else 1)
                literal = not all(
                    any(all(masks[p] & (1 << i) for p in group) for i in range(len(pool)))
                    for group in clusters)
                assert literal == bool(cost)
                by_bag[bag] = kind, cost
            exact = None
            for cover in all_partitions(n, slots + len(sizes)):
                if not all(bag in by_bag for bag in cover):
                    continue
                counted = Counter(by_bag[bag][0] for bag in cover)
                if counted == counts:
                    score = sum(by_bag[bag][1] for bag in cover)
                    exact = score if exact is None else min(exact, score)
            if set(counts) != {kind for _, kind, _ in eligible}:
                found, chosen = {"lower_bound": 0}, None
            else:
                found, chosen = optimize(n, eligible, counts, deadline, 3)
            assert (chosen is None) == (exact is None)
            if chosen is not None:
                assert sum(cost for _, _, cost in chosen) == exact
                assert found["lower_bound"] <= exact
                assert chosen_witness(chosen, bodies, bodies, clusters)["cost"] == exact
            rows.append({"fixture": name, "width": width, "exact": exact,
                         "bound": found["lower_bound"], "columns": len(eligible)})
    result = {"utc": utc, "fixtures": rows, "cpu_seconds": time.process_time() - start}
    write_json(OUT / "repairs_qualification.json", result)
    print("qualified repairs", len(rows), result["cpu_seconds"], flush=True)


def run(arm, utc, cpu):
    start = time.process_time()
    deadline = start + cpu
    bodies, csv = physical_bodies(), csv_bodies()
    assert bodies == csv
    n, slots, sizes, _, _, strict, broad = load_menu(BULK / "independent_csv.txt")
    assert n == 83 and slots == 24 and sizes == [4, 5, 5]
    assert (BULK / "independent_csv.txt").read_bytes() == (BULK / "independent_physical.txt").read_bytes()
    groups = groups_at(csv, ARMS[arm])
    first = BitStarts(bodies, n, groups, deadline)
    second = DomainStarts(OffsetOracle(csv, n, deadline), groups)
    entries = []
    for kind, menu in ((0, strict), (4, [b for b in broad if len(b) == 4]),
                       (5, [b for b in broad if len(b) == 5])):
        lead = 2 if kind else 1
        for bag in menu:
            bounded(deadline)
            good = first.fits(lead, bag)
            assert good == second.fits(lead, bag)
            entries.append((bag, kind, int(not good)))
    costs_by_type = Counter(f"type_{kind}_repair_{cost}" for _, kind, cost in entries)
    best = None
    entries_by_bag = {bag: (bag, kind, cost) for bag, kind, cost in entries}
    prior = read_json(OUT / "cover_independent.json")
    assert prior["verified_strict_floor"]["floor"] >= 38
    for row in prior["patterns"]:
        if row["grade"] == "FEASIBLE":
            initial = [entries_by_bag[tuple(bag)] for bag, _, _ in row["witness"]["bags"]]
            if best is None or sum(c for _, _, c in initial) < sum(c for _, _, c in best):
                best = initial
    assert best is not None
    floors, selected = optimize(n, entries, {0: 24, 4: 1, 5: 2}, deadline, 150)
    if selected is not None and sum(c for _, _, c in selected) < sum(c for _, _, c in best):
        best = selected

    def snapshot(attempts):
        checked = chosen_witness(best, bodies, csv, groups)
        assert floors["lower_bound"] <= checked["cost"]
        data = {"utc": utc, "arm": arm, "cost_catalog": costs_by_type, "optimizer": floors,
                "witness": checked, "upper_bound": checked["cost"],
                "proof_attempts": attempts, "exact": floors["lower_bound"] == checked["cost"],
                "lower_bound": floors["lower_bound"], "cpu_seconds": time.process_time() - start}
        write_json(OUT / f"repairs_{arm}.json", data)
        print(arm, "repairs", data["lower_bound"], data["upper_bound"], "cpu", data["cpu_seconds"],
              flush=True)

    attempts = []
    snapshot(attempts)
    # Try proving the strongest possible next budget, or improve the upper witness.
    while floors["lower_bound"] < sum(c for _, _, c in best) and time.process_time() < deadline - 22:
        bound = sum(c for _, _, c in best) - 1
        clauses = clauses_for(n, strict, broad)
        assert clauses is not None
        ordered = [entries_by_bag[bag] for bag in [*strict, *broad]]
        terms = [j for j, (_, _, cost) in enumerate(ordered, 1) if cost]
        top = max(max(map(abs, clause)) for clause in clauses if clause)
        cost_condition = CardEnc.atmost(terms, bound=bound, top_id=top, encoding=EncType.seqcounter)
        clauses.extend(cost_condition.clauses)
        cutoff = min(deadline - 8, time.process_time() + 50)
        model, true, proof = certified_sat(clauses, cutoff)
        if model is True:
            best = [entry for j, entry in enumerate(ordered, 1) if j in true]
            assert sorted(a for bag, _, _ in best for a in bag) == list(range(n))
            assert Counter(kind for _, kind, _ in best) == {0: 24, 4: 1, 5: 2}
            assert sum(cost for _, _, cost in best) <= bound
            attempts.append({"budget": bound, "grade": "FEASIBLE"})
            snapshot(attempts)
            continue
        if model is False:
            count = verify_rup(clauses, proof, cutoff)
            if count is not None:
                blob = ("\n".join(proof) + "\n").encode()
                path = BULK / f"repairs_{arm}_{bound}.drup"
                path.write_bytes(blob)
                floors["lower_bound"] = bound + 1
                attempts.append({"budget": bound, "grade": "REFUTED", "rup_steps": count,
                                 "proof_file": path.name, "proof_sha256": hashlib.sha256(blob).hexdigest()})
                snapshot(attempts)
                break
        attempts.append({"budget": bound, "grade": "UNKNOWN"})
        snapshot(attempts)
        break


def main():
    parser = ArgumentParser()
    parser.add_argument("arm", choices=("qualify", "first9", "first5"))
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", default=420, type=float)
    args = parser.parse_args()
    if args.arm == "qualify":
        qualify(args.utc)
    else:
        run(args.arm, args.utc, args.cpu)


if __name__ == "__main__":
    main()
