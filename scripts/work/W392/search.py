"""Search and certify the unresolved native-row frontier under cutoff assumptions."""

import argparse
from contextlib import ExitStack
from time import perf_counter

from common import (
    GEN, OLD_RESULTS, RESULTS, check_witness, cpu, direct, load, reference, save, sha, sha_formula,
    tapes,
)
from qualify392 import write_proof
from guarded import Guarded, compare, engine, independent, model_holds, proof_lines, timed_solve
from incremental_rup import verify

PHASES = (0, 2, 1)
HISTORY = ((57, 0), (57, 1), (60, 2))
CUTS = range(58, 65)
FIRST_QUERIES = ((59, 0), (63, 2))
PRIMARY_TOTAL = 2670
PRIMARY_SEARCH = 2240


def geometry(primary, physical):
    grid = {}
    for cutoff in range(57, 65):
        for phase in PHASES:
            rows = direct(physical, phase, cutoff)
            assert rows == tapes(primary, phase, cutoff)
            grid[cutoff, phase] = rows
            if cutoff > 57:
                assert suffix(rows, grid[cutoff - 1, phase])
    return grid


def suffix(short, long):
    return all(key in long and long[key][-len(row):] == row for key, row in short.items())


def evidence(grid, records, cutoff, phase):
    source = grid[cutoff, phase]
    positives, negatives = [], []
    for r in records:
        if r["phase"] != phase:
            continue
        rows = grid[r["cutoff"], phase]
        if r["status"] == "SAT" and suffix(source, rows):
            positives.append(r)
        elif r["status"] == "UNSAT" and suffix(rows, source):
            negatives.append(r)
    assert not (positives and negatives)
    options = positives or negatives
    return next(iter(options), None)


def bounds(grid, records):
    decisions = {c: {p: evidence(grid, records, c, p) for p in PHASES} for c in CUTS}
    unsat = [c for c, phase_rows in decisions.items()
             if all(r and r["status"] == "UNSAT" for r in phase_rows.values())]
    sat = [c for c, phase_rows in decisions.items()
           if any(r and r["status"] == "SAT" for r in phase_rows.values())]
    return [max(unsat, default=None), min(sat, default=None)], decisions


def archived(assume_previous=True):
    path = RESULTS / "archive.json"
    old = load(path) if path.exists() else {"records": []}
    latest = [{
        "phase": r["phase"], "cutoff": r["cutoff"], "status": "UNSAT", "origin": "archive replay",
        "formula_sha256": r["formula_sha256"], "proof": r["proof"],
    } for r in old["records"] if r["replay"]["status"] == "UNSAT"]
    completed = {(r["cutoff"], r["phase"]) for r in latest}
    if assume_previous:
        previous = load(OLD_RESULTS / "prefix_audit.json")["candidates"]
        latest.extend({
            "phase": r["phase"], "cutoff": r["cutoff"], "status": "UNSAT", "origin": "W374 receipt",
            "formula_sha256": r["formula_sha256"], "proof": r["proof"],
        } for r in previous if (r["cutoff"], r["phase"]) in HISTORY
            and (r["cutoff"], r["phase"]) not in completed and r["status"] == "UNSAT")
    latest.append({"phase": 2, "cutoff": 64, "status": "SAT", "origin": "archive witness"})
    return latest


def choose(grid, records, attempts):
    interval, matrix = bounds(grid, records)
    lo, hi = interval
    assert lo is not None and hi is not None
    if hi - lo == 1:
        return None

    def untried(cutoff, phase):
        return not any(p == phase and grid[cutoff, phase] == grid[c, p] for c, p in attempts)

    for cutoff, phase in FIRST_QUERIES:
        if lo < cutoff < hi and not matrix[cutoff][phase] and untried(cutoff, phase):
            return cutoff, phase
    unknown = list(range(lo + 1, hi))
    midpoint = unknown[(len(unknown) - 1) // 2]
    for cutoff in sorted(unknown, key=lambda n: (abs(n - midpoint), n)):
        for phase in PHASES:
            if not matrix[cutoff][phase] and untried(cutoff, phase):
                return cutoff, phase
    return None


def certify_proof(kernel, independent_base, top, units, stem, limit):
    path = GEN / f"{stem}.rup.gz"
    write_proof(path, proof_lines(kernel))
    metadata = {"path": str(path.relative_to(GEN.parent.parent)), "bytes": path.stat().st_size,
                "sha256": sha(path)}
    trial = verify(independent_base + [(unit,) for unit in units], top, path, limit)
    return metadata, trial


def query(primary, physical, grid, base, rebuilt, kernel, cutoff, phase, search_cap, total_left):
    stem = f"eye_raw{cutoff}_phase{phase}"
    before = cpu()
    wall = perf_counter()
    units = base.units(cutoff)
    rows = grid[cutoff, phase]
    record = {
        "phase": phase, "cutoff": cutoff, "status": "UNKNOWN",
        "triplets": sum(map(len, rows.values())), "rows": len(rows),
        "guarded_base_sha256": sha_formula(base.clauses), "unit_literals": units,
        "checked_formula_sha256": sha_formula(rebuilt + [(unit,) for unit in units]),
        "search_cap": search_cap,
    }
    start = cpu()
    start_stats = kernel.accum_stats()
    answer = timed_solve(kernel, units, search_cap)
    record["search_cpu_seconds"] = cpu() - start
    record["solver_stats"] = {k: v - start_stats[k] for k, v in kernel.accum_stats().items()}
    if answer is None:
        record["reason"] = "search CPU cap"
    elif answer:
        model = kernel.get_model()
        model_holds(rebuilt, units, model)
        witness = base.witness(model, rows)
        record["replay"] = check_witness(primary, physical, phase, cutoff, witness)
        target = RESULTS / f"{stem}_witness.json"
        save(target, {"phase": phase, "cutoff": cutoff, **witness})
        record.update(status="SAT", witness=target.name, witness_sha256=sha(target))
    else:
        allowance = min(130, total_left - (cpu() - before) - 4)
        if allowance >= 2:
            proof, replay = certify_proof(kernel, rebuilt, base.top, units, stem, allowance)
            record.update(status=replay["status"], proof=proof, replay=replay)
            if replay["status"] != "UNSAT":
                record["reason"] = replay["reason"]
        else:
            record["reason"] = "proof allowance"
    record["cpu_seconds"] = cpu() - before
    record["wall_seconds"] = perf_counter() - wall
    return record


def report(result, grid, path, start):
    records = archived() + result["records"]
    result["using_archive"] = archived()
    result["bounds"], matrix = bounds(grid, records)
    result["decisions"] = matrix
    result["rechecked_bounds"] = bounds(grid, archived(False) + result["records"])[0]
    result["cpu_seconds"] = cpu() - start
    save(path, result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--total", type=float, default=PRIMARY_TOTAL)
    args = parser.parse_args()
    start = cpu()
    control = load(RESULTS / "controls.json")
    assert len(control["pairs"]) == 12
    primary, physical, hashes = reference()
    grid = geometry(primary, physical)
    result = {"inputs": hashes, "records": [], "search_seconds": 0.0, "phase_bases": {}}
    target = RESULTS / "primary.json"
    attempts = set()
    with ExitStack() as stack:
        bases = {}
        for phase in PHASES:
            rows = tapes(primary, phase, CUTS.start)
            base = Guarded(rows, CUTS.start, CUTS.stop - 1)
            independent_base, top = independent(grid[CUTS.start, phase], CUTS.start, CUTS.stop - 1)
            compare(base, independent_base, top)
            bases[phase] = base, independent_base, stack.enter_context(engine(base.clauses))
            groups = []
            for cutoff in CUTS:
                if groups and grid[groups[-1][0], phase] == grid[cutoff, phase]:
                    groups[-1].append(cutoff)
                else:
                    groups.append([cutoff])
            result["phase_bases"][phase] = {
                "variables": top, "clauses": len(base.clauses), "sha256": sha_formula(base.clauses),
                "independent_sha256": sha_formula(independent_base), "tape_groups": groups,
                "triplets": [sum(map(len, grid[c, phase].values())) for c in CUTS],
            }
        report(result, grid, target, start)
        while args.total - (cpu() - start) > 10:
            candidate = choose(grid, archived() + result["records"], attempts)
            if candidate is None:
                break
            c, p = candidate
            left = args.total - (cpu() - start)
            search_cap = min(200 if candidate in FIRST_QUERIES else 130,
                             PRIMARY_SEARCH - result["search_seconds"], left - 6)
            if search_cap < 2:
                break
            attempts.add(candidate)
            print("query", c, p, "cap", round(search_cap, 2), flush=True)
            record = query(primary, physical, grid, *bases[p], c, p, search_cap, left)
            result["records"].append(record)
            result["search_seconds"] += record["search_cpu_seconds"]
            report(result, grid, target, start)
            print("result", c, p, record["status"], result["bounds"],
                  round(record["cpu_seconds"], 2), flush=True)
    report(result, grid, target, start)


if __name__ == "__main__":
    main()
