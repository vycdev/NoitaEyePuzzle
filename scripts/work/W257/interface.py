"""Eliminate, solve and certify every strict residual at the 14-label interface."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import time
import warnings

import numpy as np
from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose4, Minisat22
from scipy.optimize import OptimizeWarning, linprog
from scipy.sparse import coo_array

from catalog import BULK, OUT, read_json, write_json

SCALE = 1_000_000


def mask(group):
    return sum(1 << a for a in group)


def labels(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def load_menu(path):
    rows = [list(map(int, row.split())) for row in path.read_text().splitlines()]
    n, strict, group_count, optional_n, weight_count, strict_count, broad_count, _ = rows[0]
    sizes, optional = rows[1:3]
    assert len(optional) == optional_n and len(sizes) == group_count
    weights = [(row[0], row[1:]) for row in rows[3:3 + weight_count]]
    groups = []
    for row in rows[3 + weight_count:]:
        assert len(row) == row[0] + 1 and len(set(row[1:])) == row[0]
        groups.append(tuple(row[1:]))
    assert len(groups) == strict_count + broad_count
    return n, strict, sizes, optional, weights, groups[:strict_count], groups[strict_count:]


def bridge_cases(n, strict, sizes, option, groups, joined, lower_bounds, broad_groups):
    optional = mask(option)
    mandatory = ((1 << n) - 1) ^ optional
    assert all((mask(group) & optional).bit_count() <= 1 for group in groups)
    assert {(a,) for a in option} <= set(groups)
    strict_only = [(mask(group), group) for group in groups if not (mask(group) & optional)]
    interface = [(mask(group), group) for group in groups
                 if len(group) > 1 and mask(group) & optional]
    interaction_labels = tuple(labels(mask(a for a in option if
                                          any(bits & (1 << a) for bits, _ in interface))))
    assert tuple(joined["interface_labels"]) == interaction_labels
    local = {a: 1 << i for i, a in enumerate(interaction_labels)}
    compatible = {}
    broad_groups = set(broad_groups)
    for row in joined["patterns"]:
        broad = [tuple(group) for group in row["bags"]]
        assert set(broad) <= broad_groups and sorted(map(len, broad)) == sizes
        loose = sorted(a for bag in broad for a in bag)
        assert len(set(loose)) == sum(sizes) and set(loose) <= set(option)
        assert all(sum(weights[a] for a in loose) >= limit for limit, weights in lower_bounds)
        assert row["mask"] == sum(local.get(a, 0) for a in loose) and row["count"] > 0
        compatible[row["mask"]] = broad
    assert sum(row["count"] for row in joined["patterns"]) == joined["exceptional_pass"]
    residual_slots = strict - (len(option) - sum(sizes))
    residuals = defaultdict(list)
    counts = Counter()

    def examine(used, selection):
        counts["pairwise_disjoint"] += 1
        chosen_optional = sum(local.get(a, 0) for a in labels(used & optional))
        witnesses = [broad for flags, broad in compatible.items() if not (flags & chosen_optional)]
        if not witnesses:
            counts["incompatible_with_broad"] += 1
            return
        remainder = mandatory & ~used
        residuals[remainder].append((selection, witnesses[0]))
        counts["compatible_with_broad"] += 1

    def enumerate_choices(index, used, selection):
        if index == len(interface):
            examine(used, selection)
            return
        enumerate_choices(index + 1, used, selection)
        bits, group = interface[index]
        if not bits & used:
            enumerate_choices(index + 1, used | bits, (*selection, group))

    enumerate_choices(0, 0, ())
    counts.update(interface_columns=len(interface), strict_only_columns=len(strict_only),
                  distinct_residuals=len(residuals), residual_slots=residual_slots,
                  raw_interface_subsets=1 << len(interface))
    return strict_only, residuals, counts


def condition(remainder, slots, strict_only):
    """Propagate only mandatory labels whose entire surviving incidence is empty or unit."""
    forced = []
    columns = [(bits, group) for bits, group in strict_only if bits & remainder == bits]
    while True:
        if not (slots <= remainder.bit_count() <= 5 * slots) or slots < 0:
            return remainder, slots, columns, forced, ["size"]
        if not remainder:
            return remainder, slots, columns, forced, ["empty"]
        support = {a: [] for a in labels(remainder)}
        for bits, group in columns:
            for a in group:
                support[a].append((bits, group))
        pivot = min(support, key=lambda a: (len(support[a]), a))
        if not support[pivot]:
            return remainder, slots, columns, forced, ["unsupported", pivot]
        if len(support[pivot]) > 1:
            return remainder, slots, columns, forced, None
        bits, group = support[pivot][0]
        forced.append((pivot, group))
        remainder ^= bits
        slots -= 1
        columns = [(other, row) for other, row in columns if not other & bits]


def integer_bound(remainder, slots, columns):
    positions = {a: i for i, a in enumerate(labels(remainder))}
    irow, icol = [], []
    for row, (_, group) in enumerate(columns):
        irow.extend([row] * len(group))
        icol.extend(positions[a] for a in group)
    matrix = coo_array((np.ones(len(irow)), (irow, icol)), shape=(len(columns), len(positions))).tocsc()
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options")
        found = linprog(-np.ones(len(positions)), A_ub=matrix, b_ub=np.ones(len(columns)),
                        bounds=(-5, 5), method="highs", options={"time_limit": 4.0, "threads": 1})
    if not found.success:
        return None, None
    fit = -float(found.fun)
    w = dict(zip(positions, [round(x * SCALE) for x in found.x], strict=True))
    capacity = max(1, max(sum(w[a] for a in group) for _, group in columns))
    if sum(w.values()) > slots * capacity:
        return {"weights": list(w.values()), "capacity": capacity}, fit
    return None, fit


def clause_menu(remainder, slots, columns, anchor=0):
    """True variable j chooses the jth exact residual column; all additions are cardinality clauses."""
    counter = len(columns)
    clauses = []
    for a in labels(remainder):
        terms = [j for j, (bits, _) in enumerate(columns, 1) if bits & (1 << a)]
        encoded = CardEnc.equals(terms, bound=1, top_id=counter, encoding=EncType.seqcounter)
        clauses.extend(encoded.clauses)
        counter = max(counter, encoded.nv)
    free = [j for j, (bits, _) in enumerate(columns, 1) if not bits & anchor]
    encoded = CardEnc.equals(free, bound=slots - anchor.bit_count(), top_id=counter,
                             encoding=EncType.seqcounter)
    clauses.extend(encoded.clauses)
    return clauses


def proof_check(clauses, proof):
    """Check reverse unit propagation using a separate engine without calling solve()."""
    count = 0
    with Minisat22(bootstrap_with=clauses, use_timer=True) as checker:
        for record in proof:
            if record.startswith("d "):
                continue  # Retaining a deleted clause leaves subsequent RUP implications sound.
            items = list(map(int, record.split()))
            assert items and items[-1] == 0 and 0 not in items[:-1]
            new = items[:-1]
            # In particular, with no assumptions this tests root-level contradiction only.
            admissible, _ = checker.propagate(assumptions=[-lit for lit in new])
            if admissible:
                return None
            count += 1
            if not new:
                return count
            checker.add_clause(new)
    return None


def solve_residual(remainder, slots, columns, conflict_cap, save_path, deadline, anchor=0):
    clauses = clause_menu(remainder, slots, columns, anchor)
    with Glucose4(bootstrap_with=clauses, with_proof=True) as solver:
        solver.conf_budget(conflict_cap)
        answer = solver.solve_limited()
        if answer is None:
            return {"grade": "UNKNOWN", "conflicts": solver.accum_stats()["conflicts"]}, None
        if answer:
            true = set(solver.get_model())
            chosen = [group for literal, (_, group) in enumerate(columns, 1) if literal in true]
            assert len(chosen) == slots and sorted(a for group in chosen for a in group) == list(labels(remainder))
            return {"grade": "SAT"}, chosen
        proof = solver.get_proof()
    if time.process_time() >= deadline:
        return {"grade": "UNKNOWN", "reason": "proof replay cap"}, None
    replayed = proof_check(clauses, proof)
    if replayed is None:
        return {"grade": "UNKNOWN", "reason": "proof did not replay by RUP"}, None
    with save_path.open("w", encoding="utf-8") as handle:
        handle.write("\n".join(proof) + "\n")
    return {"grade": "REFUTED", "rup_steps": replayed, "proof": save_path.name,
            "clauses": len(clauses)}, None


def full_witness(original, forced, chosen, residuals, optional):
    interface, broad = residuals[original][0]
    singles = set(optional) - {a for group in [*interface, *broad] for a in group}
    strict = [*interface, *(group for _, group in forced), *chosen, *((a,) for a in sorted(singles))]
    assert len(strict) == 24 and len({a for group in [*strict, *broad] for a in group}) == 83
    return {"status": "SAT", "strict_bags": strict, "exceptional_bags": broad}


def run(menu, joined, deadline, conflict_cap, utc):
    n, slots, sizes, optional, weights, strict, broad = load_menu(menu)
    only, residuals, counts = bridge_cases(n, slots, sizes, optional, strict, joined, weights, broad)
    conditioned = defaultdict(list)
    decisions = []
    witness = None
    for original in sorted(residuals):
        remainder, slots, columns, forced, grade = condition(original, counts["residual_slots"], only)
        if grade == ["empty"]:
            witness = full_witness(original, forced, [], residuals, optional)
            break
        if grade:
            decisions.append({"originals": [str(original)], "grade": "REFUTED",
                              "source": grade, "forced": forced})
            continue
        conditioned[remainder, slots].append((original, forced, columns))

    ranked = sorted(conditioned, key=lambda case: (len(conditioned[case][0][2]), case))
    for index, (remainder, slots) in enumerate(ranked):
        if witness or time.process_time() >= deadline - 5:
            break
        cases = conditioned[remainder, slots]
        originals = [str(x[0]) for x in cases]
        original, forced, columns = cases[0]
        proof, value = integer_bound(remainder, slots, columns)
        row = {"originals": originals, "conditioned": str(remainder), "slots": slots,
               "columns": len(columns), "lp": value}
        if proof:
            row.update(grade="REFUTED", weight=proof)
        else:
            result, chosen = solve_residual(remainder, slots, columns, conflict_cap,
                                            BULK / f"residual_{index:03d}.drup", deadline)
            row.update(result)
            if chosen is not None:
                witness = full_witness(original, forced, chosen, residuals, optional)
        decisions.append(row)
        if index % 20 == 0:
            print(f"residual {index}/{len(ranked)} {row['grade']} lp={value}", flush=True)

    grades = Counter()
    selections = Counter()
    used = set()
    for row in decisions:
        for value in row["originals"]:
            original = int(value)
            assert original not in used
            used.add(original)
            grade = row["grade"]
            grades[grade] += 1
            selections[grade] += len(residuals[original])
    grades["PENDING"] = len(residuals) - sum(grades.values())
    selections["PENDING"] = counts["compatible_with_broad"] - sum(selections.values())
    result = {"utc": utc, "counts": counts, "residuals_by_grade": grades, "selections_by_grade": selections,
              "after_forcing": len(conditioned), "decisions": decisions,
              "status": "SAT" if witness else "UNSAT" if grades["REFUTED"] == len(residuals) else "UNKNOWN",
              "cpu_seconds": time.process_time()}
    if witness:
        result.update(witness)
    write_json(OUT / "interface.json", result)
    print(result["status"], dict(counts), dict(grades), dict(selections), flush=True)


def verify(menu, joined):
    n, slots, sizes, optional, weights, strict, broad = load_menu(menu)
    only, residuals, counts = bridge_cases(n, slots, sizes, optional, strict, joined, weights, broad)
    result = read_json(OUT / "interface.json")
    assert result["counts"] == counts
    replayed = Counter()
    covered = set()
    for row in result["decisions"]:
        for value in row["originals"]:
            original = int(value)
            assert original in residuals and original not in covered
            covered.add(original)
            remainder, slots, columns, forced, grade = condition(original, counts["residual_slots"], only)
            if row["grade"] != "REFUTED":
                replayed["unproved"] += 1
            elif "source" in row:
                assert row["source"] == grade and grade[0] in ("unsupported", "size")
                assert [(pivot, tuple(group)) for pivot, group in row["forced"]] == forced
                replayed["forced_obstructions"] += 1
            elif "weight" in row:
                bound = row["weight"]
                assert row["slots"] == slots and int(row["conditioned"]) == remainder
                weights = dict(zip(labels(remainder), bound["weights"], strict=True))
                capacity = bound["capacity"]
                assert all(type(v) is int for v in weights.values()) and capacity >= 1
                assert all(sum(weights[a] for a in group) <= capacity for _, group in columns)
                assert sum(weights.values()) > slots * capacity
                replayed["integer_weight_obstructions"] += 1
            else:
                clauses = clause_menu(remainder, slots, columns)
                assert len(clauses) == row["clauses"] and row["slots"] == slots
                assert int(row["conditioned"]) == remainder
                proof = (BULK / row["proof"]).read_text().splitlines()
                assert proof_check(clauses, proof) == row["rup_steps"]
                replayed["rup_obstructions"] += 1
    replayed["unexamined"] = len(residuals) - len(covered)
    verified = replayed["integer_weight_obstructions"] + replayed["forced_obstructions"] + replayed["rup_obstructions"]
    assert verified == result["residuals_by_grade"].get("REFUTED", 0)
    return {"checked_residuals": replayed, "complete_refutation": verified == len(residuals)}


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("run", "verify"))
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", type=int, default=235)
    parser.add_argument("--conflicts", type=int, default=6000)
    args = parser.parse_args()
    menu = BULK / "checked.txt"
    joined = read_json(OUT / "join.json")
    if args.stage == "run":
        run(menu, joined, time.process_time() + args.cpu, args.conflicts, args.utc)
    else:
        replay = verify(menu, joined)
        write_json(OUT / "interface_replay.json", {"utc": args.utc, "cpu_seconds": time.process_time(),
                                                 **replay})
        print(replay, flush=True)


if __name__ == "__main__":
    main()
