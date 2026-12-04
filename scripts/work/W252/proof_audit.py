"""Audit proof closure, phase scope, and ordered-boundary translation."""

from collections import Counter
import itertools
from random import Random
from time import process_time

import interval_branch as branch
from interval_branch import (GENERATED, PHASES, RESULTS, Glucose42, build, derive_clauses,
                             independent_clauses, literal_cut_options, prior)
from screen_branch import check_closure, formula_hash, learned_formula

LABELS = (0, 1, 2)


def root_unit_conflict(clauses):
    """Use a separate, simple fixed-point unit engine for a root-only proof."""
    facts = set()
    while True:
        units = set()
        for clause in clauses:
            if any(lit in facts for lit in clause):
                continue
            remaining = {lit for lit in clause if -lit not in facts}
            if not remaining:
                return True
            if len(remaining) == 1:
                units.update(remaining)
        if any(-lit in units for lit in units):
            return True
        if not units - facts:
            return False
        facts.update(units)


def anchored_charts():
    for tail in itertools.product((0, -1), repeat=2):
        yield dict(enumerate((0, *tail)))


def phase_fixture():
    a, d, b = (0, 1, 0), (0, 2, 0), (1, 0, 2)
    cells = a + 3 * b + d + 3 * b + a
    matched = cells[:-3]
    if any(x == y for x, y in itertools.pairwise(cells)):
        raise ValueError("fixture has a neighboring double")
    proof_rows = {}
    counts = {}
    for name, tape_word, expected in (("negative", cells, False), ("positive", matched, True)):
        tapes = prior.make_tapes([tape_word], [(0,)], trim=0)
        origin = build(tapes, LABELS, anchor=0)
        by_phase = {}
        for phase in PHASES:
            by_phase[phase] = [literal_cut_options(tape, chart, 1)
                               for chart in anchored_charts()
                               for _, tape in prior.make_tapes([tape_word], [(phase,)], trim=0)[0]]
        if any(by_phase[0]) != expected:
            raise ValueError("fixture did not have its registered binary feasibility")
        counts[name] = by_phase
        row, reasons = branch.lazy(origin, 6, progress=branch.progress)
        clauses = learned_formula(origin, reasons, independent=True)
        if clauses != learned_formula(origin, reasons, independent=False):
            raise ValueError("fixture proof formula did not independently rebuild")
        row["formula_sha256"] = formula_hash(clauses)
        row["learned_pairs"] = reasons
        if expected:
            if row["status"] != "SAT":
                raise ValueError("positive fixture had no witness")
            prior.replay_witness(tapes, row["witness"], 1, LABELS, anchor=0)
        else:
            if row["status"] != "UNSAT_CANDIDATE" or not reasons:
                raise ValueError("negative fixture did not need any lazy cut-window clauses")
            with Glucose42(bootstrap_with=origin.clauses) as kernel:
                if not kernel.solve():
                    raise ValueError("preloaded width-two and -three formula already blocks fixture")
            outcome = check_closure(clauses, origin.top, row)
            if outcome != "UNSAT" and not root_unit_conflict(clauses):
                raise ValueError("negative fixture did not replay to closure")
            row["proof_decision"] = outcome if outcome == "UNSAT" else "UNSAT_BY_ROOT_UNITS"
        carry = build(tapes, LABELS, anchor=0, kind="carry")
        transferred = learned_formula(carry, reasons, independent=True)
        if transferred != learned_formula(carry, reasons, independent=False):
            raise ValueError("fixture carry translation did not replay")
        with Glucose42(bootstrap_with=transferred) as kernel:
            if kernel.solve() != expected:
                raise ValueError("exact explicit carry disagreed with fixture truth")
        proof_rows[name] = row
    if not any(counts["negative"][1]) and not any(counts["negative"][2]):
        raise ValueError("negative phase-0 fixture did not preserve an alternate phase")
    return {"literal_anchor_chart_options_by_phase": counts, "solver": proof_rows}


def transferred_audit():
    rng = Random(252311)
    counts = Counter()
    for _ in range(120):
        # Phase selectors and boundaries vary jointly across two tapes.
        tapes = prior.make_tapes([rng.choices(LABELS, k=rng.randrange(9, 24))
                                  for _ in range(2)], [(0,), PHASES], trim=0)
        origin = build(tapes, LABELS, anchor=0)
        carries = build(tapes, LABELS, anchor=0, kind="carry")
        reference = prior.assemble(tapes, LABELS, anchor=0)
        records = set()
        for pi, options in enumerate(origin.panels):
            for tape in options:
                for chart in anchored_charts():
                    members = {g for g in chart if chart[g] == 0}
                    _, windows = branch.scan(tape.triples, members)
                    if len(windows) >= 2:
                        for pair in branch.pair_reasons(tape, windows, members, origin.variables):
                            records.add((pi, tape.phase, pair))
        records = sorted(records)
        clauses = learned_formula(carries, records, independent=True)
        if clauses != learned_formula(carries, records, independent=False):
            raise ValueError("explicit-cut clause translation disagreed")
        counts["translated_records"] += len(records)
        with Glucose42(bootstrap_with=clauses) as solver:
            for chart in anchored_charts():
                for p in PHASES:
                    phases = (0, p)
                    groups = [dict(t)[phase] for t, phase in zip(tapes, phases, strict=True)]
                    allowed = [literal_cut_options(group, chart, 1) for group in groups]
                    for cuts in itertools.product(*[(None, *range(1, len(g))) for g in groups]):
                        holds = all(cut in permitted for cut, permitted in zip(cuts, allowed, strict=True))
                        if solver.solve(assumptions=reference.assumptions(chart, phases, cuts)) != holds:
                            raise ValueError("translated clause removed a legal explicit cut or let an illegal cut through")
                        counts["anchored_chart_phase_cut_checks"] += 1
        counts["two_panel_fixtures"] += 1
    return dict(counts)


def main():
    branch.prepare_paths()
    began = process_time()
    prior.GENERATED = GENERATED / "qualification_proofs"
    prior.GENERATED.mkdir(exist_ok=True)
    row = {"phase_fixture": phase_fixture(), "transfer": transferred_audit(),
           "cpu_seconds": process_time() - began}
    prior.write_json(RESULTS, "proof_audit.json", row)
    print(row["phase_fixture"]["literal_anchor_chart_options_by_phase"], row["transfer"],
          row["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
