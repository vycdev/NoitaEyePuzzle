"""Measure how many phase-0 boundary triplets must be omitted."""

import argparse
from itertools import combinations

from common import GEN, LABELS, RESULTS, cpu, load, prefix_check, reference, replay, save, sha, sha_formula
from guarded import Guarded, compare, engine, independent, model_holds, proof_lines, timed_solve
from long_windows import admitted, suggestions
from native_replay import native
from pysat.solvers import Minisat22
from qualify392 import charts, literal, write_proof
from search import geometry


def tagged(rows, sites):
    slots = {key: i for i, key in enumerate(sites)}
    offset = len(sites)
    result = {}
    for key, row in rows.items():
        result[key] = tuple(
            (slots[key] if index == 0 and key in slots else offset + raw, triplet)
            for index, (raw, triplet) in enumerate(row)
        )
    return result


def build(primary, physical, sites, labels=LABELS, anchor=64):
    left, right = tagged(primary, sites), tagged(physical, sites)
    assert left == right
    base = Guarded(left, 0, len(sites), labels, anchor)
    other, top = independent(right, 0, len(sites), labels, anchor)
    compare(base, other, top)
    flags = {key: base.gates[i] for i, key in enumerate(sites)}
    return base, other, top, flags


def drop(rows, omitted):
    return {key: left for key, row in rows.items() if (left := row[int(key in omitted):])}


def bound_units(flags, count, forced=()):
    return list(combinations(flags.values(), count + 1)) + [(flags[key],) for key in forced]


def qualification():
    labels = (0, 1, 2, 3)
    rows = {str(i): ((0, (a, b, a)),) for i, (a, b) in enumerate(combinations(labels, 2))}
    sites = list(rows)
    base, rebuilt, _, flags = build(rows, rows, sites, labels, 0)
    candidates = charts(labels, 0)
    results = []
    for count in (0, 1):
        possible = any(literal(drop(rows, omitted), chart)
                       for k in range(count + 1) for omitted in combinations(sites, k)
                       for chart in candidates)
        clauses = rebuilt + bound_units(flags, count)
        with Minisat22(bootstrap_with=clauses) as kernel:
            found = kernel.solve()
            assert found == possible == bool(count)
            if found:
                model = kernel.get_model()
                model_holds(clauses, [], model)
                omitted = [key for key, flag in flags.items() if flag not in model]
                assert len(omitted) == 1
                kept = drop(rows, omitted)
                witness = base.witness(model, kept)
                replay(kept, witness["chart"], witness["states"], labels, 0)
                prefix_check(kept, witness)
        results.append({"omissions_at_most": count, "finite_oracle": possible, "solver": found})
    return results


def try_count(primary, physical, permanent, base, independent_base, top, flags, count, forced, seconds, i):
    started = cpu()
    selector = bound_units(flags, count, forced)
    formula = independent_base + selector
    lemmas = admitted(formula, suggestions(permanent, base.flags))
    record = {"omissions_at_most": count, "forced_included": list(forced), "status": "UNKNOWN",
              "formula_sha256": sha_formula(formula), "lemmas": len(lemmas)}
    cap = min(145, seconds - (cpu() - started) - 5)
    if cap < 1:
        return {**record, "reason": "search allowance"}
    with engine(base.clauses + selector + lemmas) as kernel:
        outcome = timed_solve(kernel, [], cap)
        record["search_cpu_seconds"] = cpu() - started
        if outcome is None:
            record["reason"] = "search CPU cap"
        elif outcome:
            model = kernel.get_model()
            model_holds(formula, [], model)
            omitted = tuple(key for key, flag in flags.items() if flag not in model)
            assert len(omitted) <= count and not set(omitted).intersection(forced)
            selected = drop(primary, omitted)
            geometry_rows = drop(physical, omitted)
            assert selected == geometry_rows
            witness = base.witness(model, selected)
            replayed = replay(selected, witness["chart"], witness["states"])
            replayed.update(prefix_check(geometry_rows, witness))
            target = RESULTS / f"sensitivity_{i}_witness.json"
            save(target, {"phase": 0, "predecessor": 61, "omitted_rows": omitted, **witness})
            record.update(status="SAT", omitted_rows=omitted, replay=replayed,
                          witness=target.name, witness_sha256=sha(target))
        else:
            allowance = min(120, seconds - (cpu() - started) - 5)
            if allowance < 1:
                record["reason"] = "proof allowance"
            else:
                target = GEN / f"sensitivity_{i}.rup.gz"
                prefix = [" ".join(map(str, (*clause, 0))) for clause in lemmas]
                write_proof(target, prefix + proof_lines(kernel))
                checked = native(formula, top, target, allowance, work_stem="sensitivity_proof")
                record.update(status=checked["status"], replay=checked,
                              proof={"file": target.name, "sha256": sha(target), "bytes": target.stat().st_size})
    record["cpu_seconds"] = cpu() - started
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--total", type=float, default=610)
    opts = parser.parse_args()
    start = cpu()
    frontier = load(RESULTS / "frontier.json")
    assert frontier["exact_cutoff"] == 62 and frontier["cases"]["61"]["0"]["status"] == "UNSAT"
    assert frontier["accepted_upper"]["source"]["phase"] == 0
    controls = qualification()
    primary, physical, _ = reference()
    grid = geometry(primary, physical)
    predecessor, permanent = grid[61, 0], grid[62, 0]
    sites = [key for key, row in predecessor.items() if row != permanent.get(key, ())]
    assert len(sites) == 9 and len({key.split(":")[0] for key in sites}) == 9
    assert all(predecessor[key][0][0] == 61 for key in sites)
    assert drop(predecessor, sites) == permanent
    base, second, top, flags = build(predecessor, grid[61, 0], sites)
    result = {"controls": controls, "eligible_rows": sites, "omitted_bounds": [0, 9], "records": []}
    target = RESULTS / "sensitivity.json"
    visited = set()
    forced = ()
    lo, hi = 0, len(sites)
    for i in range(3):
        budget = opts.total - (cpu() - start) - 3
        if budget < 5:
            break
        if hi - lo == 1:
            if hi != 1 or forced:
                break
            positive = next(r for r in result["records"] if r["status"] == "SAT")
            forced = tuple(positive["omitted_rows"])
            count = 1
        else:
            remaining = [c for c in range(lo + 1, hi) if c not in visited]
            if not remaining:
                break
            midpoint = 1 if not visited else (lo + hi) // 2
            count = min(remaining, key=lambda n: (abs(n - midpoint), n))
        visited.add(count)
        trial = try_count(predecessor, grid[61, 0], permanent, base, second, top, flags, count, forced, budget, i)
        result["records"].append(trial)
        if not forced:
            if trial["status"] == "SAT":
                hi = min(hi, len(trial["omitted_rows"]))
            elif trial["status"] == "UNSAT":
                lo = max(lo, count)
        result["omitted_bounds"] = [lo, hi]
        result["cpu_seconds"] = cpu() - start
        save(target, result)
        print("sensitivity", trial, "bounds", [lo, hi], flush=True)
        if forced:
            break
    result["cpu_seconds"] = cpu() - start
    save(target, result)


if __name__ == "__main__":
    main()
