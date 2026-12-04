"""Measure which partially disclosed component makes exact chart feasibility tractable."""

from collections import Counter
from time import process_time

import qualification as controls
from diagnose import audit, guard_cuts
from interval_branch import ANCHOR, BRANCH, LABELS, RESULTS, Glucose42, build, prepare_paths, prior

SEEDS = (252000, 252001, 252002, 252006, 252007, 252008)


def solve_with_small_quanta(clauses, assumptions, seconds):
    began = process_time()
    with Glucose42(bootstrap_with=clauses) as kernel:
        verdict = None
        while process_time() - began < seconds and verdict is None:
            kernel.conf_budget(512)
            verdict = kernel.solve_limited(assumptions=assumptions)
        elapsed = process_time() - began
        stats = kernel.accum_stats()
        model = kernel.get_model() if verdict else None
    if verdict is False:
        raise ValueError("the supplied-component frontier rejected a known plant")
    return model, elapsed, stats


def active_phase_units(encoding, phases, withheld):
    result = []
    for i, (options, phase) in enumerate(zip(encoding.panels, phases, strict=True)):
        if i not in withheld:
            result.extend(t.gate for t in options if t.phase == phase and t.gate is not None)
    return result


def main():
    prepare_paths()
    began = process_time()
    counts = Counter()
    rows = []
    generator = prior.w049()
    for seed in SEEDS:
        chart, phases, reset_cuts, arms = controls.packet(seed, generator)
        chart = {g: 0 if c == 0 else -1 for g, c in chart.items()}
        for plant, cuts in (("zero", (None,) * len(BRANCH)), ("reset", reset_cuts)):
            bodies = arms[plant]
            tapes = prior.make_tapes(bodies, BRANCH)
            reference = prior.assemble(tapes, LABELS, anchor=ANCHOR)
            carry = build(tapes, kind="carry")
            full_assumptions = reference.assumptions(chart, phases, cuts)
            for withheld_size in (1, 2, 4):
                locations = set(range(1, withheld_size + 1))
                for kind in ("phase", "cut"):
                    phase_bits = active_phase_units(carry, phases, locations if kind == "phase" else set())
                    cut_clauses = guard_cuts(reference, cuts, locations if kind == "cut" else ())
                    all_clauses = carry.clauses + cut_clauses
                    with Glucose42(bootstrap_with=all_clauses) as kernel:
                        if not kernel.solve(assumptions=full_assumptions):
                            raise ValueError("the registered partial disclosure fails its planted assignment")
                    model, cpu, stats = solve_with_small_quanta(all_clauses, phase_bits, 8)
                    status = "SAT" if model is not None and cpu <= 8 else "UNKNOWN"
                    row = {"seed": seed, "plant": plant, "withheld": kind, "panel_count": withheld_size,
                           "status": status, "cpu_seconds": cpu, "stats": stats}
                    if model is not None:
                        witness = reference.witness(model)
                        audit(bodies, witness)
                        projected = dict(witness["chart"])
                        row["membership_bits_matching_plant"] = sum(projected[g] == chart[g] for g in LABELS)
                        row["late_witness"] = cpu > 8
                    counts[f"{plant}:{kind}:{withheld_size}:{status}"] += 1
                    rows.append(row)
        prior.write_json(RESULTS, "disclosure_frontier.json",
                         {"complete": len(rows) == 72, "counts": dict(counts), "rows": rows,
                          "cpu_seconds": process_time() - began})
        print("partial disclosure", seed, dict(counts), flush=True)


if __name__ == "__main__":
    main()
