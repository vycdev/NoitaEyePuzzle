"""Finite solver sensitivity with no chart or generating phase supplied."""

from collections import Counter
import itertools
from time import process_time

import qualification as controls
from interval_branch import (BRANCH, LABELS, RESULTS, build, derive_clauses, independent_clauses,
                             lazy, literal_cut_options, prepare_paths, prior)


def main():
    prepare_paths()
    began = process_time()
    counts = Counter()
    rows = []
    generator = prior.w049()
    for seed in controls.SEEDS:
        chart, phases, _, arms = controls.packet(seed, generator)
        for arm, bodies in arms.items():
            tapes = prior.make_tapes(bodies, BRANCH)
            formula = build(tapes)
            row, records = lazy(formula, 12)
            if row["status"] == "UNSAT_CANDIDATE":
                # This witness-only companion deliberately does not log proof.
                row["status"] = "UNKNOWN"
                row["uncertified_solver_closed"] = True
            records_checked = 0
            for index, phase, pair in records:
                tape = next(t for t in formula.panels[index] if t.phase == phase)
                if independent_clauses(tape, pair, formula.variables, formula.kind) != derive_clauses(
                        tape, pair, formula.kind):
                    raise ValueError("synthetic interval clause failed replay")
                records_checked += 1
            witness = row["witness"]
            row.update(seed=seed, arm=arm, reason_pairs_checked=records_checked)
            if witness is not None:
                # Use slices with the opposite implementation of triplet framing.
                separately_framed = [tuple((p, list(itertools.batched(
                    body[prior.TRIM + p:prior.TRIM + p + 3 * ((len(body) - prior.TRIM - p) // 3)], 3
                ))) for p in options) for body, options in zip(bodies, BRANCH, strict=True)]
                prior.replay_witness(separately_framed, witness, 1, LABELS)
                candidate = dict(witness["chart"])
                for options, phase, cut in zip(separately_framed, witness["phases"], witness["cuts"],
                                               strict=True):
                    if cut not in literal_cut_options(dict(options)[phase], candidate, 1):
                        raise ValueError("unaided witness failed literal entering-state replay")
                row["true_projection_bits"] = sum((chart[g] == 0) == (candidate[g] == 0) for g in LABELS)
                row["true_phases"] = sum(p == q for p, q in zip(phases, witness["phases"], strict=True))
            counts[f"{arm}:{row['status']}"] += 1
            rows.append(row)
        prior.write_json(RESULTS, "sensitivity.json",
                         {"complete": len(rows) == 48, "counts": dict(counts), "rows": rows,
                          "cpu_seconds": process_time() - began})
        print("unaided seed", seed, dict(counts), flush=True)


if __name__ == "__main__":
    main()
