"""Measure exact carry feasibility with phase or cut indices disclosed on plants."""

from collections import Counter
from time import process_time

import qualification as control
from interval_branch import (ANCHOR, BRANCH, LABELS, RESULTS, Glucose42, build,
                             literal_cut_options, prepare_paths, prior, query)

MODES = (("both_free", False, False), ("phase_given", True, False),
         ("cut_given", False, True), ("both_given", True, True))


def guard_cuts(plain, cuts, withheld=()):
    clauses = []
    for i, (options, cut) in enumerate(zip(plain.panels, cuts, strict=True)):
        if i in withheld:
            continue
        for tape in options:
            guard = () if tape.gate is None else (-tape.gate,)
            if cut is not None and not 1 <= cut <= len(tape.cuts):
                clauses.append(guard)
            else:
                clauses.extend(guard + (bit if boundary == cut else -bit,)
                               for boundary, bit in enumerate(tape.cuts, 1))
    return clauses


def audit(bodies, witness):
    tapes = []
    for body, options in zip(bodies, BRANCH, strict=True):
        by_phase = []
        for phase in options:
            first = prior.TRIM + phase
            by_phase.append((phase, [body[i:i + 3] for i in range(first, len(body) - 2, 3)]))
        tapes.append(by_phase)
    chart = dict(witness["chart"])
    prior.replay_witness(tapes, witness, 1, LABELS)
    for options, phase, cut in zip(tapes, witness["phases"], witness["cuts"], strict=True):
        if cut not in literal_cut_options(dict(options)[phase], chart, 1):
            raise ValueError("revealed-component witness failed explicit entering-state replay")


def main():
    prepare_paths()
    began = process_time()
    counts = Counter()
    rows = []
    generator = prior.w049()
    for seed in control.SEEDS:
        chart, phases, reset_cuts, arms = control.packet(seed, generator)
        chart = {g: 0 if c == 0 else -1 for g, c in chart.items()}
        for name, cuts in (("zero", [None] * len(phases)), ("reset", reset_cuts)):
            bodies = arms[name]
            tapes = prior.make_tapes(bodies, BRANCH)
            plain = prior.assemble(tapes, LABELS, anchor=ANCHOR)
            carry = build(tapes, kind="carry")
            given_cuts = guard_cuts(plain, cuts)
            given_phases = carry.phase_assumptions(phases)
            with Glucose42(bootstrap_with=carry.clauses + given_cuts) as solver:
                if not solver.solve(assumptions=plain.assumptions(chart, phases, cuts)):
                    raise ValueError("known full control assignment failed the strongest supplied mode")
                audit(bodies, plain.witness(solver.get_model()))
            for arm, phase_known, cut_known in MODES:
                clauses = carry.clauses + given_cuts if cut_known else carry.clauses
                began_query = process_time()
                with Glucose42(bootstrap_with=clauses) as solver:
                    decision = query(solver, began_query + 8, given_phases if phase_known else ())
                    cpu = process_time() - began_query
                    stats = solver.accum_stats()
                    model = solver.get_model() if decision else None
                if decision is False:
                    raise ValueError("qualified planted assignment contradicts the uncued solver decision")
                status = "SAT" if decision else "UNKNOWN"
                counts[f"{name}:{arm}:{status}"] += 1
                row = {"seed": seed, "plant": name, "arm": arm, "status": status,
                       "cpu_seconds": cpu, "stats": stats}
                if model is not None:
                    witness = plain.witness(model)
                    audit(bodies, witness)
                    bits = dict(witness["chart"])
                    row["planted_membership_bits"] = sum(bits[g] == chart[g] for g in LABELS)
                    row["planted_phases"] = sum(a == b for a, b in zip(witness["phases"], phases,
                                                                    strict=True))
                    row["chosen_phase_vector"] = witness["phases"]
                    row["chosen_cut_vector"] = witness["cuts"]
                rows.append(row)
        prior.write_json(RESULTS, "disclosed_components.json",
                         {"complete": len(rows) == 96, "counts": dict(counts), "rows": rows,
                          "cpu_seconds": process_time() - began})
        print("component controls", seed, dict(counts), flush=True)


if __name__ == "__main__":
    main()
