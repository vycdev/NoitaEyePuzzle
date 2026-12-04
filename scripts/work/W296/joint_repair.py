"""Certified bounds on joint incidence deletions for the necessary XOR condition."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import floor
import random
import resource
from time import monotonic, process_time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, OptimizeWarning, linprog, milp
from scipy.sparse import coo_array

from algebra import Arrow, cancel_witness, set_bits, xor_columns, xor_rows
from cell_repair import row_groups
from frontier import xor_graph
from inputs import GLYPHS, RESULTS, eyes, retained_ids, save

DENOMINATOR = 1_000_000
SEED = 2026120429608


def grouped(arrows, row_count, ids):
    return [g for row in range(row_count)
            for g in row_groups(arrows, [i for i in ids if arrows[i].row == row])]


def group_arrays(physical, groups, glyph_count):
    representatives = [physical[g.ids[0]] for g in groups]
    coefficients = [(1 << a.source) ^ (1 << a.target) ^ (1 << (glyph_count + a.row))
                    for a in representatives]
    return representatives, [len(g.ids) for g in groups], coefficients


def prime_clauses(representatives, coeff, row_count):
    by_row = [[i for i, a in enumerate(representatives) if a.row == m] for m in range(row_count)]
    single = set()
    nonconflicts = []
    for row in by_row:
        remaining = []
        for i, j in combinations(row, 2):
            pair = coeff[i] ^ coeff[j]
            if pair.bit_count() == 2:
                single.add((i, j))
            else:
                remaining.append((i, j, pair))
        nonconflicts.append(remaining)
    two = set()
    for left, right in combinations(nonconflicts, 2):
        for i, j, vector in left:
            for a, b, other in right:
                if (vector ^ other).bit_count() == 2:
                    two.add((i, j, a, b))
    return single, two


def physical_cut(physical, groups, support):
    ids = [groups[i].ids[0] for i in support]
    parity = set()
    for i in ids:
        a = physical[i]
        parity.symmetric_difference_update({a.source})
        parity.symmetric_difference_update({a.target})
    assert len(parity) == 2
    cancel_witness(physical, set(ids), ids, sorted(parity))


def greedy(order, coeff, glyph_count, row_count):
    # Replacing a pivot in every coordinate form projects into the quotient
    # after adding the retained equation.
    forms = [1 << i for i in range(glyph_count + row_count)]
    kept = []
    for group in order:
        residue = 0
        for bit in set_bits(coeff[group]):
            residue ^= forms[bit]
        if residue:
            pivot = residue & -residue
            candidate = [x ^ residue if x & pivot else x for x in forms]
            if len(set(candidate[:glyph_count])) != glyph_count:
                continue
            forms = candidate
        kept.append(group)
    return tuple(sorted(kept))


def initial_retention(weights, coeff, glyph_count, row_count, seed, breadth, reinsertion):
    rng = random.Random(seed)
    universe = list(range(len(weights)))
    best = ()

    def better(first, second):
        a, b = sum(weights[i] for i in first), sum(weights[i] for i in second)
        return a > b or (a == b and first < second)

    for i in range(breadth):
        order = universe.copy()
        rng.shuffle(order)
        if i < breadth // 2:
            order.sort(key=lambda j: -weights[j])
        kept = greedy(order, coeff, glyph_count, row_count)
        if better(kept, best):
            best = kept

    for i in range(reinsertion):
        removed = set(rng.sample(best, min(len(best), (4, 8, 16, 24)[i % 4])))
        fixed = [j for j in best if j not in removed]
        rest = sorted(set(universe) - set(fixed))
        rng.shuffle(rest)
        if i % 2:
            rest.sort(key=lambda j: -weights[j])
        kept = greedy(fixed + rest, coeff, glyph_count, row_count)
        if better(kept, best):
            best = kept
    return best


def physical_upper(physical, groups, kept, glyph_count, row_count):
    ids = sorted(i for group in kept for i in groups[group].ids)
    _, classes = xor_columns(physical, glyph_count, row_count, ids[::-1])
    assert not classes
    return sum(len(group.ids) for group in groups) - len(ids)


def inequalities(clauses, budgets):
    return [(tuple((i, 1) for i in cut), 1, None) for cut in sorted(clauses)] + budgets


def matrix(entries, count):
    r, c, data, rhs = [], [], [], []
    for row, (coeff, minimum, _) in enumerate(entries):
        rhs.append(minimum)
        for group, value in coeff:
            r.append(row)
            c.append(group)
            data.append(value)
    return coo_array((data, (r, c)), shape=(len(entries), count), dtype=float).tocsc(), np.array(rhs, dtype=float)


def verify_dual(weights, evidence):
    loads = [0] * len(weights)
    numerator = 0
    for cut in evidence:
        penalty = cut["numerator"]
        assert penalty > 0
        numerator += penalty * cut["rhs"]
        for gid, coeff in cut["terms"]:
            loads[gid] += penalty * coeff
    assert all(0 <= load <= limit * DENOMINATOR for load, limit in zip(loads, weights))
    return (numerator + DENOMINATOR - 1) // DENOMINATOR


def lp_certificate(weights, entries):
    if not entries:
        return 0, []
    a, b = matrix(entries, len(weights))
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options detected.*")
        lp = linprog(weights, A_ub=-a, b_ub=-b, bounds=(0, None), method="highs",
                     options={"threads": 1, "time_limit": 8})
    if not lp.success:
        return 0, []
    rational = [max(0, floor(-y * DENOMINATOR)) for y in lp.ineqlin.marginals]
    masses = [0] * len(weights)
    for (terms, _, _), y in zip(entries, rational):
        for gid, coeff in terms:
            masses[gid] += coeff * y

    smaller, larger = 1, 1
    for limit, mass in zip(weights, masses):
        cap = limit * DENOMINATOR
        if cap * larger < mass * smaller:
            smaller, larger = cap, mass
    if smaller < larger:
        rational = [y * smaller // larger for y in rational]
    proof = [{"terms": terms, "rhs": rhs, "kind": kind, "numerator": y}
             for (terms, rhs, kind), y in zip(entries, rational) if y]
    return verify_dual(weights, proof), proof


def select_clashes(representatives, glyph_count, kept, existing):
    _, groups, traces = xor_rows(representatives, glyph_count, kept)
    all_support = set()
    for labels, trace in zip(groups, traces):
        full = [0, *trace]
        for left, right in combinations(full, 2):
            indices = tuple(set_bits(left ^ right))
            if indices not in existing:
                all_support.add(indices)
    return bool(groups), sorted(all_support, key=lambda x: (len(x), x))[:128]


def mk_budgets(physical, groups, prior):
    if prior is None:
        return []
    per_row = [tuple((i, len(g.ids)) for i, g in enumerate(groups) if physical[g.ids[0]].row == r)
               for r in range(len(prior["rows"]))]
    minima = [r["minimum_local_deletions"] for r in prior["rows"]]
    result = [(terms, minima[r], ("row", r)) for r, terms in enumerate(per_row) if minima[r]]
    seen = set()
    for a, b in prior["disjoint_extra_pairs"]:
        i, j = int(a[1:]) - 1, int(b[1:]) - 1
        assert i < j and not seen & {i, j}
        seen.update((i, j))
        result.append((per_row[i] + per_row[j], minima[i] + minima[j] + 1, ("pair", i, j)))
    return result


def search(physical, groups, glyph_count, row_count, prior, seed, rounds, call_seconds, controls=False):
    reps, weights, coeff = group_arrays(physical, groups, glyph_count)
    singles, doubles = prime_clauses(reps, coeff, row_count)
    cuts = singles | doubles
    for clause in cuts:
        physical_cut(physical, groups, clause)
    expanded = 0
    budgets = mk_budgets(physical, groups, prior)
    breadth, reinsertion = (24, 48) if controls else (96, 384)
    best = initial_retention(weights, coeff, glyph_count, row_count, seed, breadth, reinsertion)
    upper = physical_upper(physical, groups, best, glyph_count, row_count)
    initial_upper = upper
    lower, lower_proof = lp_certificate(weights, inequalities(cuts, budgets))
    initial_lower = lower
    row_bound = prior["pair_adjusted_lower_bound"] if prior else 0
    integer_calls = []
    stop_label = "round_cap"

    for ordinal in range(rounds):
        if max(lower, row_bound) == upper:
            stop_label = "verified_bounds_met"
            break
        if not upper:
            stop_label = "zero_omissions"
            break
        rows = inequalities(cuts, budgets)
        a, b = matrix(rows + [(tuple(enumerate(weights)), 0, None)], len(weights))
        b[-1] = -np.inf
        ends = np.full(len(b), np.inf)
        ends[-1] = upper - 1
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=RuntimeWarning,
                                    message="Unrecognized options detected.*")
            trial = milp(weights, integrality=np.ones(len(weights)),
                         bounds=Bounds(0, 1), constraints=LinearConstraint(a, b, ends),
                         options={"threads": 1, "time_limit": call_seconds, "mip_rel_gap": 0.0})
        event = {"ordinal": ordinal, "status": int(trial.status)}
        integer_calls.append(event)
        if trial.x is None:
            stop_label = "no_optimizer_candidate"
            break
        deletion = [int(x) for x in np.rint(trial.x)]
        assert all(x in (0, 1) for x in deletion)
        assert all(sum(deletion[i] * w for i, w in terms) >= rhs for terms, rhs, _ in rows)
        cost = sum(w * d for w, d in zip(weights, deletion))
        assert cost < upper
        event["candidate_deletion_cost"] = cost
        kept = tuple(i for i, omit in enumerate(deletion) if not omit)
        bad, added = select_clashes(reps, glyph_count, kept, cuts)
        event["new_collision_witnesses"] = len(added)
        if not bad:
            assert physical_upper(physical, groups, kept, glyph_count, row_count) == cost
            upper, best = cost, kept
        else:
            assert added
            for cut in added:
                physical_cut(physical, groups, cut)
            cuts.update(added)
            expanded += len(added)
            on = sorted(kept, key=lambda i: (-weights[i], i))
            off = sorted((i for i, omit in enumerate(deletion) if omit), key=lambda i: (-weights[i], i))
            adjusted = greedy(on + off, coeff, glyph_count, row_count)
            adjusted_cost = sum(weights) - sum(weights[i] for i in adjusted)
            if adjusted_cost < upper:
                assert physical_upper(physical, groups, adjusted, glyph_count, row_count) == adjusted_cost
                upper, best = adjusted_cost, adjusted
        if ordinal % 6 == 5:
            bound, proof = lp_certificate(weights, inequalities(cuts, budgets))
            if bound > lower:
                lower, lower_proof = bound, proof

    bound, proof = lp_certificate(weights, inequalities(cuts, budgets))
    if bound > lower:
        lower, lower_proof = bound, proof
    assert verify_dual(weights, lower_proof) == lower <= upper
    assert physical_upper(physical, groups, best, glyph_count, row_count) == upper
    return {
        "seed": seed, "initial_upper": initial_upper,
        "initial_dual_lower": initial_lower, "dual_lower": lower, "prior_lower": row_bound,
        "certified_lower": max(lower, row_bound), "verified_upper": upper,
        "retained_groups": best, "dual": lower_proof,
        "initial_two_group_witnesses": len(singles), "initial_four_group_witnesses": len(doubles),
        "new_witnesses": expanded, "calls": integer_calls, "stop": stop_label,
    }


def qualify():
    rng = random.Random(SEED)
    calls = exact_closed = intervals = 0
    for ordinal in range(24):
        arrows = []
        chart = rng.sample(range(8), 6)
        reverse = {value: glyph for glyph, value in enumerate(chart)}
        for row in range(3):
            mask = rng.randrange(1, 8)
            eligible = [g for g in range(6) if chart[g] ^ mask in reverse]
            chosen = rng.sample(eligible, rng.randint(2, min(len(eligible), 3)))
            targets = [reverse[chart[x] ^ mask] for x in chosen]
            if ordinal % 2 and row == 0:
                targets[0] = rng.choice(sorted(set(range(6)) - set(targets)))
            for offset, (x, y) in enumerate(zip(chosen, targets)):
                arrows.extend([Arrow(row, offset, x, y)] * rng.randint(1, 3))
        groups = grouped(arrows, 3, range(len(arrows)))
        assert len(groups) <= 9
        weights = [len(g.ids) for g in groups]
        total = sum(weights)
        optimum = total
        for subset in range(1 << len(groups)):
            group_ids = list(set_bits(subset))
            ids = [groups[i].ids[0] for i in group_ids]
            if not xor_graph(arrows, 6, ids)[1]:
                optimum = min(optimum, total - sum(weights[i] for i in group_ids))
            intervals += 1
        receipt = search(arrows, groups, 6, 3, None, SEED + ordinal, 24, 2, controls=True)
        assert receipt["certified_lower"] <= optimum == receipt["verified_upper"], (ordinal, optimum, receipt)
        calls += len(receipt["calls"])
        exact_closed += receipt["certified_lower"] == receipt["verified_upper"]
    rng = random.Random(2026120429609)
    separator_calls = separator_cases = 0
    for ordinal in range(12):
        rows = 3 + ordinal % 2
        n = 2 * rows + 1
        labels = rng.sample(range(n), n)
        arrows = [
            Arrow(j % rows, j, labels[j], labels[j + 1])
            for j in range(n - 1) for _ in range(rng.randint(1, 3))
        ]
        groups = grouped(arrows, rows, range(len(arrows)))
        total = len(arrows)
        exact = total
        for subset in range(1 << len(groups)):
            group_ids = list(set_bits(subset))
            ids = [groups[i].ids[0] for i in group_ids]
            if not xor_graph(arrows, n, ids)[1]:
                exact = min(exact, total - sum(len(groups[i].ids) for i in group_ids))
            intervals += 1
        receipt = search(arrows, groups, n, rows, None, SEED + ordinal, 24, 2, controls=True)
        assert not receipt["initial_two_group_witnesses"] and not receipt["initial_four_group_witnesses"]
        assert receipt["certified_lower"] == receipt["verified_upper"] == exact
        assert receipt["new_witnesses"] > 0 and len(receipt["calls"]) > 0
        separator_calls += len(receipt["calls"])
        separator_cases += 1
    return {"packets": 24, "subsets_checked": intervals, "optimizer_calls": calls,
            "exact_verifier_intervals": exact_closed, "lazy_separator_paths": separator_cases,
            "lazy_separator_calls": separator_calls}


def audit_arm(physical, groups, glyphs, rows, prior, receipt):
    weights = [len(g.ids) for g in groups]
    catalogue = [(terms, rhs, kind) for terms, rhs, kind in mk_budgets(physical, groups, prior)]
    for evidence in receipt["dual"]:
        terms = tuple(tuple(entry) for entry in evidence["terms"])
        kind = tuple(evidence["kind"]) if evidence["kind"] is not None else None
        if kind is None:
            assert evidence["rhs"] == 1 and all(coeff == 1 for _, coeff in terms)
            physical_cut(physical, groups, [i for i, _ in terms])
        else:
            assert (terms, evidence["rhs"], kind) in catalogue
    assert verify_dual(weights, receipt["dual"]) == receipt["dual_lower"]
    assert physical_upper(physical, groups, receipt["retained_groups"], glyphs, rows) == receipt["verified_upper"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    replay = parser.parse_args().replay
    resource.setrlimit(resource.RLIMIT_CPU, (750, 751))
    start, cpu = monotonic(), process_time()
    q = None if replay else qualify()
    if q is not None:
        print("qualification", q, flush=True)
    prior = json.loads((RESULTS / "cell_repair.json").read_text())["incidence_bounds"]
    passages, _, physical, _ = eyes()
    out = {}
    for trim in (0, 4):
        ids = retained_ids(physical, passages, trim, -1)
        groups = grouped(physical, len(passages), ids)
        old = prior[str(trim)]
        if replay:
            receipt = json.loads((RESULTS / f"joint_trim{trim}.json").read_text())
        else:
            receipt = search(physical, groups, GLYPHS, len(passages), old, SEED + trim, 36, 10)
            receipt["qualification"] = q
            receipt["incidence_ids_by_group"] = [list(g.ids) for g in groups]
            receipt["timing_cumulative"] = {"seconds": monotonic() - start, "cpu_seconds": process_time() - cpu}
            save(f"joint_trim{trim}.json", receipt)
        assert receipt["incidence_ids_by_group"] == [list(g.ids) for g in groups]
        audit_arm(physical, groups, GLYPHS, len(passages), old, receipt)
        out[trim] = {k: receipt[k] for k in ("certified_lower", "verified_upper", "stop")}
        print(trim, out[trim], receipt["timing_cumulative"], flush=True)
    if replay:
        save("joint_replay.json", {"proofs_replayed": out, "cpu_seconds": process_time() - cpu})


if __name__ == "__main__":
    main()
