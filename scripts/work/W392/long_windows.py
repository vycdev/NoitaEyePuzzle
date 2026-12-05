"""Use RUP-checked longer-window counts to strengthen capped guarded queries."""

import argparse
from collections import Counter
from itertools import combinations

from common import GEN, RESULTS, check_witness, cpu, load, reference, save, sha, sha_formula
from final_audit import optional
from guarded import Guarded, compare, engine, independent, model_holds, proof_lines, timed_solve
from native_replay import native
from pysat.solvers import Minisat22
from qualify392 import charts, control_pair, literal, write_proof
from search import archived, bounds, geometry
from frontier import direct


def suggestions(rows, flags):
    clauses = set()
    for row in rows.values():
        for start in range(len(row) - 2):
            counts = Counter(g for _, triple in row[start:start + 2] for g in triple)
            for stop in range(start + 2, len(row)):
                counts.update(row[stop][1])
                width = stop - start + 1
                strongest = sum(sorted(counts.values(), reverse=True)[:4])
                if strongest <= width + 1:
                    continue
                support = sorted(counts, key=lambda g: (-counts[g], g))
                for size in range(1, min(4, len(support)) + 1):
                    reach = sum(counts[g] for g in support[:size])
                    if reach <= width + 1:
                        continue
                    for names in combinations(support, size):
                        total = sum(counts[g] for g in names)
                        without_one = total - counts[names[-1]]
                        for bound, sign in ((width + 1, -1), (2 * width + 1, 1)):
                            if without_one <= bound < total:
                                clauses.update(tuple(sorted(sign * flags[g][c] for g in names))
                                               for c in range(3))
    return sorted(clauses, key=lambda clause: (len(clause), clause))


def admitted(base, candidates):
    consequences = []
    with Minisat22(bootstrap_with=base) as kernel:
        for clause in candidates:
            if not kernel.propagate(assumptions=[-lit for lit in clause])[0]:
                kernel.add_clause(clause)
                consequences.append(clause)
    return consequences


def qualification():
    start = cpu()
    count = candidates = lemmas = 0
    for i in range(3):
        labels, phase, plant, shuffled, _ = control_pair(i)
        options = charts(labels, 64)
        for packet in (plant, shuffled):
            rows = direct(packet, phase, 0)
            base = Guarded(rows, 0, 4, labels)
            other, top = independent(rows, 0, 4, labels)
            compare(base, other, top)
            for cutoff in (0, 4):
                kept = direct(packet, phase, cutoff)
                current = other + [(v,) for v in base.units(cutoff)]
                proposals = suggestions(kept, base.flags)
                proved = admitted(current, proposals)
                expected = any(literal(kept, chart) for chart in options)
                with Minisat22(bootstrap_with=current + proved) as kernel:
                    assert kernel.solve() == expected
                count += 1
                candidates += len(proposals)
                lemmas += len(proved)
    return {"settings": count, "proposed": candidates, "admitted": lemmas, "cpu_seconds": cpu() - start}


def attempt(primary, physical, grid, cutoff, phase, seconds):
    start = cpu()
    original_rows = grid[58, phase]
    base = Guarded(original_rows, 58, 64)
    rebuilt, top = independent(original_rows, 58, 64)
    compare(base, rebuilt, top)
    units = base.units(cutoff)
    clauses = rebuilt + [(v,) for v in units]
    rows = grid[cutoff, phase]
    candidates = suggestions(rows, base.flags)
    lemmas = admitted(clauses, candidates)
    result = {"phase": phase, "cutoff": cutoff, "status": "UNKNOWN",
              "proposed": len(candidates), "admitted": len(lemmas),
              "formula_sha256": sha_formula(clauses), "unit_literals": units}
    cap = min(175, seconds - (cpu() - start) - 4)
    if not lemmas or cap < 1:
        result["reason"] = "no admitted consequences" if not lemmas else "search allowance"
    else:
        with engine(base.clauses + [(v,) for v in units] + lemmas) as kernel:
            before = cpu()
            answer = timed_solve(kernel, [], cap)
            result["search_cpu_seconds"] = cpu() - before
            if answer is None:
                result["reason"] = "search CPU cap"
            elif answer:
                model = kernel.get_model()
                model_holds(rebuilt, units, model)
                witness = base.witness(model, rows)
                result["replay"] = check_witness(primary, physical, phase, cutoff, witness)
                target = RESULTS / f"long_raw{cutoff}_phase{phase}_witness.json"
                save(target, {"phase": phase, "cutoff": cutoff, **witness})
                result.update(status="SAT", witness=target.name, witness_sha256=sha(target))
            else:
                cap = min(115, seconds - (cpu() - start) - 8)
                if cap < 1:
                    result["reason"] = "proof allowance"
                else:
                    path = GEN / f"long_raw{cutoff}_phase{phase}.rup.gz"
                    prefix = [" ".join(map(str, (*clause, 0))) for clause in lemmas]
                    write_proof(path, prefix + proof_lines(kernel))
                    replay = native(clauses, top, path, cap, work_stem="long_windows_check")
                    result.update(status=replay["status"], replay=replay,
                                  proof={"path": str(path.relative_to(GEN.parent.parent)),
                                         "bytes": path.stat().st_size, "sha256": sha(path)})
    result["cpu_seconds"] = cpu() - start
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--total", type=float, default=430)
    options = parser.parse_args()
    start = cpu()
    primary, physical, _ = reference()
    grid = geometry(primary, physical)
    result = {"qualification": qualification(), "records": []}
    target = RESULTS / "fallback.json"
    baseline = load(RESULTS / "primary.json")["records"]
    accumulated = archived() + baseline + [r for source in ("projection", "native_replay", "continuation")
                                           for r in optional(source).get("records", [])]
    for cutoff, phase in ((62, 0), (63, 1)):
        lo_hi, matrix = bounds(grid, accumulated + result["records"])
        if not lo_hi[0] < cutoff < lo_hi[1] or matrix[cutoff][phase]:
            continue
        if not any(r["cutoff"] == cutoff and r["phase"] == phase
                   and r.get("reason") == "search CPU cap" for r in baseline):
            continue
        cap = options.total - (cpu() - start) - 5
        if cap < 2:
            break
        record = attempt(primary, physical, grid, cutoff, phase, cap)
        result["records"].append(record)
        result["cpu_seconds"] = cpu() - start
        save(target, result)
        print("long windows", record, flush=True)
    result["cpu_seconds"] = cpu() - start
    save(target, result)


if __name__ == "__main__":
    main()
